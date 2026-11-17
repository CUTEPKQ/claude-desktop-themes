"""Rough screening: parse `claude plugin validate` output + grep sources. Static only, runs nothing from clones."""
import csv, os, re, glob, json, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = {r[1]: r for r in csv.reader(open(f'{R}/raw/meta.tsv'), delimiter='\t') if len(r) >= 5}
THEME_UI = {'Backdrop', 'AbovePrompt', 'AbovePromptList', 'Placed'}   # picker strip / card allowed
REACTIVE = re.compile(r'^(tool\.|turn\.|prompt\.|agent\.|session\.(compact|append|measure)|classic\.|ui\.message)')
RISKY_CALL = re.compile(r'^\$\.(process|http|model|fs\.write|session\.(messages|turns)|settings|agent\.(spawn|register))')
CHECK_CALL = re.compile(r'^\$\.fs\.(read|list)')
EXTRA_CALL = re.compile(r'^\$\.ui\.(panes|open|close|blit|ask)')
SRC_FLAGS = {
  'injects-extension': r'REACT_PROFILE|launchctl|Application Support/Claude/extensions|Claude-Data|%APPDATA%\\\\Claude',
  'child-process': r'child_process|execSync|spawnSync',
  'network': r'fetch\(\s*[\'"`]https?://|XMLHttpRequest|new WebSocket',
  'sound': r'new Audio\(|AudioContext|\.mp3[\'"]|\.wav[\'"]',
}
per = collections.defaultdict(lambda: dict(plugins=0, hooks=set(), calls=set(), ui=set(), env=set(), failed=0))
for f in glob.glob(f'{R}/raw/validate/*.txt'):
    repo = os.path.basename(f)[:-4].split('~')[0].replace('__', '/', 1)
    t = open(f, errors='ignore').read(); p = per[repo]; p['plugins'] += 1
    if 'Validation passed' not in t: p['failed'] += 1
    for line in t.splitlines():
        if ' hooks: ' in line:
            for h in line.split(' hooks: ', 1)[1].split(', '):
                p['hooks'].add(h.split('{')[0].strip())
                m = re.search(r'component=([A-Za-z]+)', h)
                if m: p['ui'].add(m.group(1))
        elif ' calls: ' in line:
            for c in re.split(r',\s*(?=\$\.)', line.split(' calls: ', 1)[1]):
                p['calls'].add(c.split(' (')[0].strip())
        elif ' env reads: ' in line:
            for e in line.split(' env reads: ', 1)[1].split(', '):
                if e.strip() not in ('nothing', 'CLAUDE_CODE_HOST_SESSION_ID'): p['env'].add(e.strip())
rows = []
for repo in sorted(set(per) | {l.strip() for l in open(f'{R}/raw/cands.txt') if l.strip()}):
    d = f"{R}/clones/{repo.replace('/', '__', 1)}"
    src = ''
    for fp in glob.glob(d + '/**/*', recursive=True):
        if '/.git/' in fp or 'node_modules' in fp or not os.path.isfile(fp): continue
        if fp.rsplit('.', 1)[-1].lower() in ('js','mjs','cjs','ts','tsx','jsx','sh','ps1','json','md','py','plist'):
            try: src += open(fp, errors='ignore').read() + '\n'
            except Exception: pass
    p = per.get(repo, dict(plugins=0, hooks=set(), calls=set(), ui=set(), env=set(), failed=0))
    flags = []
    if p['plugins'] == 0: flags.append('NOT-A-PLUGIN')
    if p['failed']: flags.append(f"validate-failed:{p['failed']}/{p['plugins']}")
    themeapi = any(c in p['calls'] for c in ('$.theme.set', '$.ui.backdrop')) or 'Backdrop' in p['ui']
    if p['plugins'] and not themeapi and not p['failed']: flags.append('NO-THEME-API')
    extra_ui = sorted(p['ui'] - THEME_UI) + sorted(c for c in p['calls'] if EXTRA_CALL.match(c))
    if extra_ui: flags.append('EXTRA-UI:' + '|'.join(extra_ui))
    risky = sorted(c for c in p['calls'] if RISKY_CALL.match(c))
    if risky: flags.append('RISKY:' + '|'.join(risky))
    chk = sorted(c for c in p['calls'] if CHECK_CALL.match(c))
    if chk: flags.append('READS:' + '|'.join(chk))
    if p['env']: flags.append('ENV:' + '|'.join(sorted(p['env'])))
    for k, rx in SRC_FLAGS.items():
        if re.search(rx, src): flags.append('SRC:' + k)
    reactive = sorted(h for h in p['hooks'] if REACTIVE.match(h))
    m = meta.get(repo, ['?', repo, '?', '-', ''])
    hard = [f for f in flags if f.startswith(('NOT-A-PLUGIN','NO-THEME-API','EXTRA-UI','RISKY','SRC:injects'))]
    lic = m[3]
    if lic in ('-', 'NOASSERTION', ''): flags.append('NO-LICENSE')
    verdict = 'exclude' if hard else ('needs-license' if 'NO-LICENSE' in flags else ('check' if any(f.startswith(('validate-failed','ENV','READS','SRC:')) for f in flags) else 'pass'))
    rows.append(dict(repo=repo, stars=m[0], license=lic, plugins=p['plugins'], reactive='|'.join(reactive), flags=' '.join(flags), verdict=verdict, desc=m[4]))
with open(f'{R}/raw/screening.tsv', 'w') as fo:
    w = csv.DictWriter(fo, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
print(collections.Counter(r['verdict'] for r in rows))
