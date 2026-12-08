import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { URL as NodeURL } from 'node:url';
import manifest from '@/data/baked-artwork.json';
import batch2 from '../../scripts/music-artwork-batch2-report.json';
import { artworkFallback, resolveArtwork } from '@/lib/music/artwork';

describe('Baked artwork resolution', () => {
  const radio = 'https://raw.githubusercontent.com/Fresh-Teacher/Fresh-Teacher-s-Radio/main/logo.png';
  it('protects Fresh Teacher artwork with a saved asset, not the original host', () => {
    expect(resolveArtwork(radio)).toMatch(/^\/assets\/artwork\/[a-f0-9]+\.webp$/);
    expect(resolveArtwork(radio)).not.toBe(radio);
  });
  it('includes all 30,191 covers as real repository files without hosted dependencies', () => {
    expect(Object.keys(manifest)).toHaveLength(30191);
    for (const source of Object.keys(manifest)) {
      const saved = resolveArtwork(source);
      expect(saved).toMatch(/^\/assets\/artwork\/[a-f0-9]+\.webp$/);
      const bytes = readFileSync(new NodeURL(`../../public${saved}`, import.meta.url));
      expect(bytes.toString('ascii', 0, 4)).toBe('RIFF');
      expect(bytes.toString('ascii', 8, 12)).toBe('WEBP');
    }
  });
  it('uses the local copy and falls back to the original host', () => {
    const src = 'https://cdn.howwe.ug/_arts_/_180_/howwe_1626989678.webp';
    const saved = resolveArtwork(src);
    expect(saved).toMatch(/^\/assets\/artwork\/[a-f0-9]+\.webp$/);
    expect(artworkFallback(src, saved)).toBe(src);
  });
  it('keeps a formerly sister-site cover local without dropping its mapping', () => {
    const src = 'https://cdn.howwe.ug/_arts_/_180_/146-okoch_1678035401.webp';
    const saved = resolveArtwork(src);
    expect(saved).toBe('/assets/artwork/e8bf8a36f9feaf48a76ab376.webp');
    expect(artworkFallback(src, saved)).toBe(src);
  });
  it('protects all 250 Batch 2 images including 125 from each provider', () => {
    expect(batch2.results).toHaveLength(250);
    expect(batch2.sourceHosts['cdn.howwe.ug']).toBe(125);
    expect(batch2.sourceHosts['www.djerycom.ug']).toBe(125);
    for (const row of batch2.results) {
      expect(row.status).toBe('baked');
      expect(resolveArtwork(row.url)).toMatch(/^\/assets\/artwork\/[a-f0-9]+\.webp$/);
    }
  });
  it('leaves unbaked artwork and placeholders unchanged', () => {
    const unbaked = 'https://example.com/unbaked.jpg';
    expect(resolveArtwork(unbaked)).toBe(unbaked);
    expect(resolveArtwork('')).toBe('');
    expect(resolveArtwork('/no_cover.png')).toBe('/no_cover.png');
  });
  it('retries the original only once if a baked asset cannot load', () => {
    expect(artworkFallback(radio, resolveArtwork(radio))).toBe(radio);
    expect(artworkFallback(radio, radio)).toBeUndefined();
    expect(artworkFallback(radio, '/unrelated.webp')).toBeUndefined();
  });
});