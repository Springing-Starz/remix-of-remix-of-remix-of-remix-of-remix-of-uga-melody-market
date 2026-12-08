# Repository migration

- [x] Inspect the GitHub repository and identify application capabilities.
- [x] Copy the Binyanyanyanya app, catalogue records, artwork, and tests without repository metadata.
- [x] Run the migrated test suite and resolve any integration issues.
- [x] Verify home, catalogue search, artist/song pages, player controls, downloads, and public endpoints in the preview.
- [x] Update the migration ledger with verified results and any remaining external-media limitations.

# Follow-up

- [x] Create a downloadable ZIP containing all 30,191 protected artwork images as validated WebP files and an export manifest; all images retrieved, archive integrity checked, and saved to Files.
- [x] Link all 7,597 verified Melody Market WebP copies into the artwork manifest, preserving every existing source key and the deterministic two-space JSON format. All 17,216 mappings remain present.
- [x] Bake the next 1,500 unbaked catalogue images with resumable checkpoints: 1,494 succeeded and 6 source images failed.
- [x] Automatically continue `batch3` with the queued 5,000 images: 4,999 succeeded and 1 failed. The queue completed all 6,500 slots without expanding its target.
- [x] Bake the final 6,490 images in batches of 1,500: 6,482 succeeded, 8 source images are missing upstream. 30,191 of 30,199 catalogue images now have saved copies.
- [x] Restore the remaining 287 broken cover pointers using the recovered images in the verified export.
- [x] Superseded local artwork storage with the user's request to serve covers from GitHub.

# Remote artwork

- [x] Verify a fixed upstream GitHub version serves saved WebP covers via jsDelivr.
- [x] Switch artwork resolution and tests to remote covers, retaining original-provider fallback.
- [x] Verify remote covers on home/song pages and failure fallback in the preview, then remove the 30,191 local cover files (402,237,780 bytes).
- [x] Run all 131 tests and confirm build checks pass; save the source changes.

# Player appearance

- [x] Add larger rounded artwork, gradient surfaces, a luminous wave timeline, and a circling electric border without changing content or playback logic.
- [x] Check desktop and 360px mobile player appearance, seek/pause/minimise/close controls and reduced-motion behavior; all 57 player tests and build checks pass. Short screens scroll to retain all existing content.

# Player refinement

- [x] Match layered waves to the played portion and move next-song information into the header.
- [x] Fit the full player without scrolling and verify phone, landscape and desktop controls.
- [x] Replace the slow 2.8s wave drift with a rhythmic ~1.1s two-pulse beat; verified in the preview on phone, landscape and desktop.

# Colourful player bars

- [x] Replace timeline waves with rounded colourful bars matching the GIF.
- [x] Share the bars and rhythm with the minimised player and music playback loading indicators.
- [x] Verify real audio playback and seeking, pause, minimising, simulated buffering, reduced motion and close; confirm no scrolling at 360×575, 320×480, 740×360 and 1280×1800. Relevant player, song action and carousel tests pass.

# Artwork download optimisation

- [x] Replace the full runtime artwork lookup with deterministic saved-cover addresses and a bounded small cache, preserving the eight unsaved covers and provider fallback.
- [x] Verify all 30,191 addresses, prevent accidental runtime manifest imports, and run the relevant tests.
- [x] Check artwork on home, song and player views, including provider fallback, without changing the UI; confirm preview checks and save changes.

# Playback performance

- [x] Isolate time, duration and buffered updates from stable player controls; keep timeline subscriptions in seek/status displays.
- [x] Run regression tests proving playback ticks do not rerender song lists and preserve player behaviour; all 134 tests pass.
- [x] Verify artwork, fallback and playback controls in the running app and confirm checks pass; phone-sized preview has no page errors.

# Production optimisation

- [x] Shrink the redirect-only pages (discover, top10, kadongo-kamu) to their redirects and remove the five unused captured stylesheets; 12,786 dead lines removed, 134 tests pass, redirects verified in the preview.
- [x] Remove the unused scraped images in public/site-assets (18 MB on disk); no runtime references remain.
- [ ] Load two Montserrat weights instead of five, with preconnect hints and system font fallbacks.
- [ ] Replace the player's blurred overlay with a solid tint and keep the equalizer bars on the GPU.
- [ ] Cache the extra catalogue shards and lengthen the search pause before fetching.
- [ ] Re-check audio caching once the provider grants the headers needed for offline storage.
