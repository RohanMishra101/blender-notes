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
  const stage = (m, bare) => `<div class="view" ${can3d(m) ? `data-view="${esc(m.slug)}"` : ''}>${m.image ? `<img src="${esc(m.image)}" alt="${esc(m.title)}" decoding="async">` : ''}
      ${can3d(m) ? `<div class="modes seg" role="group" aria-label="Show as">${[['final', 'Finished'], ['clay', 'Clay'], ['topology', 'Topology']].map(([id, t], i) => `<button type="button" data-mode3d="${id}" aria-pressed="${id === 'final'}" aria-keyshortcuts="${i + 1}">${t}<kbd aria-hidden="true">${i + 1}</kbd></button>`).join('')}</div>
      <div class="zoom">${[...(bare ? [] : [['in', 'plus', 'Zoom in'], ['out', 'minus', 'Zoom out']]), ['reset', 'reset', 'Reset view'], ['full', 'full', 'Full screen']].map(([a, i, t]) => `<button type="button" data-cam="${a}" aria-label="${t}" title="${t}">${icon(i)}</button>`).join('')}</div>
      <p class="square"></p>` : m.model ? '<p class="square">Open the site with open-notes.cmd to see this in 3D.</p>' : ''}</div>`;

  // Home: one model after another, newest first. The list starts again before you reach its end.
  const piece = m => {
    const d = m.details, ns = notesOf(m);
    return `<article class="piece" aria-label="${esc(m.title)}">${stage(m)}<div class="side-info">
      <h2>${m.cube ? esc(m.title) : `<a href="#/models/${m.slug}">${esc(m.title)}</a>`}</h2>${info(m) ? `<p class="meta">${esc(info(m))}</p>` : ''}${m.about ? `<p>${esc(m.about)}</p>` : ''}
      ${d ? dl([['Size', dims(d.size)], ['Topology', faces(d)], ['Triangles', num(tris(m))], ['Bevels', m.cube ? 'No' : bevel(m)], ['Textures', d.textures.length ? plural(d.textures.length, 'image') : 'None'], ['Tools', esc(m.tools)]]) : dl([['Triangles', num(tris(m))], ['Tools', esc(m.tools)]])}
      ${m.shortcuts ? `<h3>Shortcuts used</h3>${chips(m)}` : ''}
      ${ns.length ? `<h3>Notes</h3><ul class="links">${ns.map(n => `<li><a href="#/notes/${n.slug}">${esc(n.title)}</a></li>`).join('')}</ul>` : ''}
      ${m.cube ? '' : `<a class="btn" href="#/models/${m.slug}">See how I made it</a>`}</div></article>`;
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
    const v = (engine ||= import('./viewer.js')).then(E => live.get(el) !== v ? null : E.mount(el, { cube: m.cube, title: m.title, glb: m.model, wire: m.wire, details: m.details, turn: m.turn ? +m.turn : undefined }, { mode: el.querySelector('[aria-pressed=true]').dataset.mode3d, clickToZoom: inFeed(el), bare: !!el.closest('.story') }))
      .then(a => { if (!a) return null; if (live.get(el) !== v) { a.dispose(); return null; } el.classList.add('live'); if (!el.closest('.story')) el.querySelector('.square').innerHTML = `1 square = ${len(a.square)}<span class="hint">${inFeed(el) ? 'Click the model, then scroll to zoom' : 'Scroll to zoom'}</span>`; return a; })
      .catch(e => { console.warn(e); el.querySelector('.square').textContent = 'The 3D view could not start here.'; return null; });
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
  function scrolled() { tick = 0; dock(); const f = $('.feed'); if (f && data.models.length > 1) while (f.getBoundingClientRect().bottom < innerHeight * 3) more(f); }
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
      return `<figure class="fig"${n > 1 ? ` data-n="${n}"` : ''}><div class="reel">${ims.map((x, i) => `<img src="${esc(x.getAttribute('src'))}" alt="${esc(x.alt)}" loading="lazy" class="${i ? '' : 'on'} ${esc(x.title)}">`).join('')}</div><figcaption><span>${esc(ims[0].alt)}</span>${n > 1 ? `<button type="button" title="Play again" aria-label="Play again: ${esc(ims.map(x => x.alt).join(', '))}">${icon('reset')}</button>` : ''}</figcaption></figure>`; };
    const doc = document.createElement('template'); doc.innerHTML = m.html;
    // A list item with pictures becomes a row: words on one side, the picture on the other.
    doc.content.querySelectorAll('ol,ul').forEach(list => {
      if (!list.querySelector('li img')) return;
      const rows = document.createElement('div'); rows.className = 'steps';
      rows.innerHTML = [...list.children].map((li, i) => {
        const ims = [...li.querySelectorAll('img')]; ims.forEach(x => x.remove());
        const b = li.querySelector('strong'), t = b && b.parentElement.firstElementChild === b ? b.textContent.replace(/[.:]$/, '') : ''; if (t) b.remove();
        return `<div class="step"><div class="words">${t ? `<h3>${list.matches('ol') ? `<span class="n">${i + 1}</span>` : ''}${esc(t)}</h3>` : ''}<p>${li.innerHTML.trim()}</p></div>${ims.length ? fig(ims) : ''}</div>`;
      }).join('');
      list.replaceWith(rows);
    });
    const card = (t, v, s = '') => v ? `<li class="card"><small>${t}</small><b>${v}</b>${s ? `<span>${s}</span>` : ''}</li>` : '', cards = (list, cls = '') => list.some(Boolean) ? `<ul class="cards ${cls}">${list.join('')}</ul>` : '';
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
    return `<div class="story"><div class="hero">${stage(m, true)}</div><div class="cols2"><div class="tale">
      <header><a class="back" href="#/models">All models</a><h1>${esc(m.title)}</h1><p class="meta">${esc([info(m), m.minutes && `${m.minutes} minutes`].filter(Boolean).join(', '))}</p>${m.about ? `<p class="lead">${esc(m.about)}</p>` : ''}</header>
      ${m.text ? `<article class="told">${doc.innerHTML}</article>` : ''}
      ${sec('The model in numbers', facts)}
      ${sec('Textures and UVs', d && cards([...d.textures.map(t => pic(t.file, `Texture ${t.name}`, t.use.join(', '), '')), d.uv?.file && pic(d.uv.file, 'UV layout', 'UV layout', 'Every face laid flat')], 'four'))}
      ${sec('Tools and shortcuts', (m.tools ? `<p>${esc(m.tools)}</p>` : '') + cards(us.map(u => `<li class="card key-card">${u.href ? `<a href="${u.href}">` : '<div>'}<span class="combo">${K.kbd(u.k)}</span><span>${esc(u.a || '')}</span>${u.href ? '</a>' : '</div>'}</li>`)))}
      ${sec('Notes', cards(ns.map(n => `<li class="card"><a href="#/notes/${n.slug}"><b>${esc(n.title)}</b><span>${esc(n.summary)}</span></a></li>`)))}
      ${sec('Reference drawings', m.refs?.length && cards(m.refs.map((src, i) => pic(src, `Reference picture ${i + 1}`)), 'four'))}
    </div><div class="slot" aria-hidden="true"></div></div></div>`;
  }

  // The model starts large and shrinks into its place at the side while the page scrolls.
  // On a phone it pops up small in the corner once the large one is out of sight.
  const calm = matchMedia('(prefers-reduced-motion:reduce)');
  function dock() {
    const hero = $('.hero'), v = hero?.firstElementChild; if (!v || document.fullscreenElement || v.matches('.full')) return;
    const from = hero.getBoundingClientRect(), slot = $('.slot').getBoundingClientRect(), small = !slot.width, W = document.documentElement.clientWidth, snap = small || calm.matches;
    const p = Math.max(0, Math.min(1, scrollY / (from.height * (small ? .95 : .8)))), was = v.classList.contains('docked'), on = p === 1;
    if (!p || (snap && !on)) { v.removeAttribute('style'); v.classList.remove('docked', 'moving'); return; }
    const to = small ? { x: W - 108, y: innerHeight - 108, w: 96, h: 96 } : { x: slot.left, y: parseFloat(getComputedStyle($('.slot')).top), w: slot.width, h: slot.height };
    // Sideways first, so the model clears the words before they reach it.
    const mix = (a, b, k) => a + (b - a) * k, side = 1 - (1 - p) ** 2.4, x = mix(from.left, to.x, side), right = mix(from.right, to.x + to.w, p);
    Object.assign(v.style, { position: 'fixed', left: `${x}px`, top: `${mix(from.top, to.y, side)}px`, width: `${right - x}px`, height: `${mix(from.height, to.h, side)}px`, borderRadius: `${14 * p}px` });
    v.classList.add('moving'); v.classList.toggle('docked', on);
    if (small && !was && on && !calm.matches) v.animate([{ transform: 'translateY(40px) scale(.6)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 380, easing: 'cubic-bezier(.2,1.3,.4,1)' });
  }

  // Rows and cards slide in as they come into view. Pictures with several stages then play once.
  let comers; const plays = new WeakMap();
  function play(f, wait = 0) {
    const im = [...f.querySelectorAll('img')], cap = f.querySelector('figcaption span'), step = im.length < 3 ? 1300 : 720, ts = [];
    im.forEach(x => { x.loading = 'eager'; }); (plays.get(f) || []).forEach(clearTimeout); plays.set(f, ts);
    const show = n => im.forEach((x, i) => { x.classList.toggle('on', i === n); x.classList.toggle('under', i === n - 1 && !x.matches('.drawing')); }), at = n => { show(n); cap.textContent = im[n].alt; };
    at(0); im.slice(1).forEach((x, i) => { ts.push(setTimeout(() => at(i + 1), wait + step * (i + .7))); ts.push(setTimeout(() => im[i].classList.remove('under'), wait + step * (i + .7) + 360)); });
  }
  function reveal() {
    const els = main.querySelectorAll('.step,.card,.told>h2,.part>h2'), figs = main.querySelectorAll('.fig[data-n]');
    if (calm.matches) { figs.forEach(f => { const im = [...f.querySelectorAll('img')]; im.forEach((x, i) => x.classList.toggle('on', i === im.length - 1)); f.querySelector('figcaption span').textContent = im.at(-1).alt; }); return; }
    els.forEach(x => x.classList.add('wait'));
    comers = new IntersectionObserver(es => es.filter(e => e.isIntersecting).forEach((e, i) => {
      const x = e.target; comers.unobserve(x);
      if (x.matches('.fig')) return play(x, 350);
      x.style.transitionDelay = `${Math.min(i, 5) * 60}ms`; x.classList.remove('wait'); setTimeout(() => { x.style.transitionDelay = ''; }, 1000);
    }), { rootMargin: '0px 0px -12%' });
    els.forEach(x => comers.observe(x)); figs.forEach(x => comers.observe(x));
  }

  // Router
  function render() {
    const hash = location.hash.replace(/^#\/?/, '');
    let parts; try { parts = hash.split('/').filter(Boolean).map(decodeURIComponent); } catch { parts = ['?']; }
    const [page = 'home', a, ...more] = parts, b = more.join('/');
    K.unmount(); rest(); comers?.disconnect();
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
      main.classList.add('p-story'); watch(main.querySelectorAll('[data-view]')); reveal();
      const y = history.state?.y; if (y) scrollTo({ top: y, behavior: 'instant' }); dock(); if (y) return true;
    }
    if (page === 'notes' && a) toc();
    if (page === 'cheatsheet') { spy(); if (a) { const id = [a, b].filter(Boolean).join('/'), r = [...main.querySelectorAll('[data-group] .row')].find(x => x.dataset.row === id); if (r) { r.scrollIntoView({ block: 'center' }); r.classList.add('flash'); return true; } } }
  }
  function go() { if (!render()) scrollTo({ top: 0, behavior: 'instant' }); main.focus({ preventScroll: true }); }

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
  for (const d of document.querySelectorAll('dialog')) d.addEventListener('click', e => { if (e.target === d) d.close(); });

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
    else el.classList.toggle('full');
  }
  const actions = { find: openFind, theme, help: () => $('#help').showModal() };
  const single = $('#single'); single.checked = store.get('single', true);
  single.addEventListener('change', () => store.set('single', single.checked));

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 'k') { e.preventDefault(); return openFind(); }
    if (document.querySelector('dialog[open]') || e.target.closest?.('input,select,textarea')) return;
    if (K.active() && K.keydown(e)) return;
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
    if (on('.fig[data-n]')) play(on('.fig'));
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
