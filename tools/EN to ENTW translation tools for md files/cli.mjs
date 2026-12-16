import { existsSync, readFileSync } from 'node:fs'
import { relative } from 'node:path'
import { parseArgs } from 'node:util'
import { blocks, documents, hash, key, local, locale, read, root, safe, seed, sourceText, write } from './memory.mjs'
import { ollama, render, termsFor, valid } from './engine.mjs'

const {positionals: args, values: opts} = parseArgs({allowPositionals:true, options:{
  bilingual:{type:'boolean'}, workspace:{type:'string'}, model:{type:'string'}, port:{type:'string'},
  check:{type:'boolean'}, changed:{type:'boolean'}, seed:{type:'boolean'}, reviewed:{type:'string'}
}})
const files = documents()
const selected = args.map(arg => relative(root, safe(arg)))
for (const file of selected) if (!files.includes(file)) throw Error('Unknown project Markdown: ' + file)
const workspace = opts.workspace
const prefix = workspace === 'platform' ? 'platform/'
  : workspace === 'property' ? 'governance/property/' : 'products/' + workspace + '/'
const matches = f => !workspace || f.startsWith(prefix)
if (workspace && !files.some(matches)) throw Error('Unknown workspace: ' + workspace)
if (opts.seed) {
  seed((args.length ? selected : files).filter(matches))
  process.exit(0)
}
const legacy = read(local + '/legacy.json', {})
const memory = read(local + '/drafts.json', {})
const reviewed = read(local + '/reviewed.json', {})
const index = read(local + '/outputs.json', {})
const provider = opts.model && !opts.check ? await ollama(opts.model, Number(opts.port || 11434)) : null
const engine = hash(['memory.mjs','engine.mjs','cli.mjs'].map(x => readFileSync(new URL(x, import.meta.url))).join(''))
const targets = new Map()
function add(file, mode) {
  if (![locale, 'bilingual'].includes(mode) || relative(root, safe(file)) !== file)
    throw Error('Invalid output index')
  targets.set('translations/' + mode + '/' + file, file)
}
const mode = opts.bilingual ? 'bilingual' : locale
if (selected.length || workspace) {
  for (const file of selected.length ? selected : files.filter(f => !f.includes('/output/') && !f.startsWith('CASES_LOCAL_ONLY/'))) {
    if (matches(file)) add(file, mode)
  }
} else if (opts.changed || opts.check) {
  for (const [output, entry] of Object.entries(index)) {
    if (!opts.bilingual || entry.mode === 'bilingual') add(entry.file, entry.mode)
  }
} else throw Error('Supply a project Markdown file or --workspace platform|property')

if (opts.reviewed) {
  if (selected.length !== 1 || opts.check) throw Error('Select one source to import reviewed pairs')
  const file = selected[0]
  const terms = termsFor(file)
  const entries = read(opts.reviewed)
  if (!Array.isArray(entries)) throw Error('Missing or invalid reviewed entries: ' + opts.reviewed)
  const source = sourceText(readFileSync(safe(file), 'utf8'))
  for (const {en, zh} of entries) {
    if (!blocks(source).includes(en) || !valid(en, zh)) throw Error('Review failed for ' + en.slice(0,50))
    reviewed[key(file, en)] = { en, zh, file, revision:hash(JSON.stringify(terms.filter(
      t => en.toLowerCase().includes(t.name.toLowerCase())))) }
  }
  write(local + '/reviewed.json', reviewed)
}
const stats = {generated:0, current:0, stale:0, reused:0, translated:0, pending:0}
for (const [output, file] of targets) {
  const old = index[output]
  if (!files.includes(file)) {
    console.error('Source no longer available:', file)
    process.exitCode = 1
    continue
  }
  const text = readFileSync(safe(file),'utf8')
  const terms = termsFor(file)
  const fingerprint = hash(JSON.stringify([engine, text, terms]))
  const current = old?.fingerprint === fingerprint && existsSync(safe(output))
    && old.hash === hash(readFileSync(safe(output)))
  if (opts.check || opts.changed && current && !old.pending) {
    if (!current) {
      console.error('Missing or stale:', output)
      stats.stale++
      process.exitCode = 1
    } else {
      stats.current++
      stats.pending += old.pending
      if (old.pending) process.exitCode = 1
    }
    continue
  }
  const bilingual = output.startsWith('translations/bilingual/')
  const result = await render({file,text,terms,legacy,memory,reviewed,output,provider,bilingual})
  const content = '<!-- AIYO reference only. Verify against the English source. Unreviewed drafts may be present. -->\n\n' + result.content
  write(output,content)
  write(local + '/queue/' + output.slice('translations/'.length) + '.json', result.pending)
  index[output] = {file,mode:bilingual ? 'bilingual' : locale, fingerprint,hash:hash(content),pending:result.pending.length}
  stats.generated++
  for (const [k,v] of Object.entries(result.counts)) stats[k] += v
  console.log(output, result.counts)
}
if (!opts.check) {
  write(local + '/drafts.json', memory)
  write(local + '/outputs.json', index)
}
console.log(stats)
