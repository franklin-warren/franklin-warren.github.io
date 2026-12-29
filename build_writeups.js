// Turns writeups/<project>.md into writeups/<project>.json, which a project page loads.
// Format: "lead:", "status:" and optional "quote:", "quote_by:" and "letter:" lines at the top, "## " headings, plain paragraphs,
// "- " list items, $inline$ and $$display$$ maths (write \$ for a plain dollar sign), rendered with KaTeX,
// and [[todo: note]] for a part that is not written yet.
// Photos: ![caption](img/folder/name.jpg), one per line; lines in a row sit side by side.
// The page loads katex/katex.min.css and katex/fonts for the maths.
// Usage: npm install katex, then: node build_writeups.js
const fs = require('fs'), path = require('path'), katex = require('katex');
const dir = path.join(__dirname, 'writeups');
const esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const math = (t, display) => katex.renderToString(t, { output: 'htmlAndMathml', displayMode: display, throwOnError: true });
// write \$ for a plain dollar sign; $...$ is maths
const inline = t => esc(t).replace(/\\\$/g, '\u0000')
  .replace(/\$([^$]+)\$/g, (_, m) => math(m.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>'), false))
  .replace(/\u0000/g, '$')
  .replace(/\[\[todo: ([^\]]+)\]\]/g, '<span class="todo">$1: not written yet.</span>');

for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.md'))) {
  const out = { lead: [], status: '', quote: '', quoteBy: '', letter: '', body: '' };
  const blocks = fs.readFileSync(path.join(dir, f), 'utf8').replace(/\r/g, '').split(/\n\s*\n/);
  const html = [];
  for (const b of blocks.map(b => b.trim()).filter(Boolean)) {
    const lines = b.split('\n');
    if (lines.every(l => /^(lead|status|quote|quote_by|letter):/.test(l))) {
      for (const l of lines) {
        const [k, ...v] = l.split(':'), text = v.join(':').trim();
        if (k === 'lead') out.lead.push(inline(text));
        else out[{ status: 'status', quote: 'quote', quote_by: 'quoteBy', letter: 'letter' }[k]] = inline(text);
      }
    } else if (b.startsWith('## ')) html.push(`<h2>${inline(b.slice(3))}</h2>`);
    else if (b.startsWith('$$') && b.endsWith('$$')) html.push(`<div class="eq">${math(b.slice(2, -2).trim(), true)}</div>`);
    else if (lines.every(l => l.startsWith('- '))) html.push(`<ul>${lines.map(l => `<li>${inline(l.slice(2))}</li>`).join('')}</ul>`);
    else if (lines.every(l => /^!\[.*\]\(.+\)$/.test(l))) {   // photos on lines in a row sit side by side
      const pics = lines.map(l => l.match(/^!\[(.*)\]\((.+)\)$/)).map(([, cap, src]) =>
        `<figure style="flex:1 1 220px;max-width:420px;margin:0"><a href="${src}" target="_blank" rel="noopener"><img src="${src}" alt="${esc(cap).replace(/"/g, '&quot;')}" loading="lazy" style="display:block;width:100%;height:auto;border:1.5px solid var(--line)"></a><figcaption style="margin-top:6px;font-size:14px;color:var(--mute)">${inline(cap)}</figcaption></figure>`);
      html.push(`<div style="display:flex;flex-wrap:wrap;gap:16px;margin:16px 0">${pics.join('')}</div>`);
    }
    else html.push(`<p>${inline(lines.join(' '))}</p>`);
  }
  out.body = html.join('\n');
  fs.writeFileSync(path.join(dir, f.replace(/\.md$/, '.json')), JSON.stringify(out));
  console.log(f, '->', html.length, 'blocks');
}
