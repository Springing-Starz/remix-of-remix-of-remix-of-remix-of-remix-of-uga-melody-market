import { describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import manifest from '@/data/baked-artwork.json';
import batch2 from '../../scripts/music-artwork-batch2-report.json';
import { artworkFallback, resolveArtwork } from '@/lib/music/artwork';

describe('Baked artwork resolution', () => {
  const base = 'https://cdn.jsdelivr.net/gh/Fresh-Teacher/remix-of-uga-melody-market@90c71f5fff7e7ee759cc4c5dc357fadcf88229bf/public';
  const radio = 'https://raw.githubusercontent.com/Fresh-Teacher/Fresh-Teacher-s-Radio/main/logo.png';
  it('protects Fresh Teacher artwork with a saved asset, not the original host', () => {
    expect(resolveArtwork(radio)).toBe(`${base}${manifest[radio]}`);
    expect(resolveArtwork(radio)).not.toBe(radio);
  });
  it('resolves all 30,191 covers to the fixed GitHub CDN version', () => {
    expect(Object.keys(manifest)).toHaveLength(30191);
    for (const source of Object.keys(manifest)) {
      const saved = resolveArtwork(source);
      expect(manifest[source as keyof typeof manifest]).toMatch(/^\/assets\/artwork\/[a-f0-9]+\.webp$/);
      expect(saved).toBe(`${base}${manifest[source as keyof typeof manifest]}`);
    }
  });
  it('uses the remote saved copy and falls back to the original host', () => {
    const src = 'https://cdn.howwe.ug/_arts_/_180_/howwe_1626989678.webp';
    const saved = resolveArtwork(src);
    expect(saved).toBe(`${base}${manifest[src]}`);
    expect(artworkFallback(src, saved)).toBe(src);
  });
  it('keeps a formerly sister-site cover mapped to the remote saved copy', () => {
    const src = 'https://cdn.howwe.ug/_arts_/_180_/146-okoch_1678035401.webp';
    const saved = resolveArtwork(src);
    expect(saved).toBe(`${base}/assets/artwork/e8bf8a36f9feaf48a76ab376.webp`);
    expect(artworkFallback(src, saved)).toBe(src);
  });
  it('protects all 250 Batch 2 images including 125 from each provider', () => {
    expect(batch2.results).toHaveLength(250);
    expect(batch2.sourceHosts['cdn.howwe.ug']).toBe(125);
    expect(batch2.sourceHosts['www.djerycom.ug']).toBe(125);
    for (const row of batch2.results) {
      expect(row.status).toBe('baked');
      expect(resolveArtwork(row.url)).toBe(`${base}${manifest[row.url as keyof typeof manifest]}`);
    }
  });
  it('leaves unbaked artwork and placeholders unchanged', () => {
    const unbaked = 'https://example.com/unbaked.jpg';
    expect(resolveArtwork(unbaked)).toBe(unbaked);
    expect(resolveArtwork('')).toBe('');
    expect(resolveArtwork('/no_cover.png')).toBe('/no_cover.png');
  });
  it('leaves all eight catalogue images without saved copies on their original providers', () => {
    const sources = [
      'https://cdn.howwe.ug/_arts_/_180_/howwe_1589750416.webp',
      'https://cdn.howwe.ug/_arts_/_180_/howwe_1590624246.webp',
      'https://cdn.howwe.ug/_arts_/_180_/howwe_1605775763.webp',
      'https://cdn.howwe.ug/_arts_/_180_/howwe_1607410117.webp',
      'https://cdn.howwe.ug/_arts_/_180_/howwe_1619481827.webp',
      'https://cdn.howwe.ug/_arts_/_180_/howwe_king-idiman_1571898540.jpg',
      'https://cdn.howwe.ug/_sng_cvrs_/_180_/no_cover_1573897929.png',
      'https://cdn.howwe.ug/_sng_cvrs_/nva-uganda-1785940655.webp',
    ];
    for (const source of sources) {
      expect(Object.hasOwn(manifest, source)).toBe(false);
      expect(resolveArtwork(source)).toBe(source);
      expect(artworkFallback(source, source)).toBeUndefined();
    }
  });
  it('keeps the large lookup out of runtime imports and eager catalogue imports', () => {
    const root = resolve('src');
    function check(directory: string) {
      for (const entry of readdirSync(directory, { withFileTypes: true })) {
        if (entry.name === 'test') continue;
        const path = resolve(directory, entry.name);
        if (entry.isDirectory()) check(path);
        else if (/\.[cm]?[jt]sx?$/.test(entry.name)) {
          const code = readFileSync(path, 'utf8');
          expect(code).not.toMatch(/(?:from\s*|import\s*\()\s*['"][^'"]*baked-artwork\.json['"]/);
        }
      }
    }
    check(root);
    expect(readFileSync(resolve(root, 'lib/music/collections.ts'), 'utf8')).toContain('!../../data/baked-artwork.json');
  });
  it('retries the original only once if a baked asset cannot load', () => {
    expect(artworkFallback(radio, resolveArtwork(radio))).toBe(radio);
    expect(artworkFallback(radio, radio)).toBeUndefined();
    expect(artworkFallback(radio, '/unrelated.webp')).toBeUndefined();
  });
});