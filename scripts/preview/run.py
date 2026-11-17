"""Generate previews for one gallery entry, end to end.

Usage: python3 -I scripts/preview/run.py <slug> [--only <theme-id>] [--src <plugin-dir>]

For each theme in themes/<slug>/entry.json:
  1. fetch the entry's repo at its pinned commit into research/work/src/<slug> (or use --src)
  2. capture.sh: run the mod in Claude Code's test kit to get its Backdrop SVG and theme.set call
  3. render.sh: draw the mock app over that backdrop, frame by frame, into WebP + MP4
  4. write the preview and video paths back into entry.json
Then rebuild the README and marketplace, and print a report.

Nothing from the theme runs outside the test kit's sandbox: the kit loads only the mod's own files,
and every mods-API call goes to a stub.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
slug = args[0]
only = args[args.index('--only') + 1] if '--only' in args else None
src_override = args[args.index('--src') + 1] if '--src' in args else None

entry_path = f'{ROOT}/themes/{slug}/entry.json'
entry = json.load(open(entry_path))
run = lambda *cmd, **kw: subprocess.run(cmd, check=True, **kw)


def checkout():
    if src_override:
        return src_override
    clone = f"{ROOT}/research/clones/{entry['repo'].replace('/', '__', 1)}"
    if os.path.isdir(clone):
        have = subprocess.run(['git', '-C', clone, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        if have == entry['commit']:
            return clone
    dest = f'{ROOT}/research/work/src/{slug}'
    if os.path.isdir(f'{dest}/.git'):
        have = subprocess.run(['git', '-C', dest, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        if have == entry['commit']:
            return dest
        run('rm', '-rf', dest)
    os.makedirs(dest, exist_ok=True)
    run('git', 'init', '-q', dest)
    run('git', '-C', dest, 'fetch', '-q', '--depth', '1', '--filter=blob:limit=5m', f"https://github.com/{entry['repo']}.git", entry['commit'])
    run('git', '-C', dest, 'checkout', '-q', 'FETCH_HEAD')
    return dest


src = checkout()
report = []
for plugin in entry['plugins']:
    pdir = os.path.join(src, plugin.get('path') or (entry.get('path') if entry.get('official') else '') or '')
    command = (plugin.get('command') or '').lstrip('/')
    for theme in plugin['themes']:
        if only and theme['id'] != only:
            continue
        kinds = ['light', 'dark'] if theme['window'] == 'both' else [theme['window']]
        cap = f'{ROOT}/research/work/captures/{slug}/{theme["id"]}.json'
        os.makedirs(os.path.dirname(cap), exist_ok=True)
        apply = f'{command} {theme["id"]}' if command else ''
        run(f'{ROOT}/scripts/preview/capture.sh', pdir, plugin['name'], theme['id'], apply, cap)
        for kind in kinds:
            name = theme['id'] if len(kinds) == 1 else f'{theme["id"]}-{kind}'
            base = f'{ROOT}/docs/previews/{slug}/{name}'
            run(f'{ROOT}/scripts/preview/render.sh', cap, base, kind)
            r = json.load(open(base + '.report.json'))
            os.remove(base + '.report.json')
            report.append((theme['id'], kind, r))
        # The first kind is the one shown in the README; both files stay in previews/.
        first = theme['id'] if len(kinds) == 1 else f'{theme["id"]}-{kinds[0]}'
        theme['preview'] = f'previews/{first}.webp'
        theme['video'] = f'previews/{first}.mp4'

with open(entry_path, 'w') as f:
    json.dump(entry, f, indent=2, ensure_ascii=False)
    f.write('\n')
run('node', f'{ROOT}/scripts/build.mjs')

print('\ntheme                 window  reduced motion stops  webp KB')
for tid, kind, r in report:
    flag = 'yes' if r['reducedMotionStops'] else 'NO'
    print(f'{tid:<21} {kind:<7} {flag:<21} {r["webpBytes"] // 1024}')
