# Contributing

## Suggest a theme

[Open a "Suggest a theme" issue](../../issues/new?template=suggest-theme.yml) with the repository's address. Your own themes and other people's are both welcome. Read [CRITERIA.md](CRITERIA.md) first: only themes are listed, and a theme needs an open source license.

You don't need to record previews or write the entry. A maintainer does both, so every preview in the list looks the same.

## What a maintainer does

1. **Read the code.** Run `claude plugin validate <plugin folder>` on a clone to list the events the mod handles and the calls it makes, then read the hooks against [CRITERIA.md](CRITERIA.md).
2. **Install the reviewed commit** in the desktop app and check that each theme shows, that text stays readable, and that motion stops under the system's reduced-motion setting.
3. **Add the entry** at `themes/<slug>/entry.json`, following [`schema/entry.schema.json`](schema/entry.schema.json).
4. **Generate the previews** (see below); they land in `docs/previews/<slug>/`, where the website and the README both read them.
5. **Build**: `node scripts/build.mjs` writes the gallery in `README.md`, the website data in `docs/data.json`, and `.claude-plugin/marketplace.json`. Commit them with the entry.
6. **Validate the marketplace**: `claude plugin validate .` from the repository root.

### An entry

```json
{
  "$schema": "../../schema/entry.schema.json",
  "title": "Koi Backdrop",
  "repo": "owner/repo",
  "commit": "<full 40-character SHA that was reviewed>",
  "author": "owner",
  "license": "MIT",
  "status": "listed",
  "reviewed": "2026-11-16",
  "summary": "One sentence on what you see.",
  "tags": ["dark", "animated"],
  "plugins": [
    {
      "name": "<name in the plugin's plugin.json>",
      "path": "<folder of the plugin, if not the repo root>",
      "command": "/koi",
      "themes": [
        { "id": "koi", "title": "Koi", "window": "dark", "preview": "previews/koi.webp" }
      ]
    }
  ]
}
```

Add `"fanMadeOf": "..."` together with the `fan-made` tag when the theme is built on someone else's characters, game, film or artwork.

### Previews

Previews are generated, not recorded, so every theme is shown the same way. Once the entry exists (with `"preview": null` for each theme):

```bash
python3 -I scripts/preview/run.py <slug>               # every theme in the entry
python3 -I scripts/preview/run.py <slug> --only <id>   # one theme
```

For each theme it:

1. fetches the repo at the pinned commit into `research/work/src/`
2. runs the mod in Claude Code's test kit (`claude plugin test`), applies the theme with its command, and records the `theme.set` call and the SVG the mod draws at the desktop app's `Backdrop` site. The kit loads only the mod's own files and answers every mods-API call with a stub, so nothing reaches your machine or the network.
3. draws a static mock of the Code tab with the [sample conversation](previews/sample-session.md) over that backdrop, pauses every animation and seeks it frame by frame (7 s at 15 fps, 1200 × 750), so each run gives the same frames
4. writes `previews/<id>.webp` (shown in the README) and `previews/<id>.mp4`, and fills in `preview` and `video`
5. checks that motion stops under the system's reduced-motion setting, rebuilds the README, and prints a report

About 20 seconds per theme. Needs Claude Code 2.1.319 or later (the script uses the newest copy bundled with Claude Desktop; set `CLAUDE_BIN` to choose another), Ego Lite's `ego-browser`, `ffmpeg` and `img2webp` (`brew install ffmpeg webp`).

The mock is close to the app, not identical: fonts, spacing and the glass are approximations, and a theme's own text colors are not applied yet. Still check each theme once in the real app before listing it.

`scripts/make-preview.sh <recording.mov> <out-base>` turns a real screen recording into the same two files, for a theme the generator can't draw.

## Updating an entry

When an author ships changes, a maintainer reviews the new commit before moving `commit` and `reviewed`. Open a "Suggest a theme" issue to ask for an update.

## Reporting a broken theme

[Open a "Broken theme" issue](../../issues/new?template=broken-theme.yml) with the app version from `/status`. A theme still broken two weeks after it is marked broken is removed.

## Removal requests

Rights holders and theme authors can [ask for removal](../../issues/new?template=takedown.yml). The entry is removed without discussion.
