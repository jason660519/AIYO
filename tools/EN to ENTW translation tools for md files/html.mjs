import { readFileSync } from 'node:fs'
import { relative } from 'node:path'
import { fileURLToPath } from 'node:url'
import { blocks, documents, hash, key, literal, local, read, root, safe, sourceText, write } from './memory.mjs'
import { lookup, relocate, termsFor, valid } from './engine.mjs'

const verbatim = /^(?:AIYO(?: Property| Platform)?|[A-Z_0-9./-]+|[^a-zA-Z]+)$/
const syntax = /^(?:#{1,6}\s+|\s*(?:[-+*]|\d+[.)]|>)\s+)/

export function escapeHtml(text) {
  return String(text)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;')
}

function safeHref(url) {
  const cleaned = url.trim().replace(/^<|>$/g, '')
  if (/^(?:javascript|vbscript|data):/i.test(cleaned)) return '#'
  return escapeHtml(cleaned)
}

function collectRefLinks(allBlocks, file, output) {
  const refs = new Map()
  for (const block of allBlocks) {
    if (!/^\[[^\]]+\]:\s/.test(block)) continue
    for (const line of relocate(block, file, output).split('\n')) {
      const m = line.match(/^\[([^\]]+)\]:\s*(?:<([^>]+)>|(\S+))/)
      if (m) refs.set(m[1].toLowerCase(), m[2] || m[3])
    }
  }
  return refs
}

function annotateTerms(escapedHtml, terms, lang) {
  if (!terms.length) return escapedHtml
  const entries = []
  for (const term of terms) {
    const label = lang === 'zh' ? term.zh.name : term.name
    if (label && label.length >= 2) entries.push([label, term])
    if (lang === 'en' && term.abbr && term.abbr.length >= 2) entries.push([term.abbr, term])
  }
  entries.sort((a, b) => b[0].length - a[0].length)
  const map = new Map()
  for (const [label, term] of entries) {
    const k = label.toLowerCase()
    if (!map.has(k)) map.set(k, term)
  }
  if (!map.size) return escapedHtml
  const escaped = [...map.keys()].map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  const pattern = lang === 'en'
    ? new RegExp('(?<![a-zA-Z0-9_-])(?:' + escaped.join('|') + ')(?![a-zA-Z0-9_-])', 'gi')
    : new RegExp('(?:' + escaped.join('|') + ')', 'g')
  // Split around HTML tags so attributes/links are never mutated.
  return escapedHtml.split(/(<[^>]+>)/g).map((part, idx) => {
    if (idx % 2 === 1) return part
    return part.replace(pattern, match => {
      const term = map.get(match.toLowerCase())
      if (!term) return match
      const tip = escapeHtml(`${term.name} (${term.zh.name}) — ${term.meaning} / ${term.zh.meaning}`)
      return `<span class="term" tabindex="0" data-tip="${tip}">${match}</span>`
    })
  }).join('')
}

function renderInline(text, refs, terms, lang) {
  const tokens = []
  const hold = html => {
    const id = '\uE000' + tokens.length + '\uE001'
    tokens.push(html)
    return id
  }
  let out = text
  out = out.replace(/`([^`\n]+)`/g, (_, code) => hold(`<code>${escapeHtml(code)}</code>`))
  out = out.replace(/\[([^\]\n]+)\]\((?:<([^>\n]+)>|([^)\n]+))\)/g, (_, label, a, b) =>
    hold(`<a href="${safeHref(a || b)}">${escapeHtml(label)}</a>`))
  out = out.replace(/\[([^\]\n]+)\]\[([^\]\n]+)\]/g, (full, label, id) => {
    const dest = refs.get(id.toLowerCase())
    return dest ? hold(`<a href="${safeHref(dest)}">${escapeHtml(label)}</a>`) : full
  })
  out = escapeHtml(out)
  out = out.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  out = out.replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, '<em>$1</em>')
  out = annotateTerms(out, terms, lang)
  return out.replace(/\uE000(\d+)\uE001/g, (_, i) => tokens[Number(i)])
}

function renderBlockHtml(block, refs, terms, lang) {
  const fence = block.match(/^ {0,3}(`{3,}|~{3,})([^\n]*)\n([\s\S]*?)\n {0,3}\1\s*$/)
  if (fence) {
    return `<pre><code>${escapeHtml(fence[3])}</code></pre>`
  }
  const heading = block.match(/^(#{1,6})\s+(.+)$/)
  if (heading) {
    const level = heading[1].length
    return `<h${level}>${renderInline(heading[2], refs, terms, lang)}</h${level}>`
  }
  const lines = block.split('\n')
  if (lines.length >= 2 && lines[0].includes('|') && /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(lines[1])) {
    const parseRow = line => line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim())
    const headers = parseRow(lines[0]).map(c => `<th>${renderInline(c, refs, terms, lang)}</th>`).join('')
    const body = lines.slice(2).map(l =>
      '<tr>' + parseRow(l).map(c => `<td>${renderInline(c, refs, terms, lang)}</td>`).join('') + '</tr>'
    ).join('')
    return `<table><thead><tr>${headers}</tr></thead><tbody>${body}</tbody></table>`
  }
  if (lines.every(l => /^\s*[-+*]\s+/.test(l))) {
    const items = lines.map(l => `<li>${renderInline(l.replace(/^\s*[-+*]\s+/, ''), refs, terms, lang)}</li>`).join('')
    return `<ul>${items}</ul>`
  }
  if (lines.every(l => /^\s*\d+[.)]\s+/.test(l))) {
    const items = lines.map(l => `<li>${renderInline(l.replace(/^\s*\d+[.)]\s+/, ''), refs, terms, lang)}</li>`).join('')
    return `<ol>${items}</ol>`
  }
  if (lines.every(l => /^\s*>\s?/.test(l))) {
    const inner = lines.map(l => l.replace(/^\s*>\s?/, '')).join('\n')
    return `<blockquote>${renderInline(inner, refs, terms, lang).replaceAll('\n', '<br>')}</blockquote>`
  }
  return `<p>${renderInline(block, refs, terms, lang).replaceAll('\n', '<br>')}</p>`
}

export function buildHtmlDocument({ file, text, terms, legacy = {}, memory = {}, reviewed = {}, output }) {
  const allBlocks = blocks(sourceText(text))
  const refs = collectRefLinks(allBlocks, file, output)
  const rows = []
  const counts = { reused: 0, pending: 0, literal: 0 }

  for (const en of allBlocks) {
    if (/^\[[^\]]+\]:\s/.test(en)) continue
    if (/^<a id="([^"]+)"><\/a>$/.test(en.trim())) {
      const id = escapeHtml(en.trim().match(/^<a id="([^"]+)"><\/a>$/)[1])
      rows.push(`<div class="anchor-row" id="${id}"></div>`)
      continue
    }
    if (literal.test(en)) {
      counts.literal++
      const codeHtml = renderBlockHtml(en, refs, [], 'en')
      rows.push(`<section class="row row-shared"><div class="cell cell-shared">${codeHtml}</div></section>`)
      continue
    }
    const enRelocated = relocate(en, file, output)
    const plain = en.replace(syntax, '')
    if (verbatim.test(plain) || !/[a-zA-Z]/.test(plain)) {
      counts.literal++
      const html = renderBlockHtml(enRelocated, refs, terms, 'en')
      rows.push(`<section class="row row-shared"><div class="cell cell-shared">${html}</div></section>`)
      continue
    }
    const id = key(file, en)
    const relevant = terms.filter(t => en.toLowerCase().includes(t.name.toLowerCase()))
    const revision = hash(JSON.stringify(relevant))
    const cached = reviewed[id] ?? memory[id]
    const zh = cached?.revision === revision && valid(en, cached.zh) ? cached.zh : lookup(legacy, file, en)
    const enHtml = renderBlockHtml(enRelocated, refs, terms, 'en')
    let zhHtml
    if (zh) {
      counts.reused++
      zhHtml = renderBlockHtml(relocate(zh, file, output), refs, terms, 'zh')
    } else {
      counts.pending++
      zhHtml = `<div class="pending-badge">Translation pending · 待審閱翻譯</div>${enHtml}`
    }
    rows.push(
      `<section class="row">` +
      `<div class="cell cell-en" lang="en">${enHtml}</div>` +
      `<div class="cell cell-zh" lang="zh-Hant">${zhHtml}</div>` +
      `</section>`
    )
  }

  const glossaryRows = terms.map(t =>
    `<tr><td><strong>${escapeHtml(t.abbr || t.name)}</strong></td>` +
    `<td>${escapeHtml(t.name)} — ${escapeHtml(t.meaning)}</td>` +
    `<td>${escapeHtml(t.zh.name)} — ${escapeHtml(t.zh.meaning)}</td></tr>`
  ).join('')

  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escapeHtml(file)} · AIYO Reader</title>
<style>
:root{--bg:#f8fafc;--card:#ffffff;--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--accent:#0f4c81;--warn:#b45309;--warn-bg:#fef3c7;--tip-bg:#0f172a;--tip-ink:#f8fafc}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:12px 24px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}
.brand{display:flex;flex-direction:column;gap:2px}
.brand strong{font-size:15px;color:var(--accent)}
.brand span{font-size:12px;color:var(--muted)}
.controls{display:flex;gap:8px;align-items:center}
.controls button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:6px 14px;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600;transition:all .15s}
.controls button[aria-pressed="true"]{background:var(--accent);color:#fff;border-color:var(--accent)}
.banner{background:#eff6ff;border-bottom:1px solid #bfdbfe;color:#1e3a8a;padding:8px 24px;font-size:12px}
main{max-width:1320px;margin:20px auto;padding:0 20px 60px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:20px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px 22px;margin-bottom:12px}
.row-shared{grid-template-columns:1fr}
body[data-mode="en"] .row{grid-template-columns:1fr}
body[data-mode="en"] .cell-zh{display:none}
body[data-mode="zh"] .row{grid-template-columns:1fr}
body[data-mode="zh"] .cell-en{display:none}
.cell h1,.cell h2,.cell h3,.cell h4{margin:0 0 8px;line-height:1.3;color:var(--accent)}
.cell p{margin:0 0 8px}.cell p:last-child{margin-bottom:0}
pre{margin:0;padding:12px 14px;background:#0f172a;color:#e2e8f0;border-radius:8px;overflow:auto;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace}
code{background:#f1f5f9;padding:1px 5px;border-radius:4px;font:13px ui-monospace,SFMono-Regular,Menlo,monospace}
pre code{background:none;padding:0}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f1f5f9;font-weight:600}
blockquote{margin:0;padding:8px 14px;border-left:3px solid var(--accent);background:#f8fafc;color:var(--muted)}
.pending-badge{display:inline-block;margin-bottom:8px;padding:2px 8px;border-radius:999px;background:var(--warn-bg);color:var(--warn);font-size:11.5px;font-weight:600}
.term{border-bottom:1.5px dotted var(--accent);cursor:help;position:relative}
.term:hover::after,.term:focus::after{content:attr(data-tip);position:absolute;left:0;bottom:calc(100% + 8px);z-index:20;width:min(360px,80vw);padding:10px 12px;border-radius:8px;background:var(--tip-bg);color:var(--tip-ink);font-size:12.5px;line-height:1.45;font-weight:400;box-shadow:0 8px 24px rgba(15,23,42,.25);pointer-events:none}
details.glossary{margin-top:28px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 20px}
details.glossary summary{cursor:pointer;font-weight:600;color:var(--accent)}
@media(max-width:860px){.row{grid-template-columns:1fr}}
</style>
</head>
<body data-mode="bilingual">
<header>
  <div class="brand">
    <strong>AIYO Documentation Reader · ${escapeHtml(file)}</strong>
    <span>English authoritative original · Reused: ${counts.reused} · Pending: ${counts.pending} · Terms: ${terms.length}</span>
  </div>
  <div class="controls" role="group" aria-label="Language view">
    <button type="button" data-view="en" aria-pressed="false">English</button>
    <button type="button" data-view="zh" aria-pressed="false">繁體中文</button>
    <button type="button" data-view="bilingual" aria-pressed="true">雙語對照</button>
  </div>
</header>
<div class="banner">AIYO reference only. Verify against the English source. Hover or focus underlined terms for glossary definitions.</div>
<main>
${rows.join('\n')}
<details class="glossary">
  <summary>Glossary reference (${terms.length} terms)</summary>
  <table><thead><tr><th>Term</th><th>English</th><th>繁體中文</th></tr></thead><tbody>${glossaryRows}</tbody></table>
</details>
</main>
<script>
const buttons = [...document.querySelectorAll('[data-view]')];
function setMode(mode) {
  if (!['en', 'zh', 'bilingual'].includes(mode)) return;
  document.body.dataset.mode = mode;
  for (const btn of buttons) btn.setAttribute('aria-pressed', String(btn.dataset.view === mode));
}
for (const btn of buttons) btn.addEventListener('click', () => setMode(btn.dataset.view));
</script>
</body>
</html>
`
  return { html, counts }
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const args = process.argv.slice(2)
  if (!args.length) throw Error('Supply one or more project Markdown files')
  const files = documents()
  const legacy = read(local + '/legacy.json', {})
  const memory = read(local + '/drafts.json', {})
  const reviewed = read(local + '/reviewed.json', {})
  for (const arg of args) {
    const file = relative(root, safe(arg))
    if (!files.includes(file)) throw Error('Unknown project Markdown: ' + file)
    const output = 'translations/html/' + file + '.html'
    const text = readFileSync(safe(file), 'utf8')
    const terms = termsFor(file)
    const { html, counts } = buildHtmlDocument({ file, text, terms, legacy, memory, reviewed, output })
    write(output, html)
    console.log(output, counts)
  }
}
