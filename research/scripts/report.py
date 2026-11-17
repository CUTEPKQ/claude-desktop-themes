import csv, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(f'{R}/raw/screening.tsv'), delimiter='\t'))
man = {r['repo']: r for r in csv.DictReader(open(f'{R}/raw/manual.tsv'), delimiter='\t')}
FAN = {'A-z-i-z-z/end-portal-claude-theme': 'Minecraft', 'snerror/lich-king-theme': 'World of Warcraft', 'mrandika/erid-dome-claude-theme': 'Project Hail Mary',
       'UNKNOWNREM/chibi-theme-for-claude-code': 'character art by ZipZipPipe', 'arjkul/vice-sunset': 'GTA VI', 'chinosk6/Claude-Desktop-Bad-Apple': 'Bad Apple!!'}
for r in rows:
    m = man.get(r['repo'])
    r['note'] = m['note'] if m else ''
    if m: r['verdict'] = m['verdict'] if not (m['verdict'] == 'pass' and r['verdict'] == 'needs-license') else 'needs-license'
    r['fan'] = FAN.get(r['repo'], '')
def why(r):
    out = [f for f in r['flags'].split() if f.startswith(('NOT-A','NO-THEME','EXTRA','RISKY','SRC:inj'))]
    return '; '.join(out).replace('|', ', ')
link = lambda r: f"[{r['repo']}](https://github.com/{r['repo']})"
tags = lambda r: ' '.join(filter(None, ['reactive' if r['reactive'] else '', f"fan-made ({r['fan']})" if r['fan'] else '']))
L = ['# Rough screening', '',
     'Static screening of the 103 candidates in `candidates.md` against `../CRITERIA.md`, done 2026-11-16. Nothing was installed or run.',
     'Method: `claude plugin validate` on every plugin folder (lists the events each mod handles and the API calls it makes, without running it), plus a grep of the sources and a manual read of the flagged hooks. Scripts in `scripts/`, raw output in `raw/`.',
     'Not checked yet: whether it actually runs, contrast, reduced motion, visual quality (curation), and the full code review. Passing here only means nothing disqualifying was found.', '']
groups = [('pass', 'Pass'), ('borderline', 'Borderline: your call'), ('needs-license', 'Would pass, but no license'), ('check', 'Still to check'), ('exclude', 'Excluded')]
for key, title in groups:
    g = [r for r in rows if r['verdict'] == key]
    if not g: continue
    g.sort(key=lambda r: (-int(r['stars'] or 0) if r['stars'].isdigit() else 0, r['repo'].lower()))
    L += [f'## {title} ({len(g)})', '']
    if key == 'exclude':
        L += ['| Repo | Why |', '|---|---|'] + [f"| {link(r)} | {r['note'] or why(r)} |" for r in g]
    else:
        L += ['| ★ | Repo | License | Plugins | Tags | Note |', '|---|---|---|---|---|---|']
        L += [f"| {r['stars']} | {link(r)} | {r['license']} | {r['plugins']} | {tags(r)} | {r['note']} |" for r in g]
    L.append('')
open(f'{R}/screening.md', 'w').write('\n'.join(L))
import collections; print(collections.Counter(r['verdict'] for r in rows))
