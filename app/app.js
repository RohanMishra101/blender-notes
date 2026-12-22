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
  const still = matchMedia('(prefers-reduced-motion:reduce)');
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

  const ground = m => 'g' + data.models.indexOf(m) % 5;
  const noteList = notes => `<ul class="list">${notes.map(n => `<li><a href="#/notes/${n.slug}"><b>${esc(n.title)}</b><span>${esc(n.summary)}</span><small>${esc(info(n))}</small></a></li>`).join('')}</ul>`;
  const grid = models => `<ul class="grid">${models.map(m => `<li><a href="#/models/${m.slug}">${m.image ? `<img class="${ground(m)}" src="${esc(m.image)}" alt="" loading="lazy">` : `<span class="noimg">${icon('models')}</span>`}<span class="cap2"><b>${esc(m.title)}</b><small>${esc([m.tris && num(m.tris) + ' triangles', m.minutes && m.minutes + ' min'].filter(Boolean).join(', ') || info(m))}</small></span></a></li>`).join('')}</ul>`;

  // Home: the models one after another, newest first. The list starts again before you reach its end.
  const month = d => d ? new Date(d + 'T00:00').toLocaleDateString(undefined, { month: 'long', year: 'numeric' }) : '';
  const show = m => `<article class="show ${m.model ? ground(m) : 'photo'}" data-show="${esc(m.slug)}" aria-label="${esc(m.title)}">
      ${m.image ? `<img src="${esc(m.image)}" alt="" loading="lazy">` : ''}
      <div class="label"><h2><a href="#/models/${m.slug}">${esc(m.title)}</a></h2><p>${[month(m.date), m.tris && `${num(m.tris)} triangles`].filter(Boolean).map(t => `<span>${esc(t)}</span>`).join('')}</p></div></article>`;
  const home = () => `<header class="intro"><h1>Things I have modelled in Blender</h1><p>Newest first. ${can3d() ? 'Drag a model to turn it, or open it for a closer look.' : 'Open one for a closer look.'}</p></header>
      ${data.models.length ? '<div class="feed" role="feed" aria-label="My models"></div>' : empty('No models yet', 'The first one will appear here.')}`;

  const can3d = () => location.protocol !== 'file:';
  function load3d() { if ($('#mv')) return; const s = document.createElement('script'); s.type = 'module'; s.id = 'mv'; s.src = 'vendor/model-viewer.min.js'; document.head.append(s); }
  let near;
  function feed(rounds = 1) {
    const f = $('.feed'); if (!f) return;
    // Only models near the screen are live in 3D. The others are pictures, so a long scroll stays light.
    near = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? wake(e.target) : e.target.querySelector('model-viewer')?.remove() || e.target.classList.remove('live')), { rootMargin: '50% 0px' });
    do more(f); while (--rounds > 0);
    scrolled();
  }
  function more(f) {
    const t = document.createElement('template'); t.innerHTML = data.models.map(show).join('');
    const added = [...t.content.children]; f.append(...added);
    if (can3d() && !navigator.connection?.saveData) added.filter(x => !x.matches('.photo')).forEach(x => near.observe(x));
  }
  function wake(el) {
    if (el.querySelector('model-viewer')) return;
    load3d();
    const m = data.models.find(x => x.slug === el.dataset.show), v = document.createElement('model-viewer');
    for (const [k, x] of Object.entries({ src: m.model, alt: `3D model: ${m.title}`, loading: 'eager', 'camera-controls': '', 'disable-zoom': '', 'disable-pan': '', 'touch-action': 'pan-y', 'interaction-prompt': 'none', 'interpolation-decay': 120, 'environment-image': 'vendor/studio.hdr', 'shadow-intensity': 1, exposure: 1.25, 'camera-orbit': orbit(el, m) })) v.setAttribute(k, x);
    v.innerHTML = '<div slot="progress-bar"></div>';
    v.addEventListener('load', () => requestAnimationFrame(() => requestAnimationFrame(() => v.isConnected && el.classList.add('live'))));
    v.addEventListener('camera-change', e => { if (e.detail.source === 'user-interaction') v.held = true; });
    el.prepend(v);
  }
  // Scrolling turns each model: a third of a turn from the bottom of the screen to the top.
  function orbit(el, m) {
    const r = el.getBoundingClientRect(), p = still.matches ? 0 : Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / innerHeight));
    return `${((+m.turn || 0) + p * 60).toFixed(1)}deg 72deg auto`;
  }
  let tick;
  function scrolled() {
    tick = 0; const f = $('.feed'); if (!f) return;
    if (data.models.length > 2) while (f.getBoundingClientRect().bottom < innerHeight * 3) more(f);
    if (!still.matches) f.querySelectorAll('model-viewer').forEach(v => { if (!v.held) v.setAttribute('camera-orbit', orbit(v.parentElement, data.models.find(m => m.slug === v.parentElement.dataset.show))); });
  }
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
    return `<div class="reader"><article class="prose"><a class="back" href="#/notes">All notes</a><h1>${esc(n.title)}</h1><p class="meta">${esc(info(n))}</p>${n.html}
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
    return `<div class="page-head"><h1>Models</h1></div>${data.models.length ? by.map(x => `<h2>Phase ${x.p.n}: ${esc(x.p.title)}</h2>${grid(x.list)}`).join('') + (rest.length ? `${by.length ? '<h2>Earlier work</h2>' : ''}${grid(rest)}` : '') : empty('No models yet', `Finished props appear here with a picture and a 3D view you can turn.${nextUp ? ` Next up: ${esc(nextUp.name.toLowerCase())}.` : ''}`)}
      <section><h2>What I plan to model</h2>${phaseList()}</section>`;
  }
  function model(m) {
    const facts = [['Time', m.minutes && `${m.minutes} min`], ['Triangles', num(m.tris)], ['Score', m.score && `${m.score} / 10`], ['Phase', m.phase], ['Date', day(m.date)]].filter(f => f[1]);
    let view = m.image ? `<img class="stage ${ground(m)}" src="${esc(m.image)}" alt="${esc(m.title)}">` : '';
    if (m.model && can3d()) {
      load3d();
      view = `<model-viewer class="stage ${ground(m)}" src="${esc(m.model)}" ${m.image ? `poster="${esc(m.image)}"` : ''} alt="3D model: ${esc(m.title)}" camera-controls touch-action="pan-y" environment-image="vendor/studio.hdr" shadow-intensity="1" exposure="1.25" camera-orbit="${+m.turn || 0}deg 72deg auto" data-orbit="${+m.turn || 0}deg 72deg auto"></model-viewer>
        <div class="view-tools"><button type="button" class="btn" data-spin aria-pressed="false">Turn slowly</button><button type="button" class="btn" data-reset>Reset view</button><span class="meta">Drag to turn, scroll or pinch to zoom.</span></div>`;
    } else if (m.model) view += '<p class="meta">Open the site with open-notes.cmd to turn this model in 3D.</p>';
    return `<a class="back" href="#/models">All models</a><h1>${esc(m.title)}</h1>${view}${facts.length ? `<dl class="facts">${facts.map(f => `<div><dt>${f[0]}</dt><dd>${esc(f[1])}</dd></div>`).join('')}</dl>` : ''}<article class="prose">${m.html}</article>`;
  }

  // Router
  function render() {
    const hash = location.hash.replace(/^#\/?/, '');
    let parts; try { parts = hash.split('/').filter(Boolean).map(decodeURIComponent); } catch { parts = ['?']; }
    const [page = 'home', a, ...more] = parts, b = more.join('/');
    K.unmount(); near?.disconnect();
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
    document.title = page === 'home' ? 'Low Poly Notes' : `${main.querySelector('h1')?.textContent} | Low Poly Notes`;
    if (page === 'home') { const back = history.state?.feed; feed(back?.rounds); if (back) { scrollTo({ top: back.y, behavior: 'instant' }); return true; } }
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
    ...data.models.map(m => ({ t: m.title, href: '#/models/' + m.slug, type: 'Model', text: [m.tags, m.text].join(' ') })),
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
  q.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); move(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); } else if (e.key === 'Enter') { e.preventDefault(); choose(at); } });
  hits.addEventListener('click', e => { const l = e.target.closest('[data-i]'); if (l) choose(+l.dataset.i); });
  for (const d of document.querySelectorAll('dialog')) d.addEventListener('click', e => { if (e.target === d) d.close(); });

  function theme() {
    const root = document.documentElement, cur = root.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
    root.dataset.theme = cur === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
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
    else if (e.key === '/') { e.preventDefault(); openFind(); }
    else if (e.key === '?') actions.help();
    else if (e.key.toLowerCase() === 't') theme();
  });
  document.addEventListener('click', e => {
    const t = e.target, on = s => t.closest(s);
    if (on('.feed a')) history.replaceState({ feed: { y: scrollY, rounds: $('.feed').children.length / data.models.length } }, '');
    if (on('[data-do]')) actions[on('[data-do]').dataset.do]();
    else if (on('[data-pin]')) {
      const b = on('[data-pin]'), id = b.dataset.pin, p = pins(), was = p.includes(id);
      store.set('pins', was ? p.filter(x => x !== id) : [...p, id]);
const y = b.getBoundingClientRect().top, box = $('[data-pinned]'), inBox = box.contains(b);
      box.innerHTML = pinned(); main.querySelectorAll('[data-group] [data-pin]').forEach(x => x.dataset.pin === id && x.setAttribute('aria-pressed', !was));
      if (inBox) (box.querySelector('[data-pin]') || $('[data-sheet-q]')).focus(); else scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });
    } else if (on('[data-jump]')) $('#s-' + on('[data-jump]').dataset.jump).scrollIntoView();
    else if (on('[data-h]')) main.querySelectorAll('.prose h2')[on('[data-h]').dataset.h].scrollIntoView();
    else if (on('[data-spin]')) { const v = $('model-viewer'), s = v.toggleAttribute('auto-rotate'); on('[data-spin]').setAttribute('aria-pressed', s); }
    else if (on('[data-reset]')) { const v = $('model-viewer'); v.resetTurntableRotation?.(); v.cameraOrbit = v.dataset.orbit; v.fieldOfView = 'auto'; v.jumpCameraToGoal?.(); }
    else { const a = on('a[href^="#/"]'); if (a && a.getAttribute('href') === (location.hash || '#/')) visit(a.getAttribute('href')); }
  });
  main.addEventListener('input', e => { if (e.target.matches('[data-sheet-q]')) filterSheet(); if (e.target.matches('[data-notes-q],[data-notes-phase],[data-notes-tag]')) filterNotes(); if (e.target.matches('[data-sheet-jump]')) $('#s-' + e.target.value).scrollIntoView(); });
  $('.skip').addEventListener('click', e => { e.preventDefault(); main.focus(); });
  addEventListener('hashchange', go);
  render();

  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js');
})();
