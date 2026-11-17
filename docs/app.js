// Gallery for docs/data.json, built by scripts/build.mjs. No dependencies.
const $ = (s, el = document) => el.querySelector(s)
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag)
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue
    if (k === 'class') n.className = v
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v)
    else n.setAttribute(k, v === true ? '' : v)
  }
  n.append(...kids.flat().filter(k => k != null))
  return n
}
const still = matchMedia('(prefers-reduced-motion: reduce)').matches

const data = await (await fetch('data.json')).json()
const state = { window: 'all', tags: new Set(), q: '' }

// One card per theme. A theme made for both kinds has a -light and a -dark file.
const variant = (path, kind) => path && path.replace(/-(light|dark)(\.\w+)$/, `-${kind}$2`)
const cards = data.entries.flatMap(e =>
  e.themes.map(t => ({ e, t, text: `${t.title} ${t.id} ${e.title} ${e.author} ${e.summary} ${e.fanMadeOf ?? ''}`.toLowerCase() })),
)

// ---------- header ----------
$('#install-cmd').textContent = data.install
const gh = `https://github.com/${data.repo}`
$('#repo-link').href = gh
$('#criteria-link').href = `${gh}/blob/main/CRITERIA.md`
$('#suggest-link').href = `${gh}/issues/new/choose`

document.addEventListener('click', async ev => {
  const b = ev.target.closest('[data-copy-from], [data-copy]')
  if (!b) return
  const text = b.dataset.copy ?? document.getElementById(b.dataset.copyFrom).textContent
  try { await navigator.clipboard.writeText(text) } catch { return }
  const was = b.textContent
  b.textContent = 'Copied'
  b.classList.add('done')
  setTimeout(() => { b.textContent = was; b.classList.remove('done') }, 1400)
})

// ---------- playback: play only what is on screen ----------
const io = new IntersectionObserver(items => {
  for (const it of items) {
    const v = it.target
    if (it.isIntersecting) {
      if (!v.src) v.src = v.dataset.src
      if (!still) v.play().catch(() => {})
    } else v.pause()
  }
}, { rootMargin: '200px 0px' })

function media(t, kind) {
  const video = kind && t.window === 'both' ? variant(t.video, kind) : t.video
  const preview = kind && t.window === 'both' ? variant(t.preview, kind) : t.preview
  if (video) {
    const v = el('video', { muted: true, loop: true, playsinline: true, preload: 'none', 'data-src': video, 'aria-label': t.title })
    v.muted = true
    io.observe(v)
    return v
  }
  if (preview) return el('img', { src: preview, loading: 'lazy', alt: t.title })
  return el('div', { class: 'muted', style: 'display:grid;place-items:center;height:100%' }, 'Preview coming')
}

// ---------- grid ----------
function matches({ e, t, text }) {
  if (state.window !== 'all' && t.window !== state.window && t.window !== 'both') return false
  for (const tag of state.tags) if (!e.tags.includes(tag)) return false
  return !state.q || text.includes(state.q)
}

function render() {
  const grid = $('#grid')
  for (const v of grid.querySelectorAll('video')) io.unobserve(v)
  grid.replaceChildren()
  const shown = cards.filter(matches)
  const kind = state.window === 'all' ? null : state.window
  for (const c of shown) {
    const sub = c.e.official ? 'Anthropic' : c.e.title === c.t.title ? c.e.author : `${c.e.title} · ${c.e.author}`
    grid.append(
      el('button', { class: 'card', onclick: () => open(c.e, c.t, kind) },
        el('div', { class: 'thumb' }, media(c.t, kind), c.e.official ? el('span', { class: 'badge' }, 'Official') : null),
        el('div', { class: 'cap' }, el('b', {}, c.t.title), el('span', {}, sub)),
      ),
    )
  }
  $('#empty').hidden = shown.length > 0
  $('#count').textContent = `${shown.length} theme${shown.length === 1 ? '' : 's'}`
}

for (const b of document.querySelectorAll('[data-window]')) {
  b.addEventListener('click', () => {
    state.window = b.dataset.window
    for (const x of document.querySelectorAll('[data-window]')) x.setAttribute('aria-checked', String(x === b))
    render()
  })
}
for (const b of document.querySelectorAll('[data-tag]')) {
  b.addEventListener('click', () => {
    const on = !state.tags.has(b.dataset.tag)
    on ? state.tags.add(b.dataset.tag) : state.tags.delete(b.dataset.tag)
    b.setAttribute('aria-pressed', String(on))
    render()
  })
}
let typing
$('#q').addEventListener('input', ev => {
  clearTimeout(typing)
  typing = setTimeout(() => { state.q = ev.target.value.trim().toLowerCase(); render() }, 120)
})

// ---------- detail ----------
const dlg = $('#detail')
const dv = $('#d-video')

function show(e, t, kind) {
  const k = t.window === 'both' ? kind || 'light' : t.window
  const src = t.window === 'both' ? variant(t.video, k) : t.video
  if (src) { dv.src = src; dv.hidden = false; if (!still) dv.play().catch(() => {}) } else dv.hidden = true
  const seg = $('#d-kind')
  seg.hidden = t.window !== 'both'
  for (const b of seg.querySelectorAll('button')) {
    b.setAttribute('aria-checked', String(b.dataset.kind === k))
    b.onclick = () => show(e, t, b.dataset.kind)
  }

  $('#d-title').textContent = t.title
  $('#d-by').textContent = e.official ? 'Anthropic · official example' : e.title === t.title ? `by ${e.author}` : `${e.title} · by ${e.author}`
  $('#d-summary').textContent = e.summary + (e.fanMadeOf ? ` Fan-made, after ${e.fanMadeOf}.` : '')
  $('#d-tags').replaceChildren(...[t.window === 'both' ? 'light + dark' : t.window, ...e.tags.filter(x => !['light', 'dark'].includes(x))].map(x => el('span', {}, x)))

  const cmds = [...(e.official ? [] : [data.install]), t.install, t.apply].filter(Boolean)
  $('#d-cmds').replaceChildren(...cmds.map(c => el('div', { class: 'cmd' }, el('code', {}, c), el('button', { class: 'copy', 'data-copy': c }, 'Copy'))))

  const sibs = e.themes.length > 1 ? e.themes : []
  $('#d-siblings').replaceChildren(...sibs.map(s =>
    el('button', { class: 'sib', 'aria-current': String(s === t), onclick: () => show(e, s, kind) },
      el('img', { src: s.preview ? (s.window === 'both' ? variant(s.preview, k) : s.preview) : '', loading: 'lazy', alt: '' }), s.title),
  ))

  $('#d-meta').replaceChildren(
    el('a', { href: e.url, target: '_blank', rel: 'noopener' }, e.repo), ` · ${e.license} · reviewed ${e.reviewed} at `,
    el('a', { href: `https://github.com/${e.repo}/commit/${e.commit}`, target: '_blank', rel: 'noopener' }, e.commit.slice(0, 7)),
  )
  history.replaceState(null, '', `#${e.slug}/${t.id}`)
}

function open(e, t, kind) {
  show(e, t, kind)
  if (!dlg.open) dlg.showModal()
}
function closeDetail() { dlg.close() }
$('#d-close').addEventListener('click', closeDetail)
dlg.addEventListener('click', ev => { if (ev.target === dlg) closeDetail() })
dlg.addEventListener('close', () => { dv.pause(); dv.removeAttribute('src'); history.replaceState(null, '', location.pathname) })

// Hide filters that would show nothing.
for (const b of document.querySelectorAll('[data-tag]')) b.hidden = !cards.some(c => c.e.tags.includes(b.dataset.tag))
for (const b of document.querySelectorAll('[data-window]')) {
  const w = b.dataset.window
  if (w !== 'all') b.hidden = !cards.some(c => c.t.window === w || c.t.window === 'both')
}

render()

// Deep link: #<slug>/<theme-id>, on load and when the hash changes
function fromHash() {
  const [slug, id] = decodeURIComponent(location.hash.slice(1)).split('/')
  const hit = slug && cards.find(c => c.e.slug === slug && (!id || c.t.id === id))
  if (hit) open(hit.e, hit.t, null)
}
addEventListener('hashchange', fromHash)
fromHash()
