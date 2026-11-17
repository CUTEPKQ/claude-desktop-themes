#!/usr/bin/env node
// Builds the gallery from themes/*/entry.json:
//   - checks every entry
//   - writes the generated parts of README.md (between the BEGIN/END markers)
//   - writes .claude-plugin/marketplace.json
// Usage: node scripts/build.mjs          write the files
//        node scripts/build.mjs --check  fail if an entry is invalid or a generated file is out of date
import { readFileSync, writeFileSync, readdirSync, existsSync, statSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const CHECK = process.argv.includes('--check')
const config = JSON.parse(readFileSync(join(ROOT, 'gallery.config.json'), 'utf8'))

const TAGS = ['light', 'dark', 'animated', 'still', 'reactive', 'fan-made']
const WINDOWS = ['light', 'dark', 'both']
const NAME = /^[A-Za-z0-9][A-Za-z0-9._-]*$/
const errors = []
// Preview files live in docs/previews/<slug>/ so GitHub Pages serves them; entries say "previews/<file>".
const media = (e, f) => `docs/previews/${e.slug}/${f.replace(/^previews\//, '')}`
const fail = (where, msg) => errors.push(`${where}: ${msg}`)

// ---------- load and check ----------

const entries = readdirSync(join(ROOT, 'themes'))
  .filter(slug => !slug.startsWith('.') && statSync(join(ROOT, 'themes', slug)).isDirectory())
  .map(slug => {
    const file = join(ROOT, 'themes', slug, 'entry.json')
    if (!existsSync(file)) return fail(`themes/${slug}`, 'no entry.json'), null
    try {
      return { slug, ...JSON.parse(readFileSync(file, 'utf8')) }
    } catch (e) {
      return fail(`themes/${slug}/entry.json`, `invalid JSON: ${e.message}`), null
    }
  })
  .filter(Boolean)

for (const e of entries) {
  const at = `themes/${e.slug}`
  if (!/^[a-z0-9][a-z0-9-]*$/.test(e.slug)) fail(at, 'folder name must be lowercase kebab-case')
  for (const k of ['title', 'repo', 'commit', 'author', 'license', 'status', 'reviewed', 'summary', 'tags', 'plugins']) {
    if (e[k] === undefined || e[k] === '') fail(at, `missing "${k}"`)
  }
  if (e.repo && !/^[A-Za-z0-9-]+\/[A-Za-z0-9._-]+$/.test(e.repo)) fail(at, `repo "${e.repo}" is not owner/name`)
  if (e.commit && !/^[0-9a-f]{40}$/.test(e.commit)) fail(at, 'commit must be a full 40-character lowercase SHA')
  if (e.status && !['pending', 'listed', 'broken'].includes(e.status)) fail(at, `status "${e.status}" is not pending, listed or broken`)
  if (e.reviewed && !/^\d{4}-\d{2}-\d{2}$/.test(e.reviewed)) fail(at, 'reviewed must be YYYY-MM-DD')
  if (e.summary && e.summary.length > 200) fail(at, 'summary is longer than 200 characters')
  if (e.official && !e.install) fail(at, 'an official entry needs "install"')
  for (const t of e.tags ?? []) if (!TAGS.includes(t)) fail(at, `unknown tag "${t}"`)
  if ((e.tags ?? []).includes('fan-made') !== Boolean(e.fanMadeOf)) fail(at, 'tag "fan-made" and "fanMadeOf" go together')
  for (const [i, p] of (e.plugins ?? []).entries()) {
    const pat = `${at} plugins[${i}]`
    if (!NAME.test(p.name ?? '')) fail(pat, `plugin name "${p.name}" is not valid`)
    if (!p.themes?.length) fail(pat, 'no themes')
    for (const t of p.themes ?? []) {
      if (!t.id || !t.title) fail(pat, 'each theme needs id and title')
      if (!WINDOWS.includes(t.window)) fail(pat, `theme "${t.id}": window must be light, dark or both`)
      for (const k of ['preview', 'video']) {
        if (t[k] && !existsSync(join(ROOT, media(e, t[k])))) fail(pat, `theme "${t.id}": ${k} ${t[k]} not found`)
      }
    }
  }
}

// A plugin name is its install id in this marketplace, so it must be unique.
const seen = new Map()
for (const e of entries.filter(e => !e.official)) {
  for (const p of e.plugins ?? []) {
    if (seen.has(p.name)) fail(`themes/${e.slug}`, `plugin name "${p.name}" is also used by themes/${seen.get(p.name)}`)
    seen.set(p.name, e.slug)
  }
}

if (errors.length) {
  console.error(`✘ ${errors.length} problem(s):\n  ` + errors.join('\n  '))
  process.exit(1)
}

// ---------- marketplace.json ----------

const marketplace = {
  name: config.marketplace,
  description: 'Reviewed theme mods for the Code tab of the Claude desktop app, each pinned to the commit that was reviewed.',
  owner: config.owner,
  plugins: entries
    .filter(e => !e.official && e.status === 'listed')
    .flatMap(e =>
      e.plugins.map(p => ({
        name: p.name,
        description: e.summary,
        source: p.path
          ? { source: 'git-subdir', url: e.repo, path: p.path, sha: e.commit }
          : { source: 'github', repo: e.repo, sha: e.commit },
        homepage: `https://github.com/${e.repo}`,
      })),
    )
    .sort((a, b) => a.name.localeCompare(b.name)),
}

// ---------- README ----------

const windowsOf = e => new Set(e.plugins.flatMap(p => p.themes.flatMap(t => (t.window === 'both' ? ['light', 'dark'] : [t.window]))))
const groupOf = e => {
  const w = windowsOf(e)
  return w.has('light') && w.has('dark') ? 'both' : w.has('light') ? 'light' : 'dark'
}
const GROUPS = [
  ['dark', 'Dark windows'],
  ['light', 'Light windows'],
  ['both', 'Light and dark'],
]
const anchor = s => s.toLowerCase().replace(/[^a-z0-9 -]/g, '').trim().replace(/ +/g, '-')
// Fewer themes in an entry → bigger previews, so the motion reads.
const WIDTH = { 1: 800, 2: 420, 3: 280, 4: 210 }
const imgCell = (e, t, perRow) => {
  if (!t.preview) return `<sub>preview coming</sub>`
  const img = `<img src="${media(e, t.preview)}" width="${WIDTH[perRow]}" alt="${t.title}">`
  return t.video ? `<a href="${media(e, t.video)}">${img}</a>` : img
}

// Big packs show their first few previews in the README; the website has all of them.
const README_MAX = 6
function previewGrid(e, perRow) {
  const all = e.plugins.flatMap(p => p.themes)
  const themes = all.length > 9 ? all.slice(0, README_MAX) : all
  const rows = []
  for (let i = 0; i < themes.length; i += perRow) {
    const row = themes.slice(i, i + perRow)
    rows.push(
      '<tr>' +
        row.map(t => `<td align="center" valign="top">${imgCell(e, t, perRow)}<br><b>${t.title}</b><br><sub><code>${t.id}</code> · ${t.window}</sub></td>`).join('') +
        '</tr>',
    )
  }
  const more = all.length - themes.length
  const tail = more ? `\n\n<sub><a href="${config.site}#${e.slug}">+${more} more themes on the website →</a></sub>` : ''
  return `<table>\n${rows.join('\n')}\n</table>${tail}`
}

function renderEntry(e) {
  const out = []
  const broken = e.status === 'broken' ? ' ⚠️ **broken on the current app version**' : ''
  out.push(`### [${e.title}](https://github.com/${e.repo}/tree/${e.commit}${e.path ? '/' + e.path : ''})${broken}`, '')
  out.push(e.summary + (e.fanMadeOf ? ` Fan-made, after ${e.fanMadeOf}.` : ''), '')
  const count = e.plugins.reduce((n, p) => n + p.themes.length, 0)
  out.push(previewGrid(e, e.official ? 4 : Math.min(count, 3)), '')
  const installs = e.official ? [e.install] : e.plugins.map(p => `/plugin install ${p.name}@${config.marketplace}`)
  const pick = [...new Set(e.plugins.map(p => p.command).filter(Boolean))]
  out.push('```', ...installs, ...pick.map(c => `${c} <id>`), '```', '')
  const tags = e.tags.map(t => `\`${t}\``).join(' ')
  out.push(`<sub>By ${e.author} · ${e.license} · ${tags} · reviewed ${e.reviewed} at <a href="https://github.com/${e.repo}/commit/${e.commit}"><code>${e.commit.slice(0, 7)}</code></a></sub>`, '')
  return out.join('\n')
}

const official = entries.filter(e => e.official)
const community = entries.filter(e => !e.official && e.status !== 'pending').sort((a, b) => a.title.localeCompare(b.title))
const pending = entries.filter(e => !e.official && e.status === 'pending').sort((a, b) => a.title.localeCompare(b.title))

const toc = ['- [Official](#official)']
const gallery = ['## Official', '', ...official.map(renderEntry)]
for (const [key, title] of GROUPS) {
  const g = community.filter(e => groupOf(e) === key)
  if (!g.length) continue
  toc.push(`- [${title}](#${anchor(title)})`)
  gallery.push(`## ${title}`, '', ...g.map(renderEntry))
}
if (!community.length) gallery.push('## Community themes', '', '_None listed yet. See [Contributing](CONTRIBUTING.md) to suggest one._', '')

const themeCount = community.reduce((n, e) => n + e.plugins.reduce((m, p) => m + p.themes.length, 0), 0)
const stats = `${community.length} repositories · ${themeCount} themes · plus the ${official.reduce((n, e) => n + e.plugins.reduce((m, p) => m + p.themes.length, 0), 0)} official ones`

function replaceBlock(text, name, body) {
  const re = new RegExp(`(<!-- BEGIN ${name} -->)[\\s\\S]*?(<!-- END ${name} -->)`)
  if (!re.test(text)) throw new Error(`README.md has no ${name} markers`)
  return text.replace(re, `$1\n${body}\n$2`)
}

const readmePath = join(ROOT, 'README.md')
let readme = readFileSync(readmePath, 'utf8')
readme = replaceBlock(readme, 'STATS', `**[Browse the gallery with moving previews →](${config.site})**\n\n${stats}`)
readme = replaceBlock(readme, 'INSTALL', ['```', `/plugin marketplace add ${config.repo}`, '```'].join('\n'))
readme = replaceBlock(readme, 'TOC', toc.join('\n'))
readme = replaceBlock(readme, 'GALLERY', gallery.join('\n').trimEnd())

// ---------- write or check ----------

// Review gallery for entries still being reviewed; image paths are relative to research/.
const review = [
  '# Review gallery',
  '',
  `Entries with status \`pending\`: previews generated, review not finished. Not in the README or the marketplace. ${pending.length} entries.`,
  '',
  ...pending.map(e => renderEntry(e).replaceAll('src="docs/', 'src="../docs/').replaceAll('href="docs/', 'href="../docs/')),
].join('\n')

// ---------- docs/data.json (the website) ----------
// Only official and listed entries go public. --include-pending adds the rest, for a local look only.
const INCLUDE_PENDING = process.argv.includes('--include-pending')
const site = {
  title: config.title,
  repo: config.repo,
  marketplace: config.marketplace,
  install: `/plugin marketplace add ${config.repo}`,
  entries: entries
    .filter(e => e.official || e.status !== 'pending' || INCLUDE_PENDING)
    .sort((a, b) => (b.official ? 1 : 0) - (a.official ? 1 : 0) || a.title.localeCompare(b.title))
    .map(e => ({
      slug: e.slug,
      title: e.title,
      official: Boolean(e.official),
      status: e.status,
      repo: e.repo,
      url: `https://github.com/${e.repo}/tree/${e.commit}${e.path ? '/' + e.path : ''}`,
      commit: e.commit,
      author: e.author,
      license: e.license,
      summary: e.summary,
      fanMadeOf: e.fanMadeOf ?? null,
      tags: e.tags,
      reviewed: e.reviewed,
      themes: e.plugins.flatMap(p =>
        p.themes.map(t => ({
          id: t.id,
          title: t.title,
          window: t.window,
          preview: t.preview ? media(e, t.preview).replace(/^docs\//, '') : null,
          video: t.video ? media(e, t.video).replace(/^docs\//, '') : null,
          install: e.official ? e.install : `/plugin install ${p.name}@${config.marketplace}`,
          apply: p.command ? `${p.command} ${t.id}` : null,
        })),
      ),
    })),
}

const outputs = [
  [join(ROOT, 'docs', 'data.json'), JSON.stringify(site, null, 1) + '\n'],
  [readmePath, readme],
  [join(ROOT, 'research', 'review-gallery.md'), review + '\n'],
  [join(ROOT, '.claude-plugin', 'marketplace.json'), JSON.stringify(marketplace, null, 2) + '\n'],
]
let stale = 0
for (const [file, content] of outputs) {
  const current = existsSync(file) ? readFileSync(file, 'utf8') : ''
  if (current === content) continue
  if (CHECK) {
    console.error(`✘ ${file.slice(ROOT.length + 1)} is out of date. Run: node scripts/build.mjs`)
    stale++
  } else {
    writeFileSync(file, content)
    console.log(`wrote ${file.slice(ROOT.length + 1)}`)
  }
}
if (stale) process.exit(1)
console.log(`✔ ${entries.length} entries, ${marketplace.plugins.length} marketplace plugins`)
