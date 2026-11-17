# Sample session for previews

Every preview shows this same conversation, so themes can be compared side by side. Set it up once in a scratch project, then replay it for each theme.

## Setup

- A scratch git repository named `recipes` with one file, `app.js`, holding a list of recipe cards.
- Claude Desktop, Code tab, local session in that folder. Window 1440 × 900, sidebar closed.
- Apply the theme, send one throwaway message so the backdrop shows, then `/clear`.

## Conversation

1. You: `add a cook time badge to each recipe card`
2. Claude reads and edits `app.js`, then replies in two short lines, e.g. "Done! Every recipe card now shows a cook time badge under its title."
3. You: `ship it`
4. Claude replies with a line that contains the word "merged", e.g. "Checks passed and the pull request is merged. Cook time badges are live!"

## Recording

- Record the window at 2× (macOS: Cmd+Shift+5, "Record Selected Portion").
- For still-moving backdrops, record 10 seconds after step 4 and cut a 7-second loop.
- For reactive themes, start recording before step 3 so the clip shows Claude working and the turn ending.
- Convert: `scripts/make-preview.sh recording.mov docs/previews/<slug>/<id> <start> 7`
