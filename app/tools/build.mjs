// Turns content/ into data.js.   node tools/build.mjs          build once
//                                node tools/build.mjs --serve  build, open the site, rebuild on every refresh
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { marked } from './marked.esm.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const at = (...p) => path.join(root, ...p);
const web = p => path.relative(root, p).split(path.sep).map(encodeURIComponent).join('/');
const list = d => fs.existsSync(d) ? fs.readdirSync(d).filter(f => !/^[_.]/.test(f)) : [];

function read(file) {
  const raw = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const m = raw.match(/^---\n([\s\S]*?)\n---\n?/);
  const meta = {};
  for (const line of m ? m[1].split('\n') : []) {
    const i = line.indexOf(':');
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return { meta, body: m ? raw.slice(m[0].length) : raw };
}
// Image and link paths in a note are relative to the note's own file.
function toHtml(body, file) {
  return marked.parse(body, { gfm: true })
    .replace(/(<(?:img|a)[^>]*? (?:src|href)=")(?![a-z][a-z0-9+.-]*:|#|\/)([^"]+)"/gi, (_, a, p) => {
      const target = path.resolve(path.dirname(file), decodeURIComponent(p));
      if (!fs.existsSync(target)) console.warn(`  ! ${web(file)}: file not found: ${p}`);
      return `${a}${web(target)}"`;
    })
    .replace(/<img /g, '<img loading="lazy" ')
    .replace(/<table>/g, '<div class="scroll"><table>').replace(/<\/table>/g, '</table></div>');
}
const plain = html => html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const byDate = (a, b) => (b.date || '').localeCompare(a.date || '') || a.title.localeCompare(b.title);

function entry(file, slug) {
  const { meta, body } = read(file);
  const html = toHtml(body, file);
  return { ...meta, slug, title: meta.title || slug, html, text: plain(html) };
}
function sheet(file) {
  const { meta, body } = read(file);
  const groups = [];
  const strip = s => s.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[*`]/g, '').replace(/\\\|/g, '|').trim();
  for (const line of body.split('\n')) {
    if (line.startsWith('## ')) groups.push({ title: line.slice(3).replace(/^\d+\.\s*/, '').trim(), keys: meta.type === 'keys', items: [] });
    else if (groups.length && /^\|/.test(line)) {
      const c = line.split(/(?<!\\)\|/).slice(1, -1).map(strip);
      if (/^:?-+:?$/.test(c[0]) || /^(Term|Key|Name)$/.test(c[0])) continue;
      groups.at(-1).items.push(c.length >= 4 ? { k: c[0], s: c[1], a: c[2], t: c[3] } : { k: c[0], a: c[1] });
    }
  }
  return { groups: groups.filter(g => g.items.length) };
}
function build() {
  const notes = list(at('content/notes')).filter(f => f.endsWith('.md')).map(f => entry(at('content/notes', f), f.slice(0, -3))).sort(byDate);
  const models = list(at('content/models')).filter(d => fs.existsSync(at('content/models', d, 'model.md'))).map(d => {
    const dir = at('content/models', d), files = list(dir);
    const image = files.find(f => /^cover\.(webp|png|jpe?g)$/i.test(f)) || files.find(f => /\.(webp|png|jpe?g)$/i.test(f));
    const glb = files.find(f => f.endsWith('.glb'));
    const file = f => web(path.join(dir, f)), has = f => fs.existsSync(path.join(dir, f));
    const details = has('details.json') ? JSON.parse(fs.readFileSync(path.join(dir, 'details.json'), 'utf8')) : undefined;
    if (details) { delete details.warnings; details.textures = (details.textures || []).filter(t => has(t.file)).map(t => ({ ...t, file: file(t.file) })); if (details.uv?.file) details.uv.file = file(details.uv.file); }
    const page = entry(path.join(dir, 'model.md'), d);
    // A model made from another one (`base`) shows the drawings of that one.
    const drawn = has('references') || !page.base ? dir : at('content/models', page.base);
    const refs = list(path.join(drawn, 'references')).filter(f => /\.(webp|png|jpe?g)$/i.test(f)).map(f => web(path.join(drawn, 'references', f)));
    return { ...page, image: image && file(image), model: glb && file(glb), wire: has('wire.bin') ? file('wire.bin') : undefined, details, refs,
      stages: has('stages/stages.json') ? JSON.parse(fs.readFileSync(path.join(dir, 'stages/stages.json'), 'utf8')) : undefined, parts: has('stages/parts.glb') ? file('stages/parts.glb') : undefined,
      seasons: has('seasons') ? Object.fromEntries(list(path.join(dir, 'seasons')).filter(f => f.endsWith('.glb')).map(f => [f.slice(0, -4), file('seasons/' + f)])) : undefined };
  }).sort(byDate);
  const sheets = list(at('content/cheatsheet')).filter(f => f.endsWith('.md')).sort().map(f => sheet(at('content/cheatsheet', f)));
  fs.writeFileSync(at('data.js'), 'window.SITE = ' + JSON.stringify({ notes, sheets, models }).replace(/</g, '\\u003c') + ';\n');
  return `${notes.length} notes, ${sheets.reduce((n, s) => n + s.groups.reduce((a, g) => a + g.items.length, 0), 0)} cheat sheet entries, ${models.length} models`;
}
console.log('Built: ' + build());

if (process.argv.includes('--serve')) {
  const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json', '.gif': 'image/gif', '.svg': 'image/svg+xml', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.mp4': 'video/mp4' };
  const port = Number(process.env.PORT) || 4350, url = `http://127.0.0.1:${port}/`;
  const open = () => process.argv.includes('--no-open') || spawn('cmd', ['/c', 'start', '', url], { detached: true, stdio: 'ignore' });
  http.createServer((req, res) => {
    try {
      const p = decodeURIComponent(new URL(req.url, url).pathname);
      const file = path.resolve(root, '.' + (p === '/' ? '/index.html' : p));
      if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { res.writeHead(404); return res.end('Not found'); }
      if (file === at('data.js')) build();
      res.writeHead(200, { 'Content-Type': (types[path.extname(file).toLowerCase()] || 'application/octet-stream') + (/\.(html|css|js)$/.test(file) ? '; charset=utf-8' : ''), 'Cache-Control': 'no-store' });
      fs.createReadStream(file).pipe(res);
    } catch (e) { console.error(e.message); if (!res.headersSent) res.writeHead(500); res.end('Error'); }
  }).on('error', e => { if (e.code === 'EADDRINUSE') { console.log('Already running at ' + url); open(); } else throw e; })
    .listen(port, '127.0.0.1', () => { console.log(`Open at ${url}\nRefresh the page after editing a note. Close this window to stop.`); open(); });
}
