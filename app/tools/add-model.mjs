// Puts a finished model on the site:   node tools/add-model.mjs ../PHASES/phase-1-fundamentals/crate/crate.blend
// Run it again after changing the .blend. It never changes the .blend or the words in model.md.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), models = path.resolve(here, '../content/models');
const blend = path.resolve(process.argv[2] || '');
const stop = m => { console.error(m); process.exit(1); };
if (!process.argv[2] || !blend.endsWith('.blend') || !fs.existsSync(blend)) stop('Give the path of a .blend file, or drop one on add-model.cmd.');
const slug = path.basename(blend, '.blend').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const base = 'C:/Program Files/Blender Foundation';
const exe = process.env.BLENDER || (fs.existsSync(base) ? fs.readdirSync(base) : []).sort((a, b) => b.localeCompare(a, undefined, { numeric: true })).map(d => `${base}/${d}/blender.exe`).find(f => fs.existsSync(f));
if (!exe) stop('Blender was not found. Set BLENDER to the path of blender.exe.');

const dir = path.join(models, slug), md = path.join(dir, 'model.md'), isNew = !fs.existsSync(md);
fs.mkdirSync(dir, { recursive: true });
if (isNew) {
  const phase = blend.match(/phase-(\d)/)?.[1] || '', d = fs.statSync(blend).mtime, day = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(x => String(x).padStart(2, '0')).join('-');
  const name = slug.replace(/-/g, ' ').replace(/^./, c => c.toUpperCase());
  fs.writeFileSync(md, `---\ntitle: ${name}\nphase: ${phase}\ndate: ${day}\nabout: \nminutes: \ntools: \nshortcuts: \nnotes: \nturn: -30\n---\n\n## How I made it\n\n## What I would change\n`);
}
const turn = +(fs.readFileSync(md, 'utf8').match(/^turn:\s*(-?[\d.]+)/m)?.[1] ?? -30);
const run = spawnSync(exe, ['-b', '--factory-startup', '--disable-autoexec', blend, '--python-exit-code', '1', '--python', path.join(here, 'read_blend.py'), '--', dir.replace(/\\/g, '/'), slug, String(turn), ...[path.join(path.dirname(blend), 'references'), path.resolve(here, '../../references', slug)].map(p => p.replace(/\\/g, '/'))], { encoding: 'utf8', maxBuffer: 1 << 28 });
if (!run.stdout?.includes('@@done')) stop('Blender could not read this file:\n' + `${run.stdout}\n${run.stderr}`.split('\n').filter(l => /error|line \d+|no visible/i.test(l)).slice(-8).join('\n'));
const d = JSON.parse(fs.readFileSync(path.join(dir, 'details.json'), 'utf8')), mb = fs.statSync(path.join(dir, slug + '.glb')).size / 1048576;
console.log(`Added ${slug}: ${d.mesh.tris} triangles, ${mb.toFixed(1)} MB.`);
for (const w of d.warnings) console.log('  Check: ' + w);
if (mb > 10) console.log('  Check: this is heavy for phones. Lower the detail or the texture size.');
if (isNew) console.log(`  Next: write the steps, tools and shortcuts in content/models/${slug}/model.md`);
