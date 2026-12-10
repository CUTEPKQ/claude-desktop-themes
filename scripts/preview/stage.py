"""Build the preview stage: a mock of the desktop app's Code tab, with a theme's backdrop behind it.

Usage: python3 -I scripts/preview/stage.py <capture.json> <out.html> [light|dark]

The mock follows the sample session in previews/sample-session.md. It is an approximation of the app,
not the app itself: fonts, spacing and the glass are close, not identical.
"""
import html, json, sys

cap = json.load(open(sys.argv[1]))
out = sys.argv[2]
last = (cap.get('sets') or [{}])[-1]
backdrop = last.get('backdrop') or {}
scheme = sys.argv[3] if len(sys.argv) > 3 else (last.get('overrideColorScheme') or backdrop.get('colorScheme') or 'dark')
glass = backdrop.get('glass') or {}
blur = float(glass.get('blur', 16))
tint = glass.get('tint') or ('#14143a' if scheme == 'dark' else '#f4f1ea')
opacity = float(glass.get('opacity', 0.5))

# App colors: the app's defaults, or the theme's own palette when it sets one (makeColors output:
# a gray ramp where gray-0 is the lightest and gray-900 the darkest, in either window kind).
C = {
    'dark': dict(text='#ecebf3', muted='#a3a1b5', bubble='rgba(16,16,36,.55)', border='rgba(255,255,255,.16)', prompt='#0d0d22', added='#5fd38a'),
    'light': dict(text='#1f1d1a', muted='#6b675f', bubble='rgba(255,255,255,.6)', border='rgba(0,0,0,.12)', prompt='#fbfaf7', added='#2f9e57'),
}[scheme]


def rgba(hex_, a):
    h = hex_.lstrip('#')
    return f'rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})' if len(h) == 6 else hex_


inputs = ((last.get('colors') or {}).get('inputs') or {})
pal = inputs.get(scheme)
svg = cap.get('svg') or ''
accent = None
if pal:
    g = lambda k, d: pal.get(k) or d
    if scheme == 'dark':
        C.update(text=g('gray-50', C['text']), muted=g('gray-350', C['muted']), prompt=g('gray-850', C['prompt']),
                 bubble=rgba(g('gray-750', '#202030'), .6), border=rgba(g('gray-500', '#888888'), .45))
    else:
        C.update(text=g('gray-850', C['text']), muted=g('gray-500', C['muted']), prompt=g('gray-20', C['prompt']),
                 bubble=rgba(g('gray-50', '#ffffff'), .65), border=rgba(g('gray-300', '#999999'), .45))
    C['added'] = pal.get('role-success-400') or pal.get('role-accent-400') or C['added']
    accent = pal.get('role-accent-fill') or pal.get('role-accent-400')
    # Palette-only themes (no backdrop SVG and no glass tint): paint the window with the theme's own surfaces.
    if not svg and not glass.get('tint'):
        opacity = 0.0
        if scheme == 'dark':
            tint = g('gray-850', g('gray-900', tint))
            C.update(prompt=g('gray-830', g('gray-800', C['prompt'])),
                     bubble=rgba(g('gray-800', '#202030'), .85),
                     border=rgba(g('gray-500', '#888888'), .35))
        else:
            tint = g('gray-10', g('gray-0', tint))
            C.update(text=g('gray-900', C['text']),
                     prompt=g('gray-0', C['prompt']),
                     bubble=rgba(g('gray-20', '#eaeaea'), .85),
                     border=rgba(g('gray-300', '#999999'), .45))

plus_color = accent if (not svg and accent) else C['text']
page = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
  html,body{{margin:0;width:100%;height:100%;overflow:hidden;background:{tint}}}
  body{{font:15px/1.55 -apple-system,"SF Pro Text",system-ui,sans-serif;color:{C['text']};-webkit-font-smoothing:antialiased}}
  #backdrop,#glass,#app{{position:fixed;inset:0}}
  #backdrop svg{{width:100%;height:100%;display:block}}
  /* The app frosts the area under the conversation; the edges stay clear. */
  #glass{{backdrop-filter:blur({blur / 4}px);-webkit-backdrop-filter:blur({blur / 4}px);
          background:{tint};opacity:{opacity * 0.55};
          -webkit-mask-image:linear-gradient(90deg,transparent 4%,#000 22%,#000 78%,transparent 96%);
          mask-image:linear-gradient(90deg,transparent 4%,#000 22%,#000 78%,transparent 96%)}}
  #app{{display:flex;flex-direction:column;align-items:center}}
  .col{{width:min(820px,76%);flex:1;display:flex;flex-direction:column;padding-top:28px}}
  .user{{align-self:flex-end;background:{C['bubble']};border:1px solid {C['border']};border-radius:14px;padding:9px 16px;margin:6px 0 34px}}
  .claude p{{margin:0 0 14px}}
  .tool{{color:{C['muted']}}} .tool b{{color:{C['text']};font-weight:500}} .tool i{{color:{C['added']};font-style:normal}}
  .prompt{{width:min(880px,80%);margin:0 0 18px;background:{C['prompt']};border:1px solid {C['border']};border-radius:16px;
           padding:13px 18px;color:{C['muted']};display:flex;gap:14px;align-items:center}}
  .prompt span{{font-size:20px;line-height:1;color:{plus_color}}}
</style></head><body>
<div id="backdrop">{svg}</div>
<div id="glass"></div>
<div id="app">
  <div class="col">
    <div class="user">add a cook time badge to each recipe card</div>
    <div class="claude">
      <p>Nice idea. Let me look at the recipe card.</p>
      <p class="tool">Read and edited <b>app.js</b> <i>+1</i> ›</p>
      <p>Done! Every recipe card now shows a <b>cook time badge</b> under its title.</p>
    </div>
    <div class="user">ship it</div>
    <div class="claude"><p>Checks passed and the pull request is <b>merged</b>. Cook time badges are live!</p></div>
  </div>
  <div class="prompt"><span>+</span>Type / for commands</div>
</div>
<!-- {html.escape(cap.get('scene') or '')} · {scheme} -->
</body></html>"""
open(out, 'w').write(page)
print(f'{out}: scene {cap.get("scene")}, {scheme}, glass blur {blur} tint {tint} opacity {opacity}')
