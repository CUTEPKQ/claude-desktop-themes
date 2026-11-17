# Inclusion criteria

This list collects **theme mods for the Code tab of the Claude desktop app**, and nothing else. Every entry is installed, recorded and read by a maintainer before it goes in.

## What counts as a theme

A Claude Code plugin whose mod changes how the desktop window looks, through the theme API: `$.theme.set(...)`, or the older `$.ui.backdrop(...)` on earlier app versions.

A theme may change:

- colors, for light and dark windows
- the backdrop behind the chat, still or animated
- the glass over the backdrop (blur, tint, opacity)

Everything a theme shows must be drawn through the theme API, on the backdrop layer. A backdrop that changes with what Claude is doing (a tool call starting, a turn ending, an error, waiting for approval) is a theme; such entries are tagged **reactive**. So is one that follows the clock or the system's light and dark setting.

A theme may not add anything outside the backdrop layer. Mods that also draw panes, bands, status lines or toasts, play sounds, or register commands beyond choosing and previewing their own themes are out of scope, even when the rest is a theme.

The official `theme-examples` plugin is listed in its own section as the reference, whatever it bundles.

## Hard requirements

An entry must meet all of these.

1. **Theme only.** As defined above.
2. **Stays inside the mod.** It does not write to the app's `extensions` folder, set environment variables such as `REACT_PROFILE`, patch `Claude.app`, install certificates, or run a local proxy.
3. **Passes code review.** No network requests to other hosts, no shell commands, no reading of project files, environment variables or the transcript beyond what is needed to tell which project or session a theme belongs to. Hooks are used only to apply, clear or change the theme. A reactive theme reads only the kind of event (which tool started, whether it failed, that a turn ended); it never reads the prompt, Claude's replies, tool inputs or outputs, or file contents. It may also read session figures that carry no content: how full the context is (`$.session.usage`) and the list of subagents with their status (`$.agent.list`). A theme may read files in its own plugin folder, and a settings file that the user puts in the project for that theme.
4. **Runs.** It installs and shows its theme on the current desktop app version, on macOS at least.
5. **Readable.** Body text meets WCAG AA contrast against the surfaces behind it. Animation stops when the system asks for reduced motion.
6. **Open source license.** MIT, Apache-2.0, BSD, ISC, MPL-2.0, CC0 or another OSI-approved license. For a repository with no license, we may open an issue asking the author to add one.
7. **Public repository**, installable with `/plugin install` or from Settings → Plugins.

## Curation

Meeting the requirements does not guarantee a place. Maintainers pick for visual quality and for having an idea of its own. A plain gradient, or a near copy of a theme already listed, is not added.

## Fan-made themes

Themes built on someone else's characters, games, films or artwork are accepted, marked **fan-made**. A rights holder can ask for removal by opening an issue, and the entry is removed without discussion.

## How entries are listed

- Entries carry tags that can be filtered on: **light**, **dark**, **animated** or **still**, **reactive**, **fan-made**.
- Each entry is pinned to a commit. Updates are reviewed again before the pin moves.
- A repository with several themes is one entry, with a preview for each theme.
- Theme plugins from a larger mod collection are listed one by one; the collection itself is not.
- Previews are recorded by the maintainers in the app, at the same window size and with the same sample conversation, in light and dark where the theme has both.

## Removal

An entry that stops working on a new app version is marked **broken**. If it is still broken two weeks later, it is removed. It can come back once fixed.
