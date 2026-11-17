"""Draft themes/<slug>/entry.json (status "pending") for repos that passed screening, from discovery output.

Usage: python3 -I scripts/preview/draft-entries.py < research/work/pass.txt

For each plugin: a scene set at session start is one theme; a command whose reply lists choices
("/cmd name  Title", "- `name`: ...", "· name  Title") is a pack, one theme per choice.
Window kind and tags are first guesses; previews fill in later and a maintainer corrects the rest.
Existing entries are left alone.
"""
import csv, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
meta = {r[1]: r for r in csv.reader(open(f'{ROOT}/research/raw/meta.tsv'), delimiter='\t') if len(r) >= 5}
screen = {r['repo']: r for r in csv.DictReader(open(f'{ROOT}/research/raw/screening.tsv'), delimiter='\t')}
FAN = {'A-z-i-z-z/end-portal-claude-theme': 'Minecraft', 'snerror/lich-king-theme': 'World of Warcraft',
       'mrandika/erid-dome-claude-theme': 'Project Hail Mary'}
SKIP = {'list', 'help', 'off', 'on', 'still', 'move', 'quiet', 'sound', 'music', 'size', 'reset', 'demo', 'session', 'project'}


def choices(cmd, text):
    out = []
    for line in (text or '').splitlines():
        m = (re.match(rf'\s*/{re.escape(cmd)}\s+([a-z0-9][a-z0-9-]*)\s{{2,}}(.+)', line)
             or re.match(r'\s*[-·•]\s*`?([a-z0-9][a-z0-9-]*)`?\s*[:\s—-]\s*(.+)', line))
        if m and m.group(1) not in SKIP:
            title = re.split(r'[:—(]', m.group(2))[0].strip() or m.group(1)
            window = 'light' if re.search(r'\blight\b|淺色|浅色', line, re.I) else ('dark' if re.search(r'\bdark\b|深色', line, re.I) else None)
            out.append((m.group(1), title, window))
    return out


def scheme(sets):
    for s in reversed(sets):
        v = s.get('overrideColorScheme') or (s.get('backdrop') or {}).get('colorScheme')
        if v in ('light', 'dark'):
            return v
    return 'dark'


made = 0
for repo in [l.strip() for l in sys.stdin if l.strip()]:
    slug = re.sub(r'[^a-z0-9]+', '-', repo.split('/')[1].lower())
    for junk in ('claude-code-', 'claude-desktop-', 'claude-', '-claude-code', '-claude', '-themes', '-theme', '-tema'):
        slug = slug.replace(junk, '-') if junk.startswith('-') and junk.endswith('-') else (slug[len(junk):] if slug.startswith(junk) else (slug[:-len(junk)] if slug.endswith(junk) else slug))
    slug = slug.strip('-') or re.sub(r'[^a-z0-9]+', '-', repo.split('/')[1].lower())
    if os.path.exists(f'{ROOT}/themes/{slug}/entry.json'):
        slug = f"{repo.split('/')[0].lower()}-{slug}"
    if os.path.exists(f'{ROOT}/themes/{slug}/entry.json'):
        continue
    clone = f"{ROOT}/research/clones/{repo.replace('/', '__', 1)}"
    commit = subprocess.run(['git', '-C', clone, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    plugins = []
    for f in sorted(glob.glob(f"{ROOT}/research/work/discover/{repo.replace('/', '__', 1)}~*.json")):
        rel = os.path.basename(f).split('~', 1)[1][:-5].replace('~', '/')
        rel = '' if rel == '.' else rel
        name = json.load(open(os.path.join(clone, rel, '.claude-plugin/plugin.json')))['name']
        d = json.load(open(f))
        themes, command = [], None
        for c in d['commands']:
            reply = next((r.get('text') for r in d['replies'] if r['command'] == c['name'] and r['args'] == ''), '')
            found = choices(c['name'], reply)
            if len(found) >= 2:
                command = '/' + c['name']
                themes = [{'id': i, 'title': t, 'window': w or scheme(d['sets']), 'preview': None} for i, t, w in found]
                break
        if not themes:
            scenes = [(s.get('backdrop') or {}).get('scene') or (s.get('backdrop') or {}).get('id') for s in d['sets']]
            scenes = [s for s in scenes if s]
            sid = scenes[-1] if scenes else name
            command = None  # applied at session start
            themes = [{'id': sid, 'title': name.replace('-', ' ').title(), 'window': scheme(d['sets']), 'preview': None}]
        p = {'name': name}
        if rel:
            p['path'] = rel
        if command:
            p['command'] = command
        p['themes'] = themes
        plugins.append(p)
    if not plugins:
        print('no plugins discovered:', repo)
        continue
    m = meta.get(repo, ['0', repo, '', 'MIT', ''])
    windows = {t['window'] for p in plugins for t in p['themes']}
    tags = sorted(windows & {'light', 'dark'}, key=['light', 'dark'].index) + ['animated']
    if screen.get(repo, {}).get('reactive'):
        tags.append('reactive')
    entry = {'$schema': '../../schema/entry.schema.json', 'title': plugins[0]['themes'][0]['title'] if len(plugins) == 1 and len(plugins[0]['themes']) == 1 else repo.split('/')[1].replace('-', ' ').title(),
             'repo': repo, 'commit': commit, 'author': repo.split('/')[0], 'license': m[3], 'status': 'pending',
             'reviewed': '2026-11-16', 'summary': (m[4] or repo)[:200], 'tags': tags, 'plugins': plugins}
    if repo in FAN:
        entry['fanMadeOf'] = FAN[repo]
        entry['tags'].append('fan-made')
    os.makedirs(f'{ROOT}/themes/{slug}', exist_ok=True)
    json.dump(entry, open(f'{ROOT}/themes/{slug}/entry.json', 'w'), indent=2, ensure_ascii=False)
    open(f'{ROOT}/themes/{slug}/entry.json', 'a').write('\n')
    made += 1
    print(f"{slug:<36} {sum(len(p['themes']) for p in plugins):>3} themes  {repo}")
print('drafted', made)
