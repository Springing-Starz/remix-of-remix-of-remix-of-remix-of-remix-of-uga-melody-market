"""Bake the next N unbaked catalogue images into this project's asset storage.
Usage: python3 scripts/bake-artwork-batch.py <batch-name> <count>"""
import hashlib, io, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
from PIL import Image

name, count = sys.argv[1], int(sys.argv[2])
root = Path(__file__).resolve().parent.parent
manifest_path = root / 'src/data/baked-artwork.json'
asset_dir = root / 'src/assets/music-artwork'
work = Path(f'/tmp/bake-{name}'); work.mkdir(parents=True, exist_ok=True)
baked = json.loads(manifest_path.read_text())

urls = set()
def add(v):
    if isinstance(v, str) and v.startswith('http'): urls.add(v)
for p in (root / 'public/data/music-catalog').rglob('*.json'):
    try: d = json.loads(p.read_text())
    except Exception: continue
    if not isinstance(d, dict): continue
    for k in ('imageUrl', 'image', 'artwork', 'cover'): add(d.get(k))
    for coll in ('items', 'tracks'):
        for t in d.get(coll, []) or []:
            if isinstance(t, dict):
                for k in ('imageUrl', 'image', 'artwork', 'cover'): add(t.get(k))
todo = sorted(u for u in urls if u not in baked)[:count]
print(f'{name}: {len(todo)} images selected ({len(urls) - len(baked)} unbaked before)', flush=True)

def fetch(url):
    try:
        r = requests.get(url, timeout=25, headers={'User-Agent': 'Mozilla/5.0'})
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content)).convert('RGB')
        img.thumbnail((360, 360))
        fn = hashlib.sha1(url.encode()).hexdigest()[:24] + '.webp'
        img.save(work / fn, 'WEBP', quality=80)
        return url, fn, None
    except Exception as e:
        return url, None, str(e)[:200]

with ThreadPoolExecutor(16) as ex: results = list(ex.map(fetch, todo))
ok = [(u, f) for u, f, e in results if f]
failed = [{'url': u, 'error': e} for u, f, e in results if not f]
print(f'{name}: downloaded {len(ok)}, failed {len(failed)}', flush=True)

batch = [{'file': str(work / f), 'pointer': str(asset_dir / f'{f}.asset.json')} for u, f in ok
         if not (asset_dir / f'{f}.asset.json').exists()]
(work / 'upload.json').write_text(json.dumps(batch))
if batch:
    subprocess.run(['lovable-assets', 'create', '--batch', str(work / 'upload.json')], check=False,
                   stdout=open(work / 'upload.log', 'w'), stderr=subprocess.STDOUT)

baked = json.loads(manifest_path.read_text())  # re-read in case another batch wrote it
added = 0
for u, f in ok:
    if (asset_dir / f'{f}.asset.json').exists():
        baked[u] = f'{f}.asset.json'; added += 1
manifest_path.write_text(json.dumps(dict(sorted(baked.items())), indent=2) + '\n')
(work / 'failures.json').write_text(json.dumps(failed, indent=1))
print(f'{name}: baked {added}; manifest now {len(baked)} entries', flush=True)
