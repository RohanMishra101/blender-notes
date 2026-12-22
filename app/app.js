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
  const empty = (t, p) => `<div class="empty"><p><b>${t}</b></p><p>${p}</p></div>`;

  // Cheat sheet entries, each with a stable id used for links and pins.
  const groups = data.sheets.flatMap(s => s.groups).map(g => ({ ...g, id: slug(g.title), items: g.items.map(i => ({ ...i, id: slug(g.title) + '~' + i.k })) }));
  const entries = groups.flatMap(g => g.items.map(i => ({ ...i, g })));
  const pins = () => store.get('pins', []).filter(id => entries.some(e => e.id === id));
  const row = (i, g) => {
    const on = pins().includes(i.id);
    return `<li class="row" data-row="${esc(i.id)}"><span class="k">${g.keys ? K.kbd(i.k) : esc(i.k)}</span><span class="a">${esc(i.a)}</span><button type="button" class="pin" data-pin="${esc(i.id)}" aria-pressed="${on}" aria-label="Pin ${esc(i.k)} to Home">${icon('pin')}</button></li>`;
  };

  // Phases: an item counts as finished when a model folder has the same name.
  const phases = data.phases.map(p => {
    const items = p.items.map(([id, name, about]) => ({ id, name, about, model: data.models.find(m => m.slug === id) }));
    return { ...p, items, done: items.filter(i => i.model).length };
  });
  const now = phases.find(p => p.done < p.items.length) || phases.at(-1);

  const noteList = notes => `<ul class="list">${notes.map(n => `<li><a href="#/notes/${n.slug}"><b>${esc(n.title)}</b><span>${esc(n.summary)}</span><small>${esc(info(n))}</small></a></li>`).join('')}</ul>`;
  const grid = models => `<ul class="grid">${models.map(m => `<li><a href="#/models/${m.slug}">${m.image ? `<img src="${esc(m.image)}" alt="" loading="lazy">` : `<span class="noimg">${icon('models')}</span>`}<span class="cap2"><b>${esc(m.title)}</b><small>${esc([m.tris && m.tris + ' triangles', m.minutes && m.minutes + ' min'].filter(Boolean).join(', ') || info(m))}</small></span></a></li>`).join('')}</ul>`;

  function home() {
    const prog = K.progress(), known = prog.reduce((a, p) => a + p.known, 0), total = prog.reduce((a, p) => a + p.total, 0);
    const props = phases.reduce((a, p) => a + p.done, 0), all = phases.reduce((a, p) => a + p.items.length, 0);
    const nextUp = now?.items.find(i => !i.model), mine = pins();
    const stat = (href, n, of, label) => `<a href="${href}"><b>${n}${of ? `<i>/${of}</i>` : ''}</b><span>${label}</span></a>`;
    return `
      <section class="hero"><canvas id="land" aria-hidden="true"></canvas>
        <div class="hero-text"><h1>Learning stylized low poly, one prop at a time</h1>
        <p>My notes, finished models and Blender shortcuts.</p></div></section>
      <div class="stats">${stat('#/models', props, all, 'models finished')}${stat('#/notes', data.notes.length, 0, data.notes.length === 1 ? 'note written' : 'notes written')}${stat('#/practice/edit', known, total, 'shortcuts learned')}${stat('#/cheatsheet', entries.length, 0, 'cheat sheet entries')}</div>
      <div class="two">
        <section><h2>Where I am</h2>${now ? `<div class="now"><p class="meta">Phase ${now.n} of ${phases.length}</p><h3>${esc(now.title)}</h3><p>${esc(now.about)}</p>
          <progress max="${now.items.length}" value="${now.done}" aria-label="Phase progress"></progress><p class="meta">${now.done} of ${now.items.length} done${nextUp ? `. Next: <b>${esc(nextUp.name)}</b>${nextUp.about ? ` (${esc(nextUp.about.toLowerCase())})` : ''}` : ''}</p></div>` : ''}</section>
        <section><h2>Pinned</h2>${mine.length ? `<ul class="rows">${mine.map(id => { const e = entries.find(x => x.id === id); return row(e, e.g); }).join('')}</ul>` : empty('Nothing pinned yet', 'Press the star beside any <a href="#/cheatsheet">cheat sheet</a> entry to keep it here on this device.')}</section>
      </div>
      <div class="two">
        <section><div class="h-row"><h2>Latest notes</h2><a href="#/notes">All notes</a></div>${data.notes.length ? noteList(data.notes.slice(0, 4)) : empty('No notes yet', 'The first note will appear here.')}</section>
        <section><div class="h-row"><h2>Latest models</h2><a href="#/models">All models</a></div>${data.models.length ? grid(data.models.slice(0, 2)) : empty('No models yet', nextUp ? `The first one will be: ${esc(nextUp.name.toLowerCase())}.` : '')}</section>
      </div>
      <section><h2>All phases</h2><div class="phases">${phases.map(p => `<details ${p === now ? 'open' : ''}><summary><span class="num">${p.n}</span><span class="pt"><b>${esc(p.title)}</b><small>${esc(p.about)}</small></span><span class="count">${p.done}/${p.items.length}</span></summary>
        <ul class="chips">${p.items.map(i => i.model ? `<li class="done"><a href="#/models/${i.id}">${esc(i.name)}<span class="sr"> (finished)</span></a></li>` : `<li>${esc(i.name)}</li>`).join('')}</ul></details>`).join('')}</div></section>`;
  }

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

  const sheet = () => `<div class="page-head"><h1>Cheat sheet</h1><a class="btn" href="#/keyboard">Open the keyboard</a></div>
    <div class="sheet-tools"><label class="field"><span>Filter this page</span><input type="search" data-sheet-q placeholder="bevel, normals, Ctrl+B"></label>
    <label class="field jump"><span>Section</span><select data-sheet-jump>${groups.map(g => `<option value="${g.id}">${esc(g.title)}</option>`).join('')}</select></label></div>
    <div class="sheet"><nav class="side" aria-label="Sections">${groups.map(g => `<button type="button" data-jump="${g.id}">${esc(g.title)}</button>`).join('')}</nav>
    <div class="sheet-body">${groups.map(g => `<section id="s-${g.id}" data-group><h2>${esc(g.title)}</h2><ul class="rows${g.keys ? ' keys-rows' : ''}">${g.items.map(i => row(i, g)).join('')}</ul></section>`).join('')}<div data-none hidden>${empty('Nothing matches', 'Try a shorter word, or press / to search the whole site.')}</div></div></div>`;
  function filterSheet() {
    const ws = words($('[data-sheet-q]').value); let any = false;
    document.querySelectorAll('[data-group]').forEach(s => {
      let n = 0;
      s.querySelectorAll('.row').forEach(r => { const t = (r.dataset.row.split('~')[1] + ' ' + r.querySelector('.a').textContent).toLowerCase(); r.hidden = !ws.every(w => t.includes(w)); n += !r.hidden; });
      s.hidden = !n; any ||= n > 0;
    });
    $('[data-none]').hidden = any;
  }

  function models() {
    const by = phases.map(p => ({ p, list: data.models.filter(m => +m.phase === p.n) })).filter(x => x.list.length), rest = data.models.filter(m => !phases.some(p => +m.phase === p.n));
    const nextUp = now?.items.find(i => !i.model);
    return `<div class="page-head"><h1>Models</h1></div>${data.models.length ? by.map(x => `<h2>Phase ${x.p.n}: ${esc(x.p.title)}</h2>${grid(x.list)}`).join('') + (rest.length ? `<h2>Other</h2>${grid(rest)}` : '') : empty('No models yet', `Finished props appear here with a picture and a 3D view you can turn.${nextUp ? ` Next up: ${esc(nextUp.name.toLowerCase())}.` : ''}`)}`;
  }
  function model(m) {
    const facts = [['Time', m.minutes && `${m.minutes} min`], ['Triangles', m.tris], ['Score', m.score && `${m.score} / 10`], ['Phase', m.phase], ['Finished', day(m.date)]].filter(f => f[1]);
    let view = m.image ? `<img class="stage" src="${esc(m.image)}" alt="${esc(m.title)}">` : '';
    if (m.model && location.protocol !== 'file:') {
      if (!$('#mv')) { const s = document.createElement('script'); s.type = 'module'; s.id = 'mv'; s.src = 'vendor/model-viewer.min.js'; document.head.append(s); }
      view = `<model-viewer class="stage" src="${esc(m.model)}" ${m.image ? `poster="${esc(m.image)}"` : ''} alt="3D model: ${esc(m.title)}" camera-controls touch-action="pan-y" shadow-intensity="0.8"></model-viewer>
        <div class="view-tools"><button type="button" class="btn" data-spin aria-pressed="false">Turn slowly</button><button type="button" class="btn" data-reset>Reset view</button><span class="meta">Drag to turn, scroll or pinch to zoom.</span></div>`;
    } else if (m.model) view += '<p class="meta">Open the site with open-notes.cmd to turn this model in 3D.</p>';
    return `<a class="back" href="#/models">All models</a><h1>${esc(m.title)}</h1>${view}${facts.length ? `<dl class="facts">${facts.map(f => `<div><dt>${f[0]}</dt><dd>${esc(f[1])}</dd></div>`).join('')}</dl>` : ''}<article class="prose">${m.html}</article>`;
  }

  // Router
  function render() {
    const hash = location.hash.replace(/^#\/?/, '');
    let parts; try { parts = hash.split('/').filter(Boolean).map(decodeURIComponent); } catch { parts = ['?']; }
    const [page = 'home', a, ...more] = parts, b = more.join('/');
    K.unmount();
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
    if (page === 'home') landscape();
    if (page === 'notes' && a) toc();
    if (page === 'cheatsheet') { spy(); if (a) { const id = [a, b].filter(Boolean).join('/'), r = [...main.querySelectorAll('.row')].find(x => x.dataset.row === id); if (r) { r.scrollIntoView({ block: 'center' }); r.classList.add('flash'); return true; } } }
  }
  function go() { if (!render()) scrollTo(0, 0); main.focus({ preventScroll: true }); }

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

  // Home banner: a small low-poly hill. Each facet is shaded by its normal; the pointer moves the light.
  function landscape() {
    const c = $('#land'), g = c.getContext('2d');
    const rnd = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
    const NX = 26, NY = 9;
    const pt = (i, j) => { const u = i / NX, v = j / NY; const hill = Math.exp(-((u - .8) ** 2) / .022) * 1.05 + Math.exp(-((u - .6) ** 2) / .012) * .42 + Math.exp(-((u - .97) ** 2) / .008) * .5;
      return [u + (rnd(i, j) - .5) * .026, v, hill * (1 - v) ** .8 * (.72 + rnd(j, i) * .5) + rnd(i + 9, j) * .05]; };
    let light = [-.55, -.35, .75];
    const mix = (a, b, t) => a.map((x, k) => Math.round(x + (b[k] - x) * t));
    function draw() {
      if (!c.isConnected) return;
      const w = c.clientWidth, h = c.clientHeight, d = Math.min(devicePixelRatio || 1, 2);
      if (c.width !== Math.round(w * d)) { c.width = w * d; c.height = h * d; }
      g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h);
      const dark = getComputedStyle(document.documentElement).getPropertyValue('--dark').trim() === '1';
      const lo = dark ? [38, 45, 60] : [120, 136, 160], mid = dark ? [96, 92, 108] : [190, 180, 176], hi = dark ? [255, 170, 92] : [255, 186, 112];
      const P = p => [p[0] * w * 1.06 - w * .03, h * (.74 + p[1] * .32) - p[2] * h * (w < 640 ? .27 : .56)];
      const face = (a, b, e) => {
        const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [e[0] - a[0], e[1] - a[1], e[2] - a[2]].map((x, k) => k === 0 ? x * 2.2 : x); u[0] *= 2.2;
        let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...n) || 1; if (n[2] < 0) n = n.map(x => -x);
        const s = Math.max(0, Math.min(1, (n[0] * light[0] + n[1] * light[1] + n[2] * light[2]) / l * .85 + .12));
        const col = `rgb(${(s < .5 ? mix(lo, mid, s * 2) : mix(mid, hi, s * 2 - 1)).join()})`;
        g.fillStyle = g.strokeStyle = col; g.lineWidth = .7; g.beginPath(); [a, b, e].forEach((p, k) => g[k ? 'lineTo' : 'moveTo'](...P(p))); g.closePath(); g.fill(); g.stroke();
      };
      for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
        const a = pt(i, j), b = pt(i + 1, j), e = pt(i, j + 1), f = pt(i + 1, j + 1);
        if ((i + j) % 2) { face(a, b, e); face(b, f, e); } else { face(a, b, f); face(a, f, e); }
      }
    }
    let raf;
    c.parentElement.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; const r = c.getBoundingClientRect(); light = [(e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 1.2 - 1, .7]; const l = Math.hypot(...light); light = light.map(x => x / l); cancelAnimationFrame(raf); raf = requestAnimationFrame(draw); });
    landscape.draw = draw; draw();
  }
  addEventListener('resize', () => landscape.draw?.());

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
  function choose(i) { const r = results[i]; if (!r) return; find.close(); location.hash === r.href ? go() : location.hash = r.href; }
  function openFind() { if (find.open) return; $('#help').close(); q.value = ''; search(); find.showModal(); q.focus(); }
  q.addEventListener('input', search);
  q.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); move(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); } else if (e.key === 'Enter') { e.preventDefault(); choose(at); } });
  hits.addEventListener('click', e => { const l = e.target.closest('[data-i]'); if (l) choose(+l.dataset.i); });
  for (const d of document.querySelectorAll('dialog')) d.addEventListener('click', e => { if (e.target === d) d.close(); });

  function theme() {
    const root = document.documentElement, cur = root.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
    root.dataset.theme = cur === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
    landscape.draw?.();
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
    if (to) { e.preventDefault(); location.hash === to ? go() : location.hash = to; }
    else if (e.key === '/') { e.preventDefault(); openFind(); }
    else if (e.key === '?') actions.help();
    else if (e.key.toLowerCase() === 't') theme();
  });
  document.addEventListener('click', e => {
    const t = e.target, on = s => t.closest(s);
    if (on('[data-do]')) actions[on('[data-do]').dataset.do]();
    else if (on('[data-pin]')) {
      const b = on('[data-pin]'), id = b.dataset.pin, p = pins(), was = p.includes(id);
      store.set('pins', was ? p.filter(x => x !== id) : [...p, id]);
      if (main.classList.contains('p-home')) { const y = scrollY; render(); scrollTo(0, y); main.focus({ preventScroll: true }); } else b.setAttribute('aria-pressed', !was);
    } else if (on('[data-jump]')) $('#s-' + on('[data-jump]').dataset.jump).scrollIntoView();
    else if (on('[data-h]')) main.querySelectorAll('.prose h2')[on('[data-h]').dataset.h].scrollIntoView();
    else if (on('[data-spin]')) { const v = $('model-viewer'), s = v.toggleAttribute('auto-rotate'); on('[data-spin]').setAttribute('aria-pressed', s); }
    else if (on('[data-reset]')) { const v = $('model-viewer'); v.resetTurntableRotation?.(); v.cameraOrbit = 'auto auto auto'; v.fieldOfView = 'auto'; v.jumpCameraToGoal?.(); }
    else { const a = on('a[href^="#/"]'); if (a && a.getAttribute('href') === (location.hash || '#/')) go(); }
  });
  main.addEventListener('input', e => { if (e.target.matches('[data-sheet-q]')) filterSheet(); if (e.target.matches('[data-notes-q],[data-notes-phase],[data-notes-tag]')) filterNotes(); if (e.target.matches('[data-sheet-jump]')) $('#s-' + e.target.value).scrollIntoView(); });
  $('.skip').addEventListener('click', e => { e.preventDefault(); main.focus(); });
  addEventListener('hashchange', go);
  render();

  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js');
})();
