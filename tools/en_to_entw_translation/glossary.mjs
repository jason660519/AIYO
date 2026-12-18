import { readdirSync, existsSync } from 'node:fs'
import { glossary, relocate } from './engine.mjs'
import { write, safe } from './memory.mjs'

const workspaces = ['platform', 'governance/property', ...readdirSync(safe('products'), {withFileTypes:true})
  .filter(d => d.isDirectory()).map(d => 'products/' + d.name)]
for (const workspace of workspaces) {
  const source = workspace + '/docs/terms.en.json'
  if (!existsSync(safe(source))) continue
  const rows = glossary(workspace)
  const output = 'translations/bilingual/' + workspace + '/docs/glossary.md'
  const lines = ['# ' + workspace + ' · English and Traditional Chinese', '',
    '| Term | English | Traditional Chinese | Source |', '|---|---|---|---|']
  for (const row of rows) {
    const link = row.source ? relocate('[Source](' + row.source + ')', source, output) : '—'
    const label = row.abbr || row.name
    lines.push('| <a id="' + row.id + '"></a><a id="' + row.id + '-zh"></a>' + label +
      ' | **' + row.name + '** ' + row.meaning + ' | **' + row.zh.name + '** ' + row.zh.meaning + ' | ' + link + ' |')
  }
  write(output, lines.join('\n') + '\n')
  console.log(output, rows.length)
}
