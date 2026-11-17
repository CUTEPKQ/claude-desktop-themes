"""Correct each pending theme's window kind from what the mod itself sets, and queue it for a new preview.

Usage: python3 -I scripts/preview/fix-windows.py
Window kind comes from the captured theme.set call: overrideColorScheme first, else which window kinds its
color palette covers (one kind, or both). Themes with a palette, or whose kind changed, get preview/video
reset to null so run-pending.sh draws them again with their own colors.
"""
import glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
changed = requeued = 0
for f in sorted(glob.glob(f'{ROOT}/themes/*/entry.json')):
    e = json.load(open(f))
    if e['status'] != 'pending':
        continue
    slug = os.path.basename(os.path.dirname(f))
    for p in e['plugins']:
        for t in p['themes']:
            cap = f'{ROOT}/research/work/captures/{slug}/{t["id"]}.json'
            if not os.path.exists(cap):
                continue
            last = (json.load(open(cap)).get('sets') or [{}])[-1]
            kinds = sorted(((last.get('colors') or {}).get('inputs') or {}).keys())
            window = last.get('overrideColorScheme') or (kinds[0] if len(kinds) == 1 else ('both' if len(kinds) == 2 else t['window']))
            if window != t['window']:
                changed += 1
            if window != t['window'] or kinds:
                for k in ('preview', 'video'):
                    if t.get(k) and os.path.exists(f'{ROOT}/docs/previews/{slug}/' + t[k].removeprefix('previews/')):
                        os.remove(f'{ROOT}/docs/previews/{slug}/' + t[k].removeprefix('previews/'))
                t['window'], t['preview'] = window, None
                t.pop('video', None)
                requeued += 1
    ws = {t['window'] for p in e['plugins'] for t in p['themes']}
    has = {'light'} & ws or ('both' in ws and {'light'}) or set()
    has |= {'dark'} & ws or ('both' in ws and {'dark'}) or set()
    e['tags'] = [x for x in ['light', 'dark'] if x in has] + [x for x in e['tags'] if x not in ('light', 'dark')]
    json.dump(e, open(f, 'w'), indent=2, ensure_ascii=False)
    open(f, 'a').write('\n')
print(f'window kind changed: {changed}; queued for a new preview: {requeued}')
