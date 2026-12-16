import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { documents, root, safe, han, blocks, literal, protectedText } from './memory.mjs'

export function violations(text) {
  return blocks(text).filter(block => !literal.test(block) && (
    /^## Part [12]\b.*(?:English|Bilingual)/im.test(block) ||
    han.test(block.replace(protectedText, ''))))
}

export function check(base = 'HEAD') {
  const prior = new Set(execFileSync('git', ['ls-tree','-rz','--name-only',base], {
    cwd: root, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024
  }).split('\0'))
  // A renamed file is not a new original.
  const renamed = execFileSync('git', ['diff','--cached','-M20%','--name-status','--diff-filter=R','-z',base], {
    cwd: root, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024
  }).split('\0')
  for (let i = 0; i + 2 < renamed.length; i += 3) prior.add(renamed[i + 2])
  const failures = []
  for (const file of documents()) {
    if (prior.has(file) && !file.endsWith('AGENTS.md')) continue
    if (violations(readFileSync(safe(file),'utf8')).length) failures.push(file)
  }
  if (failures.length) throw Error('Expected English originals: ' + failures.join(', '))
  console.log('English source check passed for new Markdown and agent instructions')
}
