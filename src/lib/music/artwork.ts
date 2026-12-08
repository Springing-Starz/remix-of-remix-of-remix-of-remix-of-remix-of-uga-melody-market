import manifest from '@/data/baked-artwork.json';

const entries: Record<string, string> = manifest;

/** Prefer repository-owned WebP files; unavailable originals remain untouched. */
export function resolveArtwork(source: string): string {
  return entries[source] ?? source;
}

/** A storage outage can still use the original image, then the existing placeholder. */
export function artworkFallback(source: string, current: string): string | undefined {
  return current !== source && resolveArtwork(source) === current ? source : undefined;
}