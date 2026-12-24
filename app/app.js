(() => {
  const data = window.SITE || { notes: [], sheets: [], models: [], phases: [] };
  const $ = s => document.querySelector(s);
  const main = $('#main'), K = window.Keyboard;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };
  const words = s => s.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const icon = n => `<svg class="i" aria-hidden="true"><use href="#i-${n}"/></svg>`;
  const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
  const day = d => d ? new Date(d + 'T00:00').toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : '';
  const info = n => [n.phase && `Phase ${n.phase}`, day(n.date)].filter(Boolean).join(', ');
  const num = n => /^\d+$/.test(n || '') ? (+n).toLocaleString() : n;
  const empty = (t, p) => `<div class="empty"><p><b>${t}</b></p><p>${p}</p></div>`;

  // Cheat sheet entries, each with a stable id used for links and pins.
  const groups = data.sheets.flatMap(s => s.groups).map(g => ({ ...g, id: slug(g.title), items: g.items.map(i => ({ ...i, id: slug(g.title) + '~' + i.k })) }));
  const entries = groups.flatMap(g => g.items.map(i => ({ ...i, g })));
  const pins = () => store.get('pins', []).filter(id => entries.some(e => e.id === id));
  const row = (i, g) => {
    const on = pins().includes(i.id);
    return `<li class="row" data-row="${esc(i.id)}"><span class="k">${g.keys ? K.kbd(i.k) : esc(i.k)}</span><span class="a">${esc(i.a)}</span><button type="button" class="pin" data-pin="${esc(i.id)}" aria-pressed="${on}" aria-label="Pin ${esc(i.k)}">${icon('pin')}</button></li>`;
  };

  // Phases: an item counts as finished when a model folder has the same name.
  const phases = data.phases.map(p => {
    const items = p.items.map(([id, name, about]) => ({ id, name, about, model: data.models.find(m => m.slug === id) }));
    return { ...p, items, done: items.filter(i => i.model).length };
  });
  const now = phases.find(p => p.done < p.items.length) || phases.at(-1);

  const noteList = notes => `<ul class="list">${notes.map(n => `<li><a href="#/notes/${n.slug}"><b>${esc(n.title)}</b><span>${esc(n.summary)}</span><small>${esc(info(n))}</small></a></li>`).join('')}</ul>`;
  const grid = models => `<ul class="grid">${models.map(m => `<li><a href="#/models/${m.slug}">${m.image ? `<img src="${esc(m.image)}" alt="" loading="lazy">` : `<span class="noimg">${icon('models')}</span>`}<span class="cap2"><b>${esc(m.title)}</b><small>${esc([tris(m) && num(tris(m)) + ' triangles', m.minutes && m.minutes + ' min'].filter(Boolean).join(', ') || info(m))}</small></span></a></li>`).join('')}</ul>`;

  // Models: facts come from details.json, which tools/add-model.mjs reads out of the .blend file.
  const tris = m => String(m.details?.mesh.tris ?? m.tris ?? '');
  const csv = s => (s || '').split(',').map(x => x.trim()).filter(Boolean);
  const len = x => x >= 1 ? `${+x.toFixed(2)} m` : x >= .01 ? `${+(x * 100).toFixed(1)} cm` : `${+(x * 1000).toFixed(1)} mm`;
  const dims = s => s.map(len).join(' × ');
  const uses = m => csv(m.shortcuts).map(k => { const e = entries.find(e => e.g.title === 'Edit Mode' && e.k === k) || entries.find(e => e.g.keys && e.k === k); return { k, a: e?.a, href: e && `#/keyboard/${K.modeOf(e.g.title)}/${encodeURIComponent(k)}` }; });
  const notesOf = m => data.notes.filter(n => csv(m.notes).includes(n.slug) || csv(n.models).includes(m.slug));
  const modelsOf = n => data.models.filter(m => notesOf(m).includes(n));
  const faces = d => [[d.mesh.quads, 'quad'], [d.mesh.triangles, 'triangle'], [d.mesh.ngons, 'n‑gon']].filter(x => x[0]).map(x => `${x[0].toLocaleString()} ${x[1]}${x[0] === 1 ? '' : 's'}`).join(', ');
  const mods = d => d.objects.flatMap(o => o.modifiers.map(x => ({ ...x, on: o.name })));
  const byHand = m => csv(m.shortcuts).some(k => /^Ctrl\+(Shift\+)?B$/.test(k));
  const bevel = m => { if (m.bevels) return esc(m.bevels); const b = mods(m.details).filter(x => x.type === 'BEVEL'); return [b.length && `Yes, with ${plural(b.length, 'modifier')}`, byHand(m) && `${b.length ? 'and by hand' : 'Yes, by hand'} with Ctrl+B`].filter(Boolean).join(' ') || (m.shortcuts ? 'No' : 'No bevel modifier'); };
  const dl = rows => `<dl class="facts">${rows.filter(x => x[1]).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl>`;
  const chips = m => `<ul class="chips">${uses(m).map(u => `<li>${u.href ? `<a href="${u.href}" title="${esc(u.a)}">${K.kbd(u.k)}</a>` : K.kbd(u.k)}</li>`).join('')}</ul>`;

  // The untouched default cube stands in until the first model is added.
  const CUBE = { slug: '', cube: true, title: 'The default cube', about: 'Every Blender model starts here. My first one will take its place soon.', html: '', refs: [], details: { size: [2, 2, 2], mesh: { verts: 8, edges: 12, faces: 6, tris: 12, quads: 6, triangles: 0, ngons: 0 }, objects: [{ name: 'Cube', modifiers: [] }], materials: [], textures: [] } };
  const find3d = id => id ? data.models.find(m => m.slug === id) : CUBE;

  const can3d = m => (m.model || m.cube) && location.protocol !== 'file:';
  // A model with stages changes form as you read. Without 3D the steps show their pictures instead.
  const staged = m => m.stages && can3d(m) && !m.flat;
  const stage = (m, bare) => `<div class="view" ${can3d(m) ? `data-view="${esc(m.slug)}"` : ''}>${m.image ? `<img src="${esc(m.image)}" alt="${esc(m.title)}" decoding="async">` : ''}
      ${can3d(m) ? `<div class="modes seg" role="group" aria-label="Show as">${[['final', 'Finished'], ['clay', 'Clay'], ['topology', 'Topology']].map(([id, t], i) => `<button type="button" data-mode3d="${id}" aria-pressed="${id === 'final'}" aria-keyshortcuts="${i + 1}">${t}<kbd aria-hidden="true">${i + 1}</kbd></button>`).join('')}</div>
      <div class="zoom">${[['in', 'plus', 'Zoom in'], ['out', 'minus', 'Zoom out'], ['reset', 'reset', 'Reset view'], ['full', 'full', 'Full screen']].map(([a, i, t]) => `<button type="button" data-cam="${a}" aria-label="${t}" title="${t}">${icon(i)}</button>`).join('')}</div>
      <p class="square"></p>` : m.model ? '<p class="square">Open the site with open-notes.cmd to see this in 3D.</p>' : ''}</div>`;

  // Home: one model after another, newest first. The list starts again before you reach its end.
  const piece = m => {
    const d = m.details, ns = notesOf(m);
    return `<article class="piece" aria-label="${esc(m.title)}">${stage(m)}<div class="side-info">
      <h2>${m.cube ? esc(m.title) : `<a href="#/models/${m.slug}">${esc(m.title)}</a>`}</h2>${info(m) ? `<p class="meta">${esc(info(m))}</p>` : ''}${m.about ? `<p>${esc(m.about)}</p>` : ''}
      ${d ? dl([['Size', dims(d.size)], ['Topology', faces(d)], ['Triangles', num(tris(m))], ['Bevels', m.cube ? 'No' : bevel(m)], ['Textures', d.textures.length ? plural(d.textures.length, 'image') : 'None'], ['Tools', esc(m.tools)]]) : dl([['Triangles', num(tris(m))], ['Tools', esc(m.tools)]])}
      ${m.shortcuts ? `<h3>Shortcuts used</h3>${chips(m)}` : ''}
      ${ns.length ? `<h3>Notes</h3><ul class="links">${ns.map(n => `<li><a href="#/notes/${n.slug}">${esc(n.title)}</a></li>`).join('')}</ul>` : ''}
      ${m.cube ? '' : `<a class="btn" href="#/models/${m.slug}">See its parts</a>`}</div></article>`;
  };
  const home = () => `<h1 class="sr">My models</h1><div class="feed" role="feed" aria-label="My models"></div>`;

  // Only views near the screen are live 3D. The rest are pictures, so a long scroll stays light.
  // Models start when scrolling pauses, so a fast swipe stays smooth and downloads nothing it only passes.
  let near, engine, moved = -1e9, pause; const live = new Map(), wanted = new Set();
  const watch = els => { near ||= new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? wanted.add(e.target) : (wanted.delete(e.target), sleep(e.target))); settle(); }, { rootMargin: '35% 0px' }); els.forEach(x => near.observe(x)); };
  function settle() { clearTimeout(pause); const left = moved + 140 - performance.now(); if (left > 0) pause = setTimeout(settle, left); else { wanted.forEach(wake); wanted.clear(); } }
  addEventListener('viewlost', () => { const els = [...live.keys()]; els.forEach(sleep); els.forEach(x => wanted.add(x)); settle(); });
  function sleep(el) { const v = live.get(el); live.delete(el); v?.then(a => a?.dispose()); el.classList.remove('live'); }
  // Keys 1, 2 and 3 act on the 3D view nearest the middle of the screen.
  const midView = () => { const off = v => { const r = v.getBoundingClientRect(); return Math.abs(r.top + r.height / 2 - innerHeight / 2); }; return [...main.querySelectorAll('[data-view]')].sort((a, b) => off(a) - off(b))[0]; };
  const inFeed = el => data.models.length > 1 && !!el.closest('.feed');
  function wake(el) {
    if (live.has(el)) return;
    const m = find3d(el.dataset.view);
    const v = (engine ||= import('./viewer.js')).then(E => live.get(el) !== v ? null : E.mount(el, { cube: m.cube, title: m.title, glb: m.model, wire: m.wire, details: m.details, turn: m.turn ? +m.turn : undefined, ...(staged(m) && el.closest('.play') ? { stages: m.stages, parts: m.parts } : {}) }, { mode: el.querySelector('[aria-pressed=true]').dataset.mode3d, clickToZoom: inFeed(el), bare: !!el.closest('.story'), calm: calm.matches }))
      .then(a => { if (!a) return null; if (live.get(el) !== v) { a.dispose(); return null; } el.classList.add('live'); if (el.closest('.play')) queueMicrotask(() => follow('first')); if (!el.closest('.story')) el.querySelector('.square').innerHTML = `1 square = ${len(a.square)}<span class="hint">${inFeed(el) ? 'Click the model, then scroll to zoom' : 'Scroll to zoom'}</span>`; return a; })
      .catch(e => { console.warn(e); if (el.closest('.play')) { find3d(el.dataset.view).flat = true; go(); return null; } el.querySelector('.square').textContent = 'The 3D view could not start here.'; return null; });
    live.set(el, v);
  }
  function rest() { near?.disconnect(); near = null; clearTimeout(pause); wanted.clear(); [...live.keys()].forEach(sleep); }
  // One model at a time, so adding to the list never holds up a scroll.
  function more(f) {
    const list = data.models.length ? data.models : [CUBE], t = document.createElement('template'); t.innerHTML = piece(list[f.children.length % list.length]);
    const added = t.content.firstElementChild, view = added.querySelector('[data-view]'); f.append(added); if (view) watch([view]);
  }
  function feed(count = 1) { const f = $('.feed'); do more(f); while (--count > 0); scrolled(); }
  let tick;
  function scrolled() { tick = 0; follow(); const f = $('.feed'); if (f && data.models.length > 1) while (f.getBoundingClientRect().bottom < innerHeight * 3) more(f); }
  addEventListener('scroll', () => { moved = performance.now(); }, { passive: true });
  for (const ev of ['scroll', 'resize']) addEventListener(ev, () => tick ||= requestAnimationFrame(scrolled), { passive: true });

  function notes() {
    const ph = [...new Set(data.notes.map(n => n.phase).filter(Boolean))].sort(), tags = [...new Set(data.notes.flatMap(n => (n.tags || '').split(',').map(t => t.trim()).filter(Boolean)))].sort();
    return `<div class="page-head"><h1>Notes</h1></div>${data.notes.length > 3 ? `<div class="filters"><label class="field"><span>Filter notes</span><input type="search" data-notes-q></label>
      <label class="field"><span>Phase</span><select data-notes-phase><option value="">All phases</option>${ph.map(p => `<option value="${p}">Phase ${p}</option>`).join('')}</select></label>
      <label class="field"><span>Topic</span><select data-notes-tag><option value="">All topics</option>${tags.map(t => `<option>${esc(t)}</option>`).join('')}</select></label></div>` : ''}<div data-notes>${data.notes.length ? noteList(data.notes) : empty('No notes yet', 'Copy the template in content/notes to write the first one.')}</div>`;
  }
  function filterNotes() {
    const ws = words($('[data-notes-q]').value), p = $('[data-notes-phase]').value, t = $('[data-notes-tag]').value;
    const hit = data.notes.filter(n => (!p || n.phase === p) && (!t || (n.tags || '').split(',').some(x => x.trim() === t)) && ws.every(w => [n.title, n.summary, n.text].join(' ').toLowerCase().includes(w)));
    $('[data-notes]').innerHTML = hit.length ? noteList(hit) : empty('No notes match', 'Try a shorter word or another phase.');
  }
  function note(n) {
    const i = data.notes.indexOf(n), newer = data.notes[i - 1], older = data.notes[i + 1];
    return `<div class="reader"><article class="prose"><a class="back" href="#/notes">All notes</a><h1>${esc(n.title)}</h1><p class="meta">${esc(info(n))}</p>${n.html}${modelsOf(n).length ? `<h2>Models that use this</h2>${grid(modelsOf(n))}` : ''}
      <nav class="pager" aria-label="More notes">${older ? `<a href="#/notes/${older.slug}"><small>Older</small>${esc(older.title)}</a>` : '<span></span>'}${newer ? `<a href="#/notes/${newer.slug}"><small>Newer</small>${esc(newer.title)}</a>` : ''}</nav></article><aside class="toc" aria-label="On this page"></aside></div>`;
  }

  const pinned = () => { const mine = pins(); return mine.length ? `<h2>Pinned</h2><ul class="rows">${mine.map(id => { const e = entries.find(x => x.id === id); return row(e, e.g); }).join('')}</ul>` : ''; };
  const sheet = () => `<div class="page-head"><h1>Cheat sheet</h1><a class="btn" href="#/keyboard">Open the keyboard</a></div>
    <div class="sheet-tools"><label class="field"><span>Filter this page</span><input type="search" data-sheet-q placeholder="bevel, normals, Ctrl+B"></label>
    <label class="field jump"><span>Section</span><select data-sheet-jump>${groups.map(g => `<option value="${g.id}">${esc(g.title)}</option>`).join('')}</select></label></div>
    <section data-pinned>${pinned()}</section>
    <div class="sheet"><nav class="side" aria-label="Sections">${groups.map(g => `<button type="button" data-jump="${g.id}">${esc(g.title)}</button>`).join('')}</nav>
    <div class="sheet-body">${groups.map(g => `<section id="s-${g.id}" data-group><h2>${esc(g.title)}</h2><ul class="rows${g.keys ? ' keys-rows' : ''}">${g.items.map(i => row(i, g)).join('')}</ul></section>`).join('')}<div data-none hidden>${empty('Nothing matches', 'Try a shorter word, or press / to search the whole site.')}</div></div></div>`;
  function filterSheet() {
    const ws = words($('[data-sheet-q]').value); let any = false;
    $('[data-pinned]').hidden = ws.length > 0;
    document.querySelectorAll('[data-group]').forEach(s => {
      let n = 0;
      s.querySelectorAll('.row').forEach(r => { const t = (r.dataset.row.split('~')[1] + ' ' + r.querySelector('.a').textContent).toLowerCase(); r.hidden = !ws.every(w => t.includes(w)); n += !r.hidden; });
      s.hidden = !n; any ||= n > 0;
    });
    $('[data-none]').hidden = any;
  }

  const phaseList = () => `<div class="phases">${phases.map(p => `<details><summary><span class="num">${p.n}</span><span class="pt"><b>${esc(p.title)}</b><small>${esc(p.about)}</small></span></summary>
        <ul class="chips">${p.items.map(i => i.model ? `<li class="done"><a href="#/models/${i.id}">${esc(i.name)}<span class="sr"> (finished)</span></a></li>` : `<li>${esc(i.name)}</li>`).join('')}</ul></details>`).join('')}</div>`;
  function models() {
    const by = phases.map(p => ({ p, list: data.models.filter(m => +m.phase === p.n) })).filter(x => x.list.length), rest = data.models.filter(m => !phases.some(p => +m.phase === p.n));
    const nextUp = now?.items.find(i => !i.model);
    return `<div class="page-head"><h1>Models</h1></div>${data.models.length ? by.map(x => `<h2>Phase ${x.p.n}: ${esc(x.p.title)}</h2>${grid(x.list)}`).join('') + (rest.length ? `${by.length ? '<h2>Earlier work</h2>' : ''}${grid(rest)}` : '') : empty('No models yet', `Finished models appear here with a 3D view and how I made each one.${nextUp ? ` Next up: ${esc(nextUp.name.toLowerCase())}.` : ''}`)}
      <section class="plan"><h2>What I plan to model</h2>${phaseList()}</section>`;
  }
  // A model's page: the model on top, then the story with text and pictures side by side, then the details as cards.
  function model(m) {
    const d = m.details, ns = notesOf(m), us = uses(m), sec = (t, body) => body ? `<section class="part"><h2>${t}</h2>${body}</section>` : '';
    const fig = ims => { const n = ims.length;
      return `<figure class="fig"${n > 1 ? ` data-n="${n}"` : ''}><div class="reel">${ims.map((x, i) => `<img src="${esc(x.getAttribute('src'))}" alt="${esc(x.alt)}" loading="lazy" class="${i ? '' : 'on'} ${esc(x.title)}">`).join('')}</div><figcaption><span>${esc(ims[0].alt)}</span>${n > 1 ? `<button type="button" title="${calm.matches ? 'Play' : 'Pause'}" aria-label="${calm.matches ? 'Play' : 'Pause'} the pictures">${icon(calm.matches ? 'play' : 'pause')}</button>` : ''}</figcaption></figure>`; };
    const doc = document.createElement('template'), beats = []; doc.innerHTML = m.html;
    const split = (li, i, list) => {
      const ims = [...li.querySelectorAll('img')]; ims.forEach(x => x.remove());
      const b = li.querySelector('strong'), t = b && b.parentElement.firstElementChild === b ? b.textContent.replace(/[.:]$/, '') : ''; if (t) b.remove();
      return { ims, words: `${t ? `<h3>${list.matches('ol') ? `<span class="n">${i + 1}</span>` : ''}${esc(t)}</h3>` : ''}<p>${li.innerHTML.trim()}</p>` };
    };
    const lists = [...doc.content.querySelectorAll('ol,ul')].filter(l => l.querySelector('li img'));
    if (staged(m) && lists.length) {
      // Each step scrolls past the model. Everything up to the last step belongs to this part of the page.
      let label = '';
      for (const e of [...doc.content.children]) {
        if (!lists.length) break; e.remove();
        if (e.matches('h2')) label = e.textContent;
        else if (lists[0] === e) { lists.shift(); [...e.children].forEach((li, i) => { const name = li.querySelector('strong')?.textContent.replace(/[.:]$/, '') || ''; beats.push({ label: i ? '' : label, name, html: split(li, i, e).words }); }); label = ''; }
        else { const l = beats.at(-1); if (l && !label) l.html += e.outerHTML; }
      }
    } else for (const list of lists) {
      // A list item with pictures becomes a row: words on one side, the picture on the other.
      const rows = document.createElement('div'); rows.className = 'steps';
      rows.innerHTML = [...list.children].map((li, i) => { const s = split(li, i, list); return `<div class="step"><div class="words">${s.words}</div>${s.ims.length ? fig(s.ims) : ''}</div>`; }).join('');
      list.replaceWith(rows);
    }
    // Where the idea came from belongs with the drawings.
    const from = [...doc.content.querySelectorAll('h2')].find(h => h.textContent === 'Reference'); let source = '';
    if (from) { while (from.nextElementSibling && !from.nextElementSibling.matches('h2')) { source += from.nextElementSibling.outerHTML; from.nextElementSibling.remove(); } from.remove(); }
    const card = (t, v, s = '') => v ? `<li class="card"><small>${t}</small><b>${v}</b>${s ? `<span>${s}</span>` : ''}</li>` : '', cards = (list, cls = '') => list.some(Boolean) ? `<ul class="cards ${cls}">${list.join('')}</ul>` : '';
    // crate-angle-back-left.webp becomes "Back left".
    const named = (src, slug) => { const s = src.split('/').pop().replace(/\.\w+$/, '').split('-').filter((w, i) => w !== 'angle' && (i || w !== slug)).join(' '); return s.charAt(0).toUpperCase() + s.slice(1); };
    const pic = (src, alt, cap, sub) => `<li class="card pic"><a href="${esc(src)}" target="_blank" rel="noopener"><img src="${esc(src)}" alt="${esc(alt)}" loading="lazy">${cap ? `<b>${esc(cap)}</b><span>${esc(sub)}</span>` : ''}</a></li>`;
    const checks = d?.checks && [d.checks.open && plural(d.checks.open, 'open edge'), d.checks.shared && `${plural(d.checks.shared, 'edge')} shared by more than two faces`, d.checks.loose && plural(d.checks.loose, 'loose edge')].filter(Boolean).join(', ');
    const mats = d?.materials.filter(x => x.name !== 'No material') || [], ms = d ? mods(d) : [];
    const facts = d ? cards([
      card('Size', dims(d.size), 'Width, depth, height'), card('Triangles', num(tris(m)), 'What a game draws'),
      card('Topology', `${d.mesh.faces.toLocaleString()} faces`, `${faces(d)}. ${d.mesh.verts.toLocaleString()} points, ${d.mesh.edges.toLocaleString()} edges${checks ? `, ${checks}` : ''}.`),
      card('Bevels', bevel(m), [...new Set(ms.map(x => esc(`${x.name}: ${x.text}`)))].join('<br>')),
      card('Shading', d.smooth === 0 ? 'Flat' : d.smooth === 1 ? 'Smooth' : d.smooth != null && `${Math.round(d.smooth * 100)}% smooth`, plural(d.objects.length, 'separate part')),
      card(mats.length > 1 ? 'Materials' : 'Material', mats.map(x => `${x.color ? `<i style="background:${esc(x.color)}"></i>` : ''}${esc(x.name.replace(/_/g, ' '))}`).join('<br>'), mats.length === 1 && mats[0].color === null ? 'Color from a texture' : '')
    ]) : cards([card('Triangles', num(tris(m)))]);
    const head = `<header><a class="back" href="#/models">All models</a><h1>${esc(m.title)}</h1><p class="meta">${esc([info(m), m.minutes && `${m.minutes} minutes`].filter(Boolean).join(', '))}</p>${m.about ? `<p class="lead">${esc(m.about)}</p>` : ''}</header>`;
    return `<div class="story">${beats.length ? `<div class="play"><div class="stage">${stage(m, true)}<nav class="dots" aria-label="Parts of the model">${[m.title, ...beats.map(b => b.name)].map((t, i) => `<button type="button" data-dot="${i}" aria-label="${esc(t)}"><span>${esc(t)}</span></button>`).join('')}</nav></div><div class="beats"><section class="beat intro" data-x=".13">${head}</section>
      ${beats.map((b, i) => `<section class="beat${i % 2 ? ' far' : ''}" data-x="${i % 2 ? -.17 : .17}" ${m.stages.beats[i] ? `data-step="${i}"` : ''}><div class="words">${b.label ? `<h2>${esc(b.label)}</h2>` : ''}${b.html}</div></section>`).join('')}</div></div>` : `<div class="hero">${stage(m, true)}</div>`}<div class="tale">
      ${beats.length ? '' : head}
      ${doc.innerHTML.trim() ? `<article class="told">${doc.innerHTML}</article>` : ''}
      ${sec('The model in numbers', facts)}
      ${sec('Textures and UVs', d && cards([...d.textures.map(t => pic(t.file, `Texture ${t.name}`, t.use.join(', '), '')), d.uv?.file && pic(d.uv.file, 'UV layout', 'UV layout', 'Every face laid flat')], 'four'))}
      ${sec('Tools and shortcuts', (m.tools ? `<p>${esc(m.tools)}</p>` : '') + cards(us.map(u => `<li class="card key-card">${u.href ? `<a href="${u.href}">` : '<div>'}<span class="combo">${K.kbd(u.k)}</span><span>${esc(u.a || '')}</span>${u.href ? '</a>' : '</div>'}</li>`)))}
      ${sec('Notes', cards(ns.map(n => `<li class="card"><a href="#/notes/${n.slug}"><b>${esc(n.title)}</b></a></li>`), 'titles'))}
      ${sec('Reference drawings', (source || m.refs?.length) && `${source && `<div class="source">${source}</div>`}<ul class="gallery">${(m.refs || []).map(src => `<li><a href="${esc(src)}"><img src="${esc(src)}" alt="${esc(named(src, m.slug))}" loading="lazy"></a></li>`).join('')}</ul>`)}
    </div></div>`;
  }

  // The model stays in place while the text scrolls past, and takes the form that belongs to the text on screen.
  const calm = matchMedia('(prefers-reduced-motion:reduce)'), narrow = matchMedia('(max-width:48rem)');
  let beat = -1, change;
  const sideOf = b => narrow.matches ? 0 : +b.dataset.x;
  const ramp = (x, a, b) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  // Between two texts: the old one drifts up and fades, the model moves over and changes form halfway, then the new one fades in.
  function follow(first) {
    const play = $('.play'); if (!play) return;
    const list = [...play.querySelectorAll('.beat')], view = play.querySelector('.view'), s = view.getBoundingClientRect(), mid = narrow.matches ? (s.bottom + innerHeight) / 2 : s.top + s.height / 2;
    const c = list.map(b => { const r = b.getBoundingClientRect(); return r.top + r.height / 2; });
    let i = c.findLastIndex(y => y <= mid + 1); if (i < 0) i = 0;
    const t = i + 1 < c.length ? Math.max(0, Math.min(1, (mid - c[i]) / (c[i + 1] - c[i]))) : 0, k = ramp(t, .12, .68), n = k < .5 ? i : i + 1;
    list.forEach((b, j) => {
      const u = j === i ? t : j === i + 1 ? 1 - t : 1, box = b.firstElementChild, last = j === list.length - 1 && mid > c[j]; box.style.visibility = u < .36 ? '' : 'hidden';
      // Line after line: the heading leads, the text follows.
      [...box.children].forEach((x, l) => {
        const d = Math.min(l, 4) * .025, on = 1 - (j === i ? ramp(u, .1 + d, .26 + d) : ramp(u, .08 - d * .6, .3 - d));
        x.style.opacity = on; x.style.transform = on && !calm.matches && u && !last ? `translateY(${((mid - c[j]) * (.5 - (j === i ? d * 2 : -d * 4))).toFixed(1)}px)` : '';
      });
    });
    play.classList.toggle('told-now', i > 0 || t > .12);
    play.querySelectorAll('[data-dot]').forEach((x, j) => j === n ? x.setAttribute('aria-current', 'step') : x.removeAttribute('aria-current'));
    const m = find3d(view.dataset.view), stepOf = b => b.dataset.step ? m.stages.beats[b.dataset.step] : m.stages.intro, near = n === i ? list[i + 1] : list[i];
    live.get(view)?.then(v => {
      if (!v) return;
      const aim = () => v.toward(!calm.matches && near && t ? stepOf(near) : null, near ? sideOf(near) : 0, n === i ? k : 1 - k);
      if (n === beat && !first) return n === shown && aim();
      // A step that is only passed on a fast scroll does not start.
      beat = n; clearTimeout(change); change = setTimeout(() => { shown = n; v.stage(stepOf(list[n]), sideOf(list[n]), !!first); follow(); }, first ? 0 : 40);
    });
  }
  let shown = -1;

  // One scroll, swipe or arrow key goes to the next step, and the change plays by itself. Below the steps the page scrolls as usual.
  let trip = null, next = 0, ended = 0;
  // Where the page rests: each text in the middle, then the start of the details. Nothing if a text does not fit on the screen.
  function stops() {
    const play = $('.play'), view = play?.querySelector('.view'); if (!play || document.fullscreenElement || view.matches('.full') || document.querySelector('dialog[open]') || visualViewport?.scale > 1.01) return null;
    const nav = parseFloat(getComputedStyle(play.querySelector('.stage')).top) || 0, h = view.offsetHeight, from = narrow.matches ? nav + h : nav, mid = (from + innerHeight) / 2, list = [...play.querySelectorAll('.beat')];
    if (list.some(b => b.firstElementChild.offsetHeight > innerHeight - from)) return null;
    const out = list.map((b, i) => { const r = b.getBoundingClientRect(); return i ? Math.round(scrollY + r.top + r.height / 2 - mid) : 0; }); out.push(Math.round(scrollY + $('.tale').getBoundingClientRect().top - nav)); return out;
  }
  function travel(to, ms = 1200) {
    const play = $('.play'), from = scrollY, start = performance.now(), me = trip = { to }; next = 0;
    const end = () => { trip = null; ended = performance.now(); if (next) step(next); };
    if (calm.matches) { scrollTo({ top: to, behavior: 'instant' }); return end(); }
    requestAnimationFrame(function move(now) {
      if (trip !== me) return; if (!play.isConnected) { trip = null; return; }
      const p = Math.max(0, Math.min(1, (now - start) / ms)); scrollTo({ top: from + (to - from) * (1 - Math.cos(Math.PI * p ** .85)) / 2, behavior: 'instant' });
      p < 1 ? requestAnimationFrame(move) : end();
    });
  }
  // Goes one step down (1) or up (-1). Returns false where the page should scroll normally.
  function step(dir) {
    const all = stops(); if (!all) return false; const y = trip ? trip.to : scrollY;
    if (trip) { if (Math.sign(trip.to - scrollY) === dir) { next = y < all.at(-1) ? dir : 0; return true; } }
    else if (y > all.at(-1) + 2) return false;
    const to = dir > 0 ? all.find(s => s > (trip ? scrollY : y) + 4) : all.findLast(s => s < (trip ? scrollY : y) - 4); if (to === undefined) return false;
    travel(to); return true;
  }
  const land = () => { if (trip || touch) return; const all = stops(); if (!all || scrollY >= all.at(-1)) return; const to = all.reduce((a, b) => Math.abs(b - scrollY) < Math.abs(a - scrollY) ? b : a); if (Math.abs(to - scrollY) > 3) travel(to, 600); };
  let touch = null, wheelAt = 0, wheelBy = 0, still;
  function reading(story) {
    if (!story.querySelector('.play')) return;
    story.addEventListener('wheel', e => {
      if (e.ctrlKey || e.shiftKey || e.defaultPrevented || !e.deltaY || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      const all = stops(); if (!all) return; const dir = Math.sign(e.deltaY), now = performance.now(), by = e.deltaY * (e.deltaMode ? 33 : 1);
      // A spin of the wheel, or a flick that keeps rolling, counts once.
      const fresh = now - wheelAt > 160 || Math.sign(wheelBy) !== dir, held = !trip && now - ended > 250 && Math.abs(by) >= 80 && Math.abs(by) >= Math.abs(wheelBy); wheelAt = now; wheelBy = by;
      if (!trip && (scrollY > all.at(-1) + 2 || (dir > 0 && scrollY >= all.at(-1) - 2 && (fresh || held || now - ended > 700)))) return;
      e.preventDefault(); if (fresh || held) step(dir);
    }, { passive: false });
    story.addEventListener('touchstart', e => { const t = e.touches[0]; touch = e.touches.length === 1 ? { x: t.clientX, y: t.clientY } : { off: true }; }, { passive: true });
    story.addEventListener('touchmove', e => {
      if (!touch || touch.off) return; const t = e.touches[0], dx = t.clientX - touch.x, dy = touch.y - t.clientY;
      if (!touch.own) {
        if (!dx && !dy) return; const all = stops(), dir = Math.sign(dy);
        if (!all || Math.abs(dx) > Math.abs(dy) || (!trip && (scrollY > all.at(-1) + 2 || (dir > 0 ? scrollY >= all.at(-1) - 2 : scrollY <= 2)))) { touch.off = true; return; }
        touch.own = true;
      }
      if (e.cancelable) e.preventDefault(); if (!touch.done && Math.abs(dy) > 24) { touch.done = true; step(Math.sign(dy)); }
    }, { passive: false });
    for (const ev of ['touchend', 'touchcancel']) story.addEventListener(ev, e => { if (!e.touches.length) { const own = touch?.own; touch = null; if (own) land(); } }, { passive: true });
    // While a swipe moves the page, it does not also turn the model.
    story.addEventListener('pointermove', e => { if (touch?.own) e.stopPropagation(); }, true);
  }
  // After dragging the scrollbar, or a change of size, the page rests on the nearest step.
  addEventListener('scrollend', land);
  addEventListener('resize', () => { clearTimeout(still); still = setTimeout(land, 200); });
  addEventListener('pointerdown', e => { if (e.target === document.documentElement) trip = null; });

  // Pictures with several stages loop while they are on screen. A click pauses them.
  const reels = new WeakMap(), reel = f => { if (!reels.has(f)) reels.set(f, { i: 0, off: calm.matches }); return reels.get(f); };
  function frame(f, n) {
    const r = reel(f), im = [...f.querySelectorAll('img')], old = im[r.i]; r.i = n;
    im.forEach((x, i) => { x.loading = 'eager'; x.classList.toggle('on', i === n); x.classList.toggle('under', x === old && i !== n && !x.matches('.drawing')); });
    f.querySelector('figcaption span').textContent = im[n].alt; setTimeout(() => old.classList.remove('under'), 360);
  }
  function roll(f) {
    const r = reel(f), n = +f.dataset.n; clearTimeout(r.t); if (r.off) return;
    r.t = setTimeout(() => { frame(f, (r.i + 1) % n); roll(f); }, r.i === n - 1 ? 2400 : n < 3 ? 1700 : 780);
  }
  const halt = f => clearTimeout(reel(f).t);
  function pauseReel(f) {
    const r = reel(f), b = f.querySelector('button'); r.off = !r.off;
    if (r.off) halt(f); else { frame(f, (r.i + 1) % f.dataset.n); roll(f); }
    b.innerHTML = icon(r.off ? 'play' : 'pause'); b.title = r.off ? 'Play' : 'Pause'; b.setAttribute('aria-label', `${b.title} the pictures`);
  }

  // Rows and cards slide in each time they come into view. They get ready again once they are fully out of sight.
  let comers = [];
  function reveal() {
    const els = main.querySelectorAll('.step,.card,.told>h2,.part>h2'), figs = main.querySelectorAll('.fig[data-n]');
    const see = (list, margin, fn) => { const o = new IntersectionObserver(fn, { rootMargin: margin }); list.forEach(x => o.observe(x)); comers.push(o); };
    see(figs, '0px', es => es.forEach(e => e.isIntersecting ? roll(e.target) : halt(e.target)));
    if (calm.matches) { figs.forEach(f => frame(f, f.dataset.n - 1)); return; }
    els.forEach(x => x.classList.add('wait'));
    see(els, '0px 0px -12%', es => es.filter(e => e.isIntersecting).forEach((e, i) => { e.target.style.transitionDelay = `${Math.min(i, 5) * 60}ms`; e.target.classList.remove('wait'); }));
    see(els, '40px 0px', es => es.forEach(e => { if (!e.isIntersecting) { e.target.style.transitionDelay = ''; e.target.classList.add('wait'); } }));
  }

  // Router
  function render() {
    const hash = location.hash.replace(/^#\/?/, '');
    let parts; try { parts = hash.split('/').filter(Boolean).map(decodeURIComponent); } catch { parts = ['?']; }
    const [page = 'home', a, ...more] = parts, b = more.join('/');
    K.unmount(); rest(); comers.forEach(o => o.disconnect()); comers = []; main.querySelectorAll('.fig[data-n]').forEach(halt);
    main.className = 'p-' + page.replace(/\W/g, '');
    let tab = page, html;
    if (page === 'keyboard' || page === 'practice') { tab = 'keyboard'; K.mount(main, a || store.get('mode', 'edit'), page === 'keyboard' ? b : '', page === 'practice'); if (a) store.set('mode', a); }
    else {
      const n = data.notes.find(x => x.slug === a), m = data.models.find(x => x.slug === a);
      if (page === 'home') html = home();
      else if (page === 'notes') html = a ? n && note(n) : notes();
      else if (page === 'cheatsheet') html = sheet();
      else if (page === 'models') html = a ? m && model(m) : models();
      main.innerHTML = html || '<h1>Page not found</h1><p><a href="#/">Go to Home</a></p>';
    }
    document.querySelectorAll('[data-tab]').forEach(x => x.dataset.tab === tab ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current'));
    document.title = page === 'home' ? 'LowPoly' : `${main.querySelector('h1')?.textContent} | LowPoly`;
    if (page === 'home') { const back = history.state?.feed; feed(back?.count); if (back) { scrollTo({ top: back.y, behavior: 'instant' }); return true; } }
    if ($('.story')) {
      main.classList.add('p-story'); watch(main.querySelectorAll('[data-view]')); reveal(); beat = shown = -1; trip = touch = null; if ($('.story')) reading($('.story'));
      const y = history.state?.y; if (y) scrollTo({ top: y, behavior: 'instant' }); follow(); if (y) return true;
    }
    if (page === 'notes' && a) toc();
    if (page === 'cheatsheet') { spy(); if (a) { const id = [a, b].filter(Boolean).join('/'), r = [...main.querySelectorAll('[data-group] .row')].find(x => x.dataset.row === id); if (r) { r.scrollIntoView({ block: 'center' }); r.classList.add('flash'); return true; } } }
  }
  let begun = false, calmed;
  function go() {
    const change = () => { if (!render()) scrollTo({ top: 0, behavior: 'instant' }); main.focus({ preventScroll: true }); };
    // Pages hand over softly, and lists arrive one row after another.
    main.classList.remove('fresh'); const soft = begun && !calm.matches && !document.hidden; begun = true;
    const fresh = () => { change(); if (!calm.matches) { main.classList.add('fresh'); clearTimeout(calmed); calmed = setTimeout(() => main.classList.remove('fresh'), 1100); } };
    if (soft && document.startViewTransition) document.startViewTransition(fresh).ready.catch(() => {}); else fresh();
  }

  const visit = to => { if ((location.hash || '#/') === to) { history.replaceState(null, ''); go(); } else location.hash = to; };

  function toc() {
    const hs = [...main.querySelectorAll('.prose h2')];
    if (hs.length < 3) return;
    $('.toc').innerHTML = '<p class="meta">On this page</p>' + hs.map((h, i) => `<button type="button" data-h="${i}">${esc(h.textContent)}</button>`).join('');
  }
  let seen;
  function spy() {
    seen?.disconnect();
    seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) main.querySelectorAll('[data-jump]').forEach(b => b.dataset.jump === e.target.id.slice(2) ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')); }), { rootMargin: '-15% 0px -75%' });
    main.querySelectorAll('[data-group]').forEach(s => seen.observe(s));
  }

  // Search window
  const find = $('#find'), q = $('#q'), hits = $('#hits'); let results = [], at = 0;
  const pages = [['Home', '#/'], ['Notes', '#/notes'], ['Cheat sheet', '#/cheatsheet'], ['Keyboard', '#/keyboard'], ['Practice shortcuts', '#/practice'], ['Models', '#/models']].map(([t, href]) => ({ t, href, type: 'Page', text: '' }));
  const index = [...pages, ...data.notes.map(n => ({ t: n.title, href: '#/notes/' + n.slug, type: 'Note', text: [n.tags, n.text].join(' '), sub: n.summary })),
    ...data.models.map(m => ({ t: m.title, href: '#/models/' + m.slug, type: 'Model', text: [m.tags, m.about, m.tools, m.text].join(' ') })),
    ...entries.map(e => e.g.keys ? { t: e.a, key: e.k, href: `#/keyboard/${K.modeOf(e.g.title)}/${encodeURIComponent(e.k)}`, type: e.g.title, text: e.k + ' ' + (e.s || '') }
      : { t: e.k, sub: e.a, href: '#/cheatsheet/' + encodeURIComponent(e.id), type: e.g.title, text: e.a })];
  const mark = (s, ws) => ws.length ? String(s).split(new RegExp('(' + ws.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'i')).map((p, i) => i % 2 ? `<mark>${esc(p)}</mark>` : esc(p)).join('') : esc(s);
  function search() {
    const ws = words(q.value), s = ws.join(' ');
    results = ws.length ? index.map(x => {
      const t = x.t.toLowerCase(), all = t + ' ' + x.text.toLowerCase();
      if (!ws.every(w => all.includes(w))) return null;
      const score = x.key?.toLowerCase() === s ? 0 : t === s ? 1 : t.startsWith(s) ? 2 : ws.every(w => t.split(/\W+/).some(y => y.startsWith(w))) ? 3 : ws.every(w => t.includes(w)) ? 4 : 5;
      return { x, score };
    }).filter(Boolean).sort((a, b) => a.score - b.score).slice(0, 40).map(r => r.x) : [...pages, ...pins().map(id => index.find(x => x.href.includes(encodeURIComponent(id)) || (x.key && entries.find(e => e.id === id && e.k === x.key && e.g.title === x.type)))).filter(Boolean)];
    at = 0;
    hits.innerHTML = results.length ? results.map((r, i) => `<li role="option" id="h${i}" data-i="${i}" aria-selected="${!i}"><span class="ht"><b>${mark(r.t, ws)}</b>${r.sub ? `<small>${mark(r.sub, ws)}</small>` : ''}</span>${r.key ? `<span class="combo">${K.kbd(r.key)}</span>` : ''}<small class="type">${esc(r.type)}</small></li>`).join('') : `<li class="none" role="option" aria-disabled="true">Nothing found. Try a shorter word, or a key such as Ctrl+B.</li>`;
    hits.scrollTop = 0; q.setAttribute('aria-activedescendant', results.length ? 'h0' : '');
  }
  function move(d) {
    if (!results.length) return;
    at = (at + d + results.length) % results.length;
    hits.querySelectorAll('li').forEach((l, i) => l.setAttribute('aria-selected', i === at));
    $('#h' + at).scrollIntoView({ block: 'nearest' }); q.setAttribute('aria-activedescendant', 'h' + at);
  }
  function choose(i) { const r = results[i]; if (!r) return; find.close(); visit(r.href); }
  function openFind() { if (find.open) return; $('#help').close(); q.value = ''; search(); find.showModal(); q.focus(); }
  q.addEventListener('input', search);
  q.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); move(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); } else if (e.key === 'Enter') { e.preventDefault(); choose(at); } else if (e.key === 'Escape') { e.preventDefault(); find.close(); } });
  hits.addEventListener('click', e => { const l = e.target.closest('[data-i]'); if (l) choose(+l.dataset.i); });
  for (const d of document.querySelectorAll('dialog')) if (d.id !== 'photo') d.addEventListener('click', e => { if (e.target === d) d.close(); });

  function theme() {
    const root = document.documentElement, cur = root.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
    root.dataset.theme = cur === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
    live.forEach(v => v.then(a => a?.theme()));
  }
  // iPhones cannot put a page element in full screen, so there the view covers the page instead.
  function full(el) {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (!el.classList.toggle('full') && el.closest('.story')) live.get(el)?.then(v => v?.unzoom());
  }
  // The gallery opens a picture large, with the others one arrow or swipe away.
  const photo = $('#photo'); let shots = [], nth = 0, swipe = null;
  function show(i, first) {
    nth = (i + shots.length) % shots.length; const from = shots[nth].querySelector('img'), img = photo.querySelector('img');
    img.src = from.src; img.alt = from.alt; photo.querySelector('p').textContent = `${from.alt}, ${nth + 1} of ${shots.length}`;
    if (!calm.matches && !first) img.animate([{ opacity: 0, transform: 'scale(.97)' }, { opacity: 1, transform: 'none' }], { duration: 220, easing: 'ease-out' });
  }
  // A picture grows out of its place in the gallery, and goes back to it.
  const morph = (from, to, change) => {
    if (calm.matches || !document.startViewTransition) return change();
    from.style.viewTransitionName = 'shot'; document.documentElement.classList.add('still');
    const v = document.startViewTransition(() => { from.style.viewTransitionName = ''; change(); to.style.viewTransitionName = 'shot'; return to.decode?.().catch(() => {}); });
    v.finished.finally(() => { to.style.viewTransitionName = ''; document.documentElement.classList.remove('still'); });
  };
  const large = photo.querySelector('img');
  const grow = i => morph(shots[i].querySelector('img'), large, () => { photo.showModal(); show(i, true); });
  const shut = () => { if (photo.open) morph(large, shots[nth].querySelector('img'), () => photo.close()); };
  photo.addEventListener('cancel', e => { e.preventDefault(); shut(); });
  photo.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); show(nth + d); } });
  photo.addEventListener('click', e => { const b = e.target.closest('[data-turn]'); if (b) show(nth + +b.dataset.turn); else if (e.target.tagName !== 'IMG' && !e.target.closest('p')) shut(); });
  photo.addEventListener('touchstart', e => { swipe = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
  photo.addEventListener('touchend', e => { const d = swipe === null ? 0 : e.changedTouches[0].clientX - swipe; swipe = null; if (Math.abs(d) > 45) show(nth - Math.sign(d)); }, { passive: true });
  photo.addEventListener('close', () => shots[nth]?.focus({ preventScroll: true }));
  addEventListener('hashchange', () => { if (photo.open) photo.close(); });
  // Each picture keeps its own shape in the gallery.
  document.addEventListener('load', e => { if (e.target.matches?.('.gallery img')) { const li = e.target.closest('li'), r = e.target.naturalWidth / e.target.naturalHeight; li.style.setProperty('--w', r.toFixed(3)); li.classList.toggle('wide', r > 1.6); } }, true);
  const actions = { find: openFind, theme, help: () => $('#help').showModal() };
  const single = $('#single'); single.checked = store.get('single', true);
  single.addEventListener('change', () => store.set('single', single.checked));

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 'k') { e.preventDefault(); return openFind(); }
    if (document.querySelector('dialog[open]') || e.target.closest?.('input,select,textarea')) return;
    if (K.active() && K.keydown(e)) return;
    if (!e.ctrlKey && !e.metaKey && !e.altKey && !e.defaultPrevented && !e.target.closest?.('canvas') && !(e.key === ' ' && e.target.closest?.('a,button,summary'))) {
      const dir = { ArrowDown: 1, PageDown: 1, ArrowUp: -1, PageUp: -1, ' ': e.shiftKey ? -1 : 1 }[e.key]; if (dir && step(dir)) return e.preventDefault();
    }
    if (e.ctrlKey || e.metaKey || e.altKey || !single.checked) return;
    const to = { h: '#/', n: '#/notes', c: '#/cheatsheet', k: '#/keyboard', p: '#/practice', m: '#/models' }[e.key.toLowerCase()];
    if (to) { e.preventDefault(); visit(to); }
    else if (/^[123]$/.test(e.key)) midView()?.querySelectorAll('[data-mode3d]')[e.key - 1].click();
    else if (e.key === '/') { e.preventDefault(); openFind(); }
    else if (e.key === '?') actions.help();
    else if (e.key.toLowerCase() === 't') theme();
  });
  document.addEventListener('click', e => {
    const t = e.target, on = s => t.closest(s);
    if (on('.feed a') && data.models.length) history.replaceState({ feed: { y: scrollY, count: $('.feed').children.length } }, '');
    if (on('.story a[href^="#/"]')) history.replaceState({ y: scrollY }, '');
    if (on('[data-dot]')) { const y = stops()?.[+on('[data-dot]').dataset.dot]; if (y !== undefined) travel(y); else $('.play').querySelectorAll('.beat')[+on('[data-dot]').dataset.dot].scrollIntoView({ block: 'center' }); return; }
    if (on('.gallery a') && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); shots = [...on('.gallery').querySelectorAll('a')]; return grow(shots.indexOf(on('.gallery a'))); }
    if (on('.fig[data-n]')) pauseReel(on('.fig'));
    else if (on('[data-do]')) actions[on('[data-do]').dataset.do]();
    else if (on('[data-pin]')) {
      const b = on('[data-pin]'), id = b.dataset.pin, p = pins(), was = p.includes(id);
      store.set('pins', was ? p.filter(x => x !== id) : [...p, id]);
const y = b.getBoundingClientRect().top, box = $('[data-pinned]'), inBox = box.contains(b);
      box.innerHTML = pinned(); main.querySelectorAll('[data-group] [data-pin]').forEach(x => x.dataset.pin === id && x.setAttribute('aria-pressed', !was));
      if (inBox) (box.querySelector('[data-pin]') || $('[data-sheet-q]')).focus(); else scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });
    } else if (on('[data-jump]')) $('#s-' + on('[data-jump]').dataset.jump).scrollIntoView();
    else if (on('[data-h]')) main.querySelectorAll('.prose h2')[on('[data-h]').dataset.h].scrollIntoView();
    else if (on('[data-mode3d]')) { const b = on('[data-mode3d]'); b.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); live.get(b.closest('.view'))?.then(v => v?.mode(b.dataset.mode3d)); }
    else if (on('[data-cam]')) { const el = on('.view'), k = on('[data-cam]').dataset.cam; if (k === 'full') full(el); else live.get(el)?.then(v => k === 'reset' ? v?.reset() : v?.zoom(k === 'in' ? .8 : 1.25)); }
    else { const a = on('a[href^="#/"]'); if (a && a.getAttribute('href') === (location.hash || '#/')) visit(a.getAttribute('href')); }
  });
  main.addEventListener('input', e => { if (e.target.matches('[data-sheet-q]')) filterSheet(); if (e.target.matches('[data-notes-q],[data-notes-phase],[data-notes-tag]')) filterNotes(); if (e.target.matches('[data-sheet-jump]')) $('#s-' + e.target.value).scrollIntoView(); });
  $('.skip').addEventListener('click', e => { e.preventDefault(); main.focus(); });
  addEventListener('hashchange', go);
  render();

  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js');
})();
