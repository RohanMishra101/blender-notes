(() => {
  const data = window.SITE || { notes: [], sheets: [], models: [] };
  const main = document.getElementById('main');
  const q = document.getElementById('q');
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const words = () => q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const hit = (text, ws) => { const t = text.toLowerCase(); return ws.every(w => t.includes(w)); };
  const mark = (s, ws) => {
    if (!ws.length) return esc(s);
    const re = new RegExp('(' + ws.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
    return String(s).split(re).map((p, i) => i % 2 ? `<mark>${esc(p)}</mark>` : esc(p)).join('');
  };
  const info = n => [n.phase && `Phase ${n.phase}`, n.date].filter(Boolean).join(', ');

  const noteList = (notes, ws = []) => `<ul class="list">${notes.map(n =>
    `<li><a href="#/notes/${n.slug}"><b>${mark(n.title, ws)}</b><span>${esc([info(n), n.summary].filter(Boolean).join('. '))}</span></a></li>`).join('')}</ul>`;
  const modelGrid = (models, ws = []) => `<ul class="grid">${models.map(m =>
    `<li><a href="#/models/${m.slug}">${m.image ? `<img src="${esc(m.image)}" alt="" loading="lazy">` : '<span class="noimg"></span>'}<div><b>${mark(m.title, ws)}</b><p class="meta">${esc(info(m))}</p></div></a></li>`).join('')}</ul>`;
  const rows = (items, keys, ws = []) => `<dl class="sheet">${items.map(([a, b]) =>
    `<div><dt>${keys ? `<kbd>${mark(a, ws)}</kbd>` : mark(a, ws)}</dt><dd>${mark(b, ws)}</dd></div>`).join('')}</dl>`;
  const empty = (title, how) => `<div class="empty"><p><b>${title}</b></p><p>${how}</p></div>`;

  function home() {
    const latest = data.models.slice(0, 3);
    return `<h1>Notes</h1>${data.notes.length ? noteList(data.notes) : empty('No notes yet', 'Add a file to content/notes.')}` +
      (latest.length ? `<h2>Latest models</h2>${modelGrid(latest)}` : '');
  }
  const note = n => `<a class="back" href="#/notes">All notes</a><article class="prose"><p class="meta">${esc(info(n))}</p><h1>${esc(n.title)}</h1>${n.html}</article>`;
  function sheet() {
    const all = data.sheets.flatMap(s => s.groups);
    return `<h1>Cheat sheet</h1><div class="jump" role="group" aria-label="Jump to a section">${all.map((g, i) => `<button type="button" data-jump="g${i}">${esc(g.title)}</button>`).join('')}</div>` +
      all.map((g, i) => `<section id="g${i}"><h2>${esc(g.title)}</h2>${rows(g.items, g.keys)}</section>`).join('');
  }
  const models = () => `<h1>Models</h1>${data.models.length ? modelGrid(data.models) : empty('No models yet', 'Your finished props will appear here with an image and a 3D view you can turn.')}`;
  function model(m) {
    const facts = [['Time', m.minutes && `${m.minutes} min`], ['Triangles', m.tris], ['Score', m.score && `${m.score}/10`]].filter(f => f[1]);
    const still = m.image ? `<img class="still" src="${esc(m.image)}" alt="${esc(m.title)}">` : '';
    let view = still;
    if (m.model && location.protocol !== 'file:') {
      if (!customElements.get('model-viewer') && !document.getElementById('mv')) {
        const s = document.createElement('script'); s.type = 'module'; s.id = 'mv'; s.src = 'vendor/model-viewer.min.js'; document.head.append(s);
      }
      view = `<model-viewer src="${esc(m.model)}" ${m.image ? `poster="${esc(m.image)}"` : ''} alt="3D model: ${esc(m.title)}" camera-controls touch-action="pan-y" shadow-intensity="0.8"></model-viewer><p class="meta">Drag to turn, scroll or pinch to zoom.</p>`;
    } else if (m.model) view += '<p class="meta">Open the site with open-notes.cmd to turn this model in 3D.</p>';
    return `<a class="back" href="#/models">All models</a><h1>${esc(m.title)}</h1><p class="meta">${esc(info(m))}</p>${view}` +
      (facts.length ? `<dl class="facts">${facts.map(f => `<div><dt>${f[0]}</dt><dd>${esc(f[1])}</dd></div>`).join('')}</dl>` : '') +
      `<article class="prose">${m.html}</article>`;
  }
  function results(ws) {
    const n = data.notes.filter(x => hit([x.title, x.tags, x.text].join(' '), ws));
    const m = data.models.filter(x => hit([x.title, x.tags, x.text].join(' '), ws));
    const g = data.sheets.flatMap(s => s.groups).map(x => ({ ...x, items: x.items.filter(i => hit(i.join(' '), ws)) })).filter(x => x.items.length);
    const count = n.length + m.length + g.reduce((a, x) => a + x.items.length, 0);
    return `<h1>Search</h1><p class="meta" role="status">${count} ${count === 1 ? 'result' : 'results'} for "${esc(q.value.trim())}"</p>` +
      (count ? '' : empty('Nothing found', 'Try a shorter word, or a key such as "Ctrl+B".')) +
      g.map(x => `<h2>${esc(x.title)}</h2>${rows(x.items, x.keys, ws)}`).join('') +
      (n.length ? `<h2>Notes</h2>${noteList(n, ws)}` : '') + (m.length ? `<h2>Models</h2>${modelGrid(m, ws)}` : '');
  }
  const missing = () => `<h1>Page not found</h1><p><a href="#/">Go to your notes</a></p>`;

  function render() {
    const ws = words();
    const [tab = 'notes', slug] = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean).map(decodeURIComponent);
    let html;
    if (ws.length) html = results(ws);
    else if (tab === 'notes') { const n = data.notes.find(x => x.slug === slug); html = slug ? (n ? note(n) : missing()) : home(); }
    else if (tab === 'cheatsheet') html = sheet();
    else if (tab === 'models') { const m = data.models.find(x => x.slug === slug); html = slug ? (m ? model(m) : missing()) : models(); }
    else html = missing();
    main.innerHTML = html;
    document.querySelectorAll('[data-tab]').forEach(a => !ws.length && a.dataset.tab === tab ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    document.title = (main.querySelector('h1')?.textContent || '') + ' | Low Poly Notes';
  }
  function go() { q.value = ''; render(); scrollTo(0, 0); main.focus({ preventScroll: true }); }

  addEventListener('hashchange', () => { if (location.hash === '#main') return main.focus(); go(); });
  q.addEventListener('input', render);
  document.addEventListener('click', e => {
    const j = e.target.closest('[data-jump]');
    if (j) document.getElementById(j.dataset.jump).scrollIntoView();
    const a = e.target.closest('a[href^="#/"]');
    if (a && a.getAttribute('href') === location.hash) go();
  });
  document.addEventListener('keydown', e => {
    if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
    if (e.key === 'Escape' && document.activeElement === q) { q.value = ''; render(); }
  });
  document.getElementById('theme').addEventListener('click', () => {
    const root = document.documentElement;
    const now = root.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
    root.dataset.theme = now === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
  render();
})();
