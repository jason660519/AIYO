import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { blocks, hash, key, pairs, safe, scope, sourceText } from './memory.mjs'
import { glossary, lookup, ollama, protect, relocate, render, termsFor, valid } from './engine.mjs'
import { buildHtmlDocument } from './html.mjs'
import { violations } from './language.mjs'

const file = 'README.md'
const terms = glossary('platform')
const project = terms.find(t => t.id === 'project')
const zh = project.zh.name
const fixture = '# AIYO\n\n## Part 1 — English\n\nProject\n\n## Part 2 — Bilingual\n\n' + zh + '\n\nProject'
const base = {file,terms,legacy:{},output:'translations/zh-TW/README.md'}

test('existing bilingual pairs survive a second import without mixing domains', () => {
  assert.deepEqual(pairs(fixture), [{en:'Project',zh}])
  assert.deepEqual(blocks(sourceText(fixture)), ['# AIYO','Project'])
  assert.notEqual(scope('products/x/output/a/a.md'),scope('products/x/output/b/a.md'))
  assert.notEqual(key('platform/README.md','A'),key('products/x/README.md','A'))
})

test('ambiguous memory needs review', () => {
  const id = key(file,'Project')
  const legacy = {[id]:{candidates:[{file:'x',zh},{file:'y',zh:zh+zh}]}}
  assert.equal(lookup(legacy,file,'Project'),undefined)
  assert.equal(lookup(legacy,'x','Project'),zh)
})

test('reject changed numbers, link destinations, table shape and placeholders', () => {
  assert.equal(valid('Area 20 m',zh+' 21 m'),false)
  assert.equal(valid('[Test](here)', '['+zh+'](there)'),false)
  assert.equal(valid('|one|two|','|'+zh+'|'),false)
  const m = protect('Project 12 [site](test.md) `item`',terms)
  assert.equal(m.restore(m.masked),zh+' 12 [site](test.md) `item`')
  assert.throws(() => m.restore(m.masked.replace('⟦1⟧','')))
})

test('glossary terms are scoped and anchors remain available', () => {
  const property = glossary('governance/property')
  assert.ok(property.length >= 72)
  const doc = readFileSync(safe('governance/property/docs/TECHNICAL_TERMS.md'),'utf8')
  for (const term of property) assert.ok(doc.includes('id="'+term.id+'"'), term.id)
  assert.equal(terms.some(t => t.id==='edc'),false)
  assert.ok(termsFor('governance/property/README.md').some(t => t.id==='edc'))
})

test('protect fenced code containing a section marker and relocate actual links', async () => {
  const code = '~~~text\n## Part 2\n\n[site](a)\n~~~'
  const text = '# AIYO\n\n'+code+'\n\nProject'
  const {content} = await render({...base,text,memory:{},bilingual:true})
  assert.ok(content.includes(code))
  assert.equal(content.split(code).length,2)
  assert.ok(content.includes('Project\n\n'+zh))
  assert.equal(relocate('[a](docs/a.md#b) `[a](b)`',file,base.output),
    '[a](../../docs/a.md#b) `[a](b)`')
})

test('incremental work uses only changed blocks, never hides gaps', async () => {
  const memory = {}
  let calls = 0
  const provider = async () => { calls++; return zh }
  const first = await render({...base,text:'Fresh text\n\nNext',memory,provider})
  assert.equal(first.counts.translated,2)
  await render({...base,text:'Fresh text\n\nChanged',memory,provider})
  assert.equal(calls,3)
  const last = await render({...base,text:'Fresh text\n\nUntranslated',memory})
  assert.equal(last.counts.pending,1)
  assert.ok(last.content.includes('Untranslated'))
})

test('reviewed text wins over a machine draft', async () => {
  const id=key(file,'Fresh text')
  const row={en:'Fresh text',revision:hash('[]'),zh}
  const result=await render({...base,text:row.en,memory:{[id]:row},
    reviewed:{[id]:{...row,zh:zh+zh}}})
  assert.equal(result.content.trim(),zh+zh)
})

test('English originals allow literal paths and code', () => {
  assert.equal(violations('# Name\n\n[Reference](docs/'+zh+'.md)').length,0)
  assert.equal(violations('# Name\n\n'+zh).length,1)
  assert.equal(violations(fixture).length,3)
  assert.throws(() => safe('../outside'))
})

test('external model tags are refused before sending any text', async () => {
  await assert.rejects(ollama('test:cloud'))
})

test('relocate normalizes parent paths and preserves same-directory links', () => {
  assert.equal(
    relocate('[Source](../../governance/project-terminology.md#5-bilingual-documents)',
      'platform/docs/terms.en.json', 'translations/bilingual/platform/docs/glossary.md'),
    '[Source](../../../../governance/project-terminology.md#5-bilingual-documents)'
  )
  assert.equal(relocate('[Sibling](other.md)', 'docs/a.md', 'docs/b.md'), '[Sibling](other.md)')
})

test('bilingual HTML reader escapes unsafe input, renders toggles and glossary tooltips', () => {
  const id = key(file, 'Project <script>alert(1)</script> [bad](javascript:alert(1))')
  const { html, counts } = buildHtmlDocument({
    file,
    text: '# AIYO\n\nProject <script>alert(1)</script> [bad](javascript:alert(1))\n\nUntranslated line',
    terms,
    legacy: { [id]: { candidates: [{ file, zh: zh + ' <script>alert(1)</script> [bad](javascript:alert(1))' }] } },
    output: 'translations/html/README.md.html'
  })
  assert.equal(counts.pending, 1)
  assert.ok(html.includes('data-view="bilingual"'))
  assert.ok(html.includes('class="term"'))
  assert.ok(!html.includes('<script>alert(1)</script>'))
  assert.ok(!html.includes('href="javascript:'))
  assert.ok(html.includes('Translation pending'))
})
