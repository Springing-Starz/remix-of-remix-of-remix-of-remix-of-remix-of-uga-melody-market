"""Bake a bounded artwork queue with atomic, resumable checkpoints.

Usage: python3 scripts/bake_artwork_queue.py <name> --sizes 1500 5000
Re-run the same command to resume the existing queue without adding extra images.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

ARTWORK_KEYS = {"imageUrl", "image", "artwork", "cover", "image_url"}


def atomic_json(path: Path, value: object) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def collect_catalog_urls(root: Path) -> set[str]:
    urls: set[str] = set()

    def walk(value: object) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                if key in ARTWORK_KEYS and isinstance(child, str) and child.startswith(("http://", "https://")):
                    urls.add(child)
                else:
                    walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    for path in (root / "public/data/music-catalog").rglob("*.json"):
        try:
            walk(json.loads(path.read_text()))
        except (OSError, json.JSONDecodeError):
            continue
    return urls


def build_state(name: str, sizes: list[int], urls: set[str], baked: dict[str, str]) -> dict[str, object]:
    if not sizes or any(size <= 0 for size in sizes):
        raise ValueError("Batch sizes must be positive")
    queue = sorted(urls - baked.keys())[: sum(sizes)]
    return {
        "version": 1,
        "name": name,
        "status": "running",
        "batch_sizes": sizes,
        "queue": queue,
        "next": 0,
        "failures": {},
    }


def batch_bounds(sizes: list[int]) -> list[tuple[int, int]]:
    bounds = []
    start = 0
    for size in sizes:
        bounds.append((start, start + size))
        start += size
    return bounds


def advance_past_baked(state: dict[str, object], baked: dict[str, str]) -> int:
    queue = state["queue"]
    position = state["next"]
    while position < len(queue) and queue[position] in baked:
        position += 1
    skipped = position - state["next"]
    state["next"] = position
    return skipped


def fetch_image(url: str, work: Path, attempts: int = 3) -> dict[str, str | None]:
    error = "Unknown download error"
    for attempt in range(attempts):
        try:
            response = requests.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            image = Image.open(io.BytesIO(response.content)).convert("RGB")
            image.thumbnail((512, 512), Image.Resampling.LANCZOS)
            filename = hashlib.sha1(url.encode()).hexdigest()[:24] + ".webp"
            image.save(work / filename, "WEBP", quality=80, method=6)
            return {"url": url, "file": filename, "error": None}
        except Exception as exc:
            error = str(exc)[:300]
            if attempt + 1 < attempts:
                time.sleep(2**attempt)
    return {"url": url, "file": None, "error": error}


def upload_chunk(ok: list[dict[str, str | None]], asset_dir: Path, work: Path) -> None:
    for attempt in range(3):
        pending = [row for row in ok if row["file"] and not (asset_dir / f'{row["file"]}.asset.json').exists()]
        if not pending:
            return
        upload = [
            {"file": str(work / row["file"]), "pointer": str(asset_dir / f'{row["file"]}.asset.json')}
            for row in pending
        ]
        (work / "upload.json").write_text(json.dumps(upload))
        with (work / "upload.log").open("a") as log:
            result = subprocess.run(
                ["lovable-assets", "create", "--batch", str(work / "upload.json")],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            )
        if result.returncode == 0:
            return
        if attempt < 2:
            time.sleep(2**attempt)


def progress(state: dict[str, object], baked: dict[str, str]) -> list[dict[str, int]]:
    queue = state["queue"]
    failures = state["failures"]
    rows = []
    for start, end in batch_bounds(state["batch_sizes"]):
        batch_urls = queue[start:min(end, len(queue))]
        rows.append({
            "target": end - start,
            "baked": sum(url in baked for url in batch_urls),
            "failed": sum(url in failures for url in batch_urls),
        })
    return rows


def run(args: argparse.Namespace) -> None:
    root = Path(__file__).resolve().parent.parent
    manifest_path = root / "src/data/baked-artwork.json"
    asset_dir = root / "src/assets/music-artwork"
    state_path = root / "scripts" / f"artwork-queue-{args.name}.json"
    baked = json.loads(manifest_path.read_text())

    if state_path.exists():
        state = json.loads(state_path.read_text())
        if state["batch_sizes"] != args.sizes:
            raise ValueError(f"Resume with the original batch sizes: {state['batch_sizes']}")
        print(f'{args.name}: resuming at {state["next"]} of {len(state["queue"])}', flush=True)
    else:
        urls = collect_catalog_urls(root)
        state = build_state(args.name, args.sizes, urls, baked)
        print(f'{args.name}: {len(urls - baked.keys())} unbaked; queued {len(state["queue"])}', flush=True)
        if args.dry_run:
            return
        atomic_json(state_path, state)
    if args.dry_run:
        print(f'{args.name}: dry run; no files changed', flush=True)
        return

    work = Path(f"/tmp/bake-artwork-queue-{args.name}")
    work.mkdir(parents=True, exist_ok=True)
    queue = state["queue"]
    bounds = batch_bounds(state["batch_sizes"])

    while state["next"] < len(queue):
        baked = json.loads(manifest_path.read_text())
        skipped = advance_past_baked(state, baked)
        if skipped:
            print(f"{args.name}: skipped {skipped} already baked", flush=True)
            atomic_json(state_path, state)
        if state["next"] >= len(queue):
            break

        position = state["next"]
        batch_index = next(i for i, (start, end) in enumerate(bounds) if start <= position < end)
        batch_end = min(bounds[batch_index][1], len(queue))
        end = min(position + args.chunk_size, batch_end)
        chunk = [url for url in queue[position:end] if url not in baked]
        print(f"{args.name}: batch {batch_index + 1}, images {position + 1}-{end} of {len(queue)}", flush=True)

        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            results = list(executor.map(lambda url: fetch_image(url, work), chunk))
        ok = [row for row in results if row["file"]]
        upload_chunk(ok, asset_dir, work)

        baked = json.loads(manifest_path.read_text())
        added = 0
        for row in results:
            url = row["url"]
            filename = row["file"]
            if filename and (asset_dir / f"{filename}.asset.json").exists():
                if url not in baked:
                    baked[url] = f"{filename}.asset.json"
                    added += 1
                state["failures"].pop(url, None)
            else:
                state["failures"][url] = row["error"] or "Asset upload did not create a pointer"
        if added:
            atomic_json(manifest_path, dict(sorted(baked.items())))
        state["next"] = end
        atomic_json(state_path, state)
        current = progress(state, baked)[batch_index]
        print(
            f'{args.name}: batch {batch_index + 1} checkpoint: '
            f'{current["baked"]} baked, {current["failed"]} failed, target {current["target"]}',
            flush=True,
        )

    state["status"] = "complete"
    atomic_json(state_path, state)
    baked = json.loads(manifest_path.read_text())
    for index, row in enumerate(progress(state, baked), start=1):
        print(
            f'{args.name}: batch {index} finished with {row["baked"]}/{row["target"]} baked '
            f'and {row["failed"]} failed',
            flush=True,
        )
    print(f"{args.name}: queue complete; manifest now {len(baked)} entries", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Reusable queue name, using letters, numbers, dots, dashes or underscores")
    parser.add_argument("--sizes", type=int, nargs="+", required=True, help="Ordered batch targets, for example 1500 5000")
    parser.add_argument("--chunk-size", type=int, default=25)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", args.name):
        parser.error("Queue name contains unsafe characters")
    if args.chunk_size <= 0 or args.workers <= 0:
        parser.error("Chunk size and workers must be positive")
    run(args)


if __name__ == "__main__":
    main()
