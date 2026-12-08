import manifest from '@/data/baked-artwork.json';

const entries: Record<string, string> = manifest;
// Pin the version containing the covers so removing local files cannot break links.
const artworkBase = 'https://cdn.jsdelivr.net/gh/Fresh-Teacher/remix-of-uga-melody-market@90c71f5fff7e7ee759cc4c5dc357fadcf88229bf/public';

/** Serve saved WebP covers from GitHub via CDN; unmapped originals stay untouched. */
export function resolveArtwork(source: string): string {
  const saved = entries[source];
  return saved ? `${artworkBase}${saved}` : source;
}

/** A storage outage can still use the original image, then the existing placeholder. */
export function artworkFallback(source: string, current: string): string | undefined {
  return current !== source && resolveArtwork(source) === current ? source : undefined;
}