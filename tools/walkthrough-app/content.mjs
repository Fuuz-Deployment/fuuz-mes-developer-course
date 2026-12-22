// Reads the lab steps in walkthrough/paths and turns each into the fields the app stores.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { createRequire } from 'node:module';

export async function readSteps(root) {
  const need = createRequire(join(root, 'tools/quickstart-pdf/x.js'));
  const { marked } = await import(need.resolve('marked')).then((m) => (m.marked ? m : m.default));
  const YAML = need('yaml');
  const steps = {};
  const dir = join(root, 'walkthrough/paths');
  for (const path of readdirSync(dir).sort()) {
    const course = path.startsWith('00-') ? 'setup' : 'l' + path.match(/^(\d+b?)-/)[1];
    for (const file of readdirSync(join(dir, path)).filter((f) => f.endsWith('.md')).sort()) {
      const [, number, key] = file.match(/^(\d+)-(.+)\.md$/);
      const [, front, markdown] = readFileSync(join(dir, path, file), 'utf8').replace(/\r/g, '').match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
      const fm = YAML.parse(front);
      const shot = fm.screenshot && join(root, 'walkthrough', fm.screenshot);
      steps[`${course}__${key}`] = { course, key, number: +number, fm, markdown: markdown.trim(), ...render(marked, markdown), shot: shot && existsSync(shot) ? shot : null };
    }
  }
  return steps;
}

const html = (marked, md) => marked.parse(md).trim()
  .replace(/<li>([\s\S]*?)<\/li>/g, (_, b) => `<li>${b.trim().replace(/^<p>([\s\S]*?)<\/p>\s*/, '$1')}</li>`)
  .replace(/<pre><code class="language-(\w+)">/g, '<pre data-lang="$1"><code>').replace(/\n<\/code><\/pre>/g, '</code></pre>')
  .replace(/<a href="(https?:[^"]+)">/g, '<a href="$1" target="_blank" rel="noopener noreferrer">')
  .replace(/&#39;/g, "'");

// "Name it exactly" becomes the app's copy list when every row is Record | Field | `one value`.
// Any other table stays in the text, so no name is lost.
function render(marked, markdown) {
  const at = markdown.match(/^## Name it exactly\n([\s\S]*?)(?=^## |$(?![\s\S]))/m);
  if (!at) return { html: html(marked, markdown), nameIt: [] };
  const lines = at[1].trim().split('\n');
  const rows = lines.filter((l) => l.startsWith('|')).map((l) => l.replace(/^\||\|$/g, '').split(/(?<!\\)\|/).map((c) => c.trim()));
  const [head, , ...body] = rows;
  const simple = head.join() === 'Record,Field,Value' && lines.every((l) => !l.trim() || l.startsWith('|'))
    && body.every(([r, f, v]) => /^`[^`]+`$/.test(v) && !`${r}${f}`.includes('`'));
  if (!simple) return { html: html(marked, markdown), nameIt: [] };
  return { html: html(marked, markdown.replace(at[0], '')), nameIt: body.map(([record, field, value]) => ({ record, field, value: value.slice(1, -1) })) };
}
