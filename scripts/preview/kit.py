"""Run a theme mod inside Claude Code's test kit and return what it printed.

Usage:
  python3 -I scripts/preview/kit.py discover <plugin-dir> <plugin-name> <out.json>
  python3 -I scripts/preview/kit.py capture  <plugin-dir> <plugin-name> <scene> "<command args>" <out.json> [light|dark]

The mod is copied into research/work/kit/<name>, its own tests are removed, one of our templates
(discover.test.ts.tpl or capture.test.ts.tpl, with stubs.ts.part) is added, and `claude plugin test`
runs it: no session, no network, and every mods-API call is answered by a stub or refused.
Needs Claude Code 2.1.319+; CLAUDE_BIN picks the binary (default: newest bundled with Claude Desktop).
"""
import glob, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def claude_bin():
    if os.environ.get('CLAUDE_BIN'):
        return os.environ['CLAUDE_BIN']
    found = glob.glob(os.path.expanduser('~/Library/Application Support/Claude/claude-code/*/*/claude.app/Contents/MacOS/claude'))
    key = lambda p: [int(x) for x in re.findall(r'/claude-code/(\d+)\.(\d+)\.(\d+)/', p)[0]]
    return sorted(found, key=key)[-1] if found else 'claude'


def run_kit(mode, src, name, fill):
    work = f'{ROOT}/research/work/kit/{name}'
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(src, work, ignore=shutil.ignore_patterns('.git', '.in_use', 'node_modules'))
    for f in glob.glob(f'{work}/**/*.test.ts', recursive=True) + glob.glob(f'{work}/**/*.test.tsx', recursive=True):
        os.remove(f)
    tpl = open(f'{HERE}/{mode}.test.ts.tpl').read().replace('__STUBS__', open(f'{HERE}/stubs.ts.part').read().rstrip())
    for k, v in fill.items():
        tpl = tpl.replace(k, v.replace("'", "\\'"))
    os.makedirs(f'{work}/tests', exist_ok=True)
    open(f'{work}/tests/{mode}.test.ts', 'w').write(tpl)
    p = subprocess.run([claude_bin(), 'plugin', 'test'], cwd=work, capture_output=True, text=True, timeout=180)
    out = p.stdout + p.stderr
    open(f'{work}/test-output.txt', 'w').write(out)
    m = re.search(r'@@' + mode.upper() + r'@@(.*?)@@END@@', out, re.S)
    if not m:
        raise SystemExit(f'{mode} failed for {name}:\n' + out[-1500:])
    return json.loads(m.group(1))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'discover':
        _, _, src, name, out = sys.argv
        d = run_kit('discover', src, name, {})
    else:
        _, _, src, name, scene, apply, out, *rest = sys.argv
        cmd, _, args = apply.partition(' ')
        d = run_kit('capture', src, name, {'__PLUGIN__': name, '__SCENE__': scene, '__CMD__': cmd, '__ARGS__': args, '__SCHEME__': rest[0] if rest else ''})
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(d, open(out, 'w'), indent=1)
    if mode == 'capture':
        print(f"{out}: scene {d.get('scene')}, svg {len(d.get('svg') or '')} chars, theme.set {len(d.get('sets') or [])}")
    else:
        print(f"{out}: commands {[c['name'] for c in d['commands']]}, theme.set {len(d['sets'])}")
