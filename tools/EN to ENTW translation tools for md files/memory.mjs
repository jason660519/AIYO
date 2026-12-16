import { createHash } from 'node:crypto'
import { existsSync, lstatSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { dirname, relative, resolve, sep } from 'node:path'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

export const root = fileURLToPath(new URL('../../../', import.meta.url))
export const hash = text => createHash('sha256').update(text).digest('hex')
export const han = /\p{Script=Han}/u
export const local = 'translations/.memory'
export const locale = 'zh-TW'
export const part2 = /^## Part 2\b.*$/m

export function safe(path, base = root) {
  const full = resolve(base, path)
  const rel = relative(base, full)
  if (!rel || rel === '..' || rel.startsWith('..' + sep)) throw Error('Outside workspace')
  let entry = base
  for (const part of rel.split(sep)) {
    entry = resolve(entry, part)
    if (lstatSync(entry, { throwIfNoEntry: false })?.isSymbolicLink()) throw Error('Linked path: ' + rel)
  }
  return full
}

export function write(file, value) {
  const dest = safe(file)
  const data = typeof value === 'string' ? value : JSON.stringify(value, null, 2) + '\n'
  if (existsSync(dest) && readFileSync(dest, 'utf8') === data) return
  mkdirSync(dirname(dest), { recursive: true })
  const tmp = safe(dest + '.' + process.pid + '.tmp')
  writeFileSync(tmp, data, { flag: 'wx', mode: 0o600 })
  renameSync(tmp, dest)
}

export function read(file, fallback) {
  const path = safe(file)
  return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : fallback
}

export function documents() {
  const files = execFileSync('git', ['ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', '*.md'],
    { cwd: root, encoding: 'utf8' })
  return files.split('\0').filter(f => f && !f.startsWith('translations/') && existsSync(safe(f)))
}

export function scope(file) {
  if (file.includes('/output/') || file.startsWith('CASES_LOCAL_ONLY/')) return file
  return file.match(/^(?:products\/[^/]+|governance\/property(?=\/))/)?.[0] || 'platform'
}

export function blocks(text) {
  const result = []
  let lines = [], fence = ''
  function flush() {
    if (lines.length) result.push(lines.join('\n'))
    lines = []
  }
  for (const line of text.replaceAll('\r\n', '\n').split('\n')) {
    if (fence) {
      lines.push(line)
      if (line.trim().startsWith(fence) && !line.trim().slice(fence.length).replaceAll(fence[0], '')) {
        flush()
        fence = ''
      }
      continue
    }
    const open = line.match(/^ {0,3}(`{3,}|~{3,})/)
    if (open) { flush(); fence = open[1] }
    else if (!line.trim()) { flush(); continue }
    else if (/^#{1,6} /.test(line)) { flush(); result.push(line); continue }
    lines.push(line)
  }
  flush()
  return result
}

export const literal = /^(?: {0,3}(?:`{3,}|~{3,})| {4}|\t|\[[^\]]+\]:\s|<!--|---$|<pre\b)/i
export const protectedText = /`+[^`\n]*`+|\]\((?:<[^>]*>|(?:[^()\n]|\([^()\n]*\))*)\)|\]\[[^\]\n]*\]|<[^>\n]+>|https?:\/\/[^\s<>]+|\b(?:Lot\s+\w+\s+DP\d+|(?:Clause|Schedule|Section)\s+[\w.]+|[A-Z]{2,}\d+)\b|\b(?:[A-Z]+[-_/])[A-Z0-9_./-]*\d[A-Z0-9_./-]*|\b\d+(?:[.,:/-]\d+)*(?:%|\s?(?:m²|m³|km|kg|mm|ha|AUD|m)\b)?/gu
export const tokens = text => text.match(protectedText) || []
export const signature = text => JSON.stringify(tokens(text))
export const key = (file, source) => hash(JSON.stringify([locale, scope(file), source]))
function sections(text) {
  const all = blocks(text)
  const start = all.findIndex(b => /^## Part 1\b.*English/i.test(b))
  const end = all.findIndex(b => /^## Part 2\b/.test(b))
  if (start < 0 || end <= start) return { source:text, translation:[] }
  return {source:all.slice(0,end).filter((_,i) => i !== start).join('\n\n'), translation:all.slice(end+1)}
}

export const sourceText = text => sections(text).source

export function pairs(text) {
  const {source, translation:translated} = sections(text)
  const originals = new Set(blocks(source))
  const matches = []
  for (let i = 1; i < translated.length; i++) {
    const en = translated[i], zh = translated[i-1]
    if (originals.has(en) && !han.test(en) && han.test(zh) && !literal.test(en) &&
        !literal.test(zh) && !/^#/.test(zh) && !originals.has(zh) &&
        signature(en) === signature(zh) && en.startsWith('|') === zh.startsWith('|')) {
      matches.push({ en, zh })
    }
  }
  return matches
}

export function seed(files) {
  const memory = read(local + '/legacy.json', {})
  const archive = read(local + '/sources.json', {})
  let saved = 0
  for (const file of files) {
    const text = readFileSync(safe(file), 'utf8')
    if (!han.test(text)) continue
    const sha = hash(text)
    const snapshot = local + '/snapshots/' + sha + '.txt'
    if (!existsSync(safe(snapshot))) write(snapshot, text)
    if (hash(readFileSync(safe(snapshot))) !== sha) throw Error('Damaged snapshot: ' + file)
    const history = archive[file] ??= []
    if (!history.includes(sha)) history.push(sha)
    saved++
    for (const {en, zh} of pairs(text)) {
      const entry = memory[key(file, en)] ??= { en, candidates: [] }
      if (!entry.candidates.some(c => c.zh === zh && c.file === file))
        entry.candidates.push({ zh, file, sha })
    }
  }
  write(local + '/sources.json', archive)
  write(local + '/legacy.json', memory)
  console.log({ saved, segments: Object.keys(memory).length })
}
