<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `add_connector` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->

## Architecture

- Keep the music catalogue as bundled static JSON under `public/data/music-catalog/` and `src/data/`; the source app has no database or authentication, and its external media providers remain the source for audio, artwork, and downloads.
- Keep cover binaries out of this repository; resolve `src/data/baked-artwork.json` paths through a commit-pinned jsDelivr GitHub base in `src/lib/music/artwork.ts` to reduce source size and preserve links when upstream files change. Keep original provider fallback for unmapped or unavailable covers.
- Keep player ornamentation in CSS and aria-hidden decoration; retain the native seek input and shared audio state so visual updates cannot alter playback. Reuse EqualizerBars for timeline, minimised player and music loading to keep their rhythm consistent. Decorative animation respects reduced-motion preferences. Size the main player to the viewport with artwork taking remaining space, keep next-song information in the header, and clip timeline bars to played progress so all controls remain visible without scrolling.
