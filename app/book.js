// The book on a model's page: a cover, two facing pages (one on a phone) and pages that turn.
// Book.mount(host, { color, pattern, plate, items, at, onpage })
// items: { id, title, head, html } is one page. { head, flow: [{ id, title, html }] } is text that fills as many pages as it needs.
window.Book = (() => {
  let book = null;
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  const el = (cls, html = '', tag = 'div') => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; return e; };
  const icon = d => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;

  function mount(host, spec) {
    unmount();
    const off = new AbortController(), on = (t, e, f, o = {}) => t.addEventListener(e, f, { signal: off.signal, ...o });
    host.innerHTML = `<div class="desk"><div class="book"><div class="board l"></div><div class="board r"></div><button type="button" class="edge prev" tabindex="-1" aria-hidden="true"></button><button type="button" class="edge next" tabindex="-1" aria-hidden="true"></button></div></div>
      <nav class="book-bar" aria-label="Book"><a href="#/models">All models</a><div><button type="button" data-turn="-1" aria-label="Previous page">${icon('M15 5l-7 7 7 7')}</button><p aria-live="polite"></p><button type="button" data-turn="1" aria-label="Next page">${icon('M9 5l7 7-7 7')}</button></div><button type="button" data-go="contents">Contents</button></nav>`;
    const $ = s => host.querySelector(s), desk = $('.desk'), box = $('.book'), label = $('.book-bar p'), [boardL, boardR] = host.querySelectorAll('.board'), edges = { '-1': $('.edge.prev'), 1: $('.edge.next') };
    if (spec.color) host.style.setProperty('--cover', spec.color);
    if (spec.pattern) host.style.setProperty('--pattern', `url("${new URL(spec.pattern, document.baseURI)}")`);

    const make = (cls, head, html) => { const e = el('page ' + cls, `<p class="run">${head || ''}</p><div class="body">${html}</div><p class="folio"></p><i class="shade"></i>`, 'section'); e.hidden = true; return e; };
    const fixed = new Map(spec.items.filter(i => !i.flow).map(i => [i, make(i.kind || 'plain', i.head, i.html)]));
    const plate = make('plate', '', `<img src="${spec.plate}" alt="">`);
    let pages = [], two = true, view = 0, W = 0, size = '', leaf = null, raf = 0, timers = [], gone = false;

    // Layout: text is poured into pages of the real size, so nothing is cut off on any screen.
    const ids = e => [...e.querySelectorAll('[data-sec]')];
    function pour(item) {
      const out = []; let body;
      const fresh = () => { const e = make('text', item.head, ''); e.hidden = false; e.classList.add('measure'); box.append(e); body = e.querySelector('.body'); out.push(e); };
      const over = () => body.scrollHeight > body.clientHeight + 1;
      const place = node => {
        body.append(node); if (!over()) return;
        const head = node.previousElementSibling?.matches('h2,h3') ? node.previousElementSibling : null;
        // Short lists stay whole and move on together. Long ones continue on the next page.
        if (node.matches('ul,ol,dl') && node.children.length > (body.firstElementChild === (head || node) ? 1 : 12)) {
          const part = node.cloneNode(false); node.before(part); node.remove();
          while (node.firstChild && !over()) part.append(node.firstChild);
          if (over()) node.prepend(part.lastChild);
          if (node.children.length === 1 && part.children.length > 3) node.prepend(part.lastChild);
          if (part.children.length > 1 || (part.children.length && !head)) { if (node.children.length) { if (node.matches('ol')) node.start = (part.start || 1) + part.children.length; fresh(); place(node); } return; }
          node.prepend(...part.childNodes); part.remove();
        }
        if (body.firstElementChild !== (head || node) && body.children.length) { node.remove(); head?.remove(); fresh(); if (head) body.append(head); place(node); }
        else { if (!node.isConnected) body.append(node); body.classList.add('tall'); }
      };
      fresh();
      for (const s of item.flow) { const t = el('', s.html); t.firstElementChild.dataset.sec = s.id; t.firstElementChild.dataset.title = s.title; [...t.children].forEach(place); }
      out.forEach(e => { e.hidden = true; e.classList.remove('measure'); });
      return out;
    }
    function layout(force) {
      if (document.fullscreenElement || host.querySelector('.view.full')) return;
      const w = desk.clientWidth, h = Math.max(desk.clientHeight, 440), wide = w >= 820 && w > h * 1.15;
      const H = Math.min(h - (wide ? 44 : 12), 940), pw = Math.floor(wide ? Math.min((w - 56) / 2, H * .86) : Math.min(w - 12, H * .86)), now = [pw, H, wide].join();
      if (!w || (now === size && !force)) return;
      const keep = pages.length ? here().id : spec.at;
      stop(); size = now; two = wide; W = pw;
      host.classList.toggle('two', two);
      box.style.cssText = `--pw:${pw}px;--ph:${H}px;--fs:${Math.max(16, Math.min(20.5, pw / 29)).toFixed(2)}px`;
      pages.forEach(p => p.el.remove()); pages = [];
      let last = '';
      for (const item of spec.items) {
        if (!item.flow) { pages.push({ id: item.id, title: item.title, el: fixed.get(item), secs: [item.id] }); last = item.id; continue; }
        let n = 1, title = '';
        for (const e of pour(item)) { const s = ids(e); if (s.length) { last = s[0].dataset.sec; title = s[0].dataset.title; n = 1; } pages.push({ id: s.length ? last : `${last}-${++n}`, title, el: e, secs: s.map(x => x.dataset.sec) }); if (s.length) { last = s.at(-1).dataset.sec; title = s.at(-1).dataset.title; } }
      }
      // An open book always shows two pages, so an uneven count gets one more picture.
      if (two && pages.length % 2 === 0) pages.splice(-1, 0, { id: 'picture', title: '', el: plate, secs: [] });
      pages.forEach((p, i) => { p.el.classList.toggle('left', two && i % 2 === 1); p.el.classList.toggle('right', !two || i % 2 === 0); p.el.querySelector('.folio').textContent = i || ''; box.append(p.el); });
      box.querySelectorAll('[data-to]').forEach(b => { b.textContent = pages.findIndex(p => p.secs.includes(b.dataset.to)); });
      // The contents list gets a little smaller before it needs to scroll.
      const list = pages.find(p => p.id === 'contents')?.el;
      if (list) { list.hidden = false; const b = list.querySelector('.body'); b.classList.remove('tall'); for (let k = 100; k >= 86; k -= 2) { b.style.fontSize = k + '%'; if (b.scrollHeight <= b.clientHeight + 1) break; } b.classList.toggle('tall', b.scrollHeight > b.clientHeight + 1); }
      view = viewOf(find(keep)); show();
    }

    const find = id => Math.max(0, pages.findIndex(p => p.id === id || p.secs.includes(id)));
    const viewOf = i => two ? Math.ceil(i / 2) : i;
    const lastView = () => viewOf(pages.length - 1);
    const sides = v => two ? [pages[2 * v - 1], pages[2 * v]] : [null, pages[v]];
    const shown = v => sides(v).filter(Boolean);
    const here = () => shown(view)[0];
    const reset = p => { p?.el.getAnimations({ subtree: true }).forEach(a => a.id === 'turn' && a.cancel()); };

    function show() {
      const vis = shown(view);
      pages.forEach(p => { p.el.hidden = !vis.includes(p); p.el.classList.remove('top'); });
      box.classList.toggle('closed', !view); box.classList.remove('turning');
      box.style.setProperty('--done', (view / lastView()).toFixed(3));
      edges[-1].hidden = !view; edges[1].hidden = view === lastView();
      $('[data-turn="-1"]').disabled = !view; $('[data-turn="1"]').disabled = view === lastView();
      const nums = vis.map(p => pages.indexOf(p)), names = [...new Set(vis.map(p => p.title).filter(Boolean))];
      label.innerHTML = view ? `<b>${nums.join('–')}</b><span> of ${pages.length - 1}</span><span class="sr">: ${names.map(x => x.replace(/[<&]/g, '')).join(', ')}</span>` : '<span>Open the book</span>';
      // The next pages load now, so they are ready when the page turns.
      for (const v of [view - 1, view, view + 1]) if (v >= 0 && v <= lastView()) shown(v).forEach(p => p.el.querySelectorAll('img').forEach(i => { i.loading = 'eager'; }));
      spec.onpage?.(view ? here().id : '');
      vis.forEach(p => ready(p));
      if (still.matches) return;
      let wait = 260; for (const p of vis) for (const f of p.el.querySelectorAll('.fig[data-n]')) wait += play(f, wait) + 250;
    }

    // Pictures: a step with several pictures plays them once, like stop motion.
    const frame = (f, n) => { const im = [...f.querySelectorAll('img')]; im.forEach((x, i) => { x.classList.toggle('on', i === n); x.classList.remove('under'); }); f.querySelector('figcaption span').textContent = im[n].alt; };
    const ready = p => p.el.querySelectorAll('.fig[data-n]').forEach(f => frame(f, still.matches ? +f.dataset.n - 1 : 0));
    function play(f, wait = 0) {
      const im = [...f.querySelectorAll('img')], step = im.length < 3 ? 1300 : 720, later = (t, fn) => { const id = setTimeout(fn, t); timers.push(id); (f.timers ||= []).push(id); };
      (f.timers || []).forEach(clearTimeout); f.timers = []; frame(f, 0);
      im.slice(1).forEach((x, i) => later(wait + step * (i + 1) - step * .4, () => { im[i].classList.remove('on'); if (!x.matches('.drawing')) im[i].classList.add('under'); x.classList.add('on'); f.querySelector('figcaption span').textContent = x.alt; later(380, () => im[i].classList.remove('under')); }));
      return step * (im.length - 1);
    }

    // Turning: one leaf swings around the spine. begin() sets it up, progress() moves it, end() lands it.
    function begin(to) {
      to = Math.max(0, Math.min(lastView(), to)); if (to === view) return false;
      timers.forEach(clearTimeout); timers = [];
      const dir = to > view ? 1 : -1, [fl, fr] = sides(view), [tl, tr] = sides(to), anims = [];
      const add = (e, frames) => { if (!e) return; const a = e.animate(frames, { duration: 1000, fill: 'both' }); a.id = 'turn'; a.pause(); anims.push(a); };
      const swing = (p, a, b) => { if (!p) return; p.el.hidden = false; p.el.classList.add('top'); add(p.el, [{ transform: `rotateY(${a}deg)` }, { transform: `rotateY(${b}deg)` }]); add(p.el.querySelector('.shade'), a ? [{ opacity: .55 }, { opacity: .45, offset: .5 }, { opacity: 0 }] : [{ opacity: 0 }, { opacity: .45, offset: .5 }, { opacity: .55 }]); };
      const under = p => { if (!p) return; p.el.hidden = false; add(p.el.querySelector('.shade'), [{ opacity: .28 }, { opacity: 0 }]); };
      box.classList.add('turning');
      shown(to).forEach(ready);
      if (two) {
        if (dir > 0) { swing(fr, 0, -180); swing(tl, 180, 0); under(tr); } else { swing(fl, 0, 180); swing(tr, -180, 0); under(tl); }
        // The front board and the cover are one piece, and a closed book sits in the middle.
        if (!view || !to) { const open = [{ transform: 'rotateY(180deg)' }, { transform: 'none' }], mid = [{ translate: `${-W / 2}px` }, { translate: '0px' }]; if (!to) { open.reverse(); mid.reverse(); } boardL.style.visibility = 'visible'; add(boardL, open); add(box, mid); }
      } else if (dir > 0) { swing(fr, 0, -180); under(tr); } else swing(tr, -180, 0);
      leaf = { to, dir, anims, p: 0 };
      return true;
    }
    const progress = p => { leaf.p = p; for (const a of leaf.anims) a.currentTime = p * 1000; };
    function end(done) {
      cancelAnimationFrame(raf); if (!leaf) return;
      const { to, anims } = leaf; leaf = null; anims.forEach(a => a.cancel()); boardL.style.visibility = '';
      if (done) view = to;
      if (done) { show(); if (document.activeElement === document.body) host.closest('main')?.focus({ preventScroll: true }); }
      else { const vis = shown(view); pages.forEach(p => { p.el.hidden = !vis.includes(p); p.el.classList.remove('top'); }); box.classList.remove('turning'); }
    }
    function drive(goal, ms, then) {
      cancelAnimationFrame(raf); const from = leaf.p, t0 = performance.now(), ease = from ? t => 1 - (1 - t) ** 3 : t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2;
      const tick = t => { const k = Math.max(0, Math.min(1, (t - t0) / ms)); progress(from + (goal - from) * ease(k)); if (k < 1) raf = requestAnimationFrame(tick); else then?.(); };
      raf = requestAnimationFrame(tick);
    }
    const land = done => { if (leaf) drive(done ? 1 : 0, 180 + 560 * Math.abs((done ? 1 : 0) - leaf.p), () => end(done)); };
    const stop = () => { if (leaf) end(leaf.p > .5); timers.forEach(clearTimeout); timers = []; };
    function to(v) {
      if (leaf) { const same = leaf.to === v && leaf.p < .1; if (same) return land(true); end(leaf.p > .1); }
      if (!begin(v)) return;
      if (still.matches) end(true); else drive(1, v && view ? 850 : 1150, () => end(true));
    }
    const by = d => to((leaf && leaf.p > .1 ? leaf.to : view) + d);
    const go = id => to(viewOf(find(id)));

    // Hover an outer edge to lift the page, click it to turn, or drag it across.
    let drag = null, justDragged = false;
    for (const d of [-1, 1]) {
      const e = edges[d];
      on(e, 'pointerenter', ev => { if (ev.pointerType === 'mouse' && !leaf && !still.matches && begin(view + d)) drive(.045, 220); });
      on(e, 'pointerleave', () => { if (!drag && leaf && leaf.p < .06) land(false); });
      on(e, 'click', () => { if (!justDragged) by(d); });
    }
    on(box, 'pointerdown', e => {
      justDragged = false; const edge = e.target.closest('.edge');
      if (e.button || drag || (!edge && (e.pointerType === 'mouse' || e.target.closest('.view,.scroll')))) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), on: false };
    });
    on(box, 'pointermove', e => {
      if (drag?.id !== e.pointerId) return;
      const x = e.clientX - drag.x, y = e.clientY - drag.y, d = x < 0 ? 1 : -1;
      if (!drag.on) {
        if (Math.abs(x) < 8 || Math.abs(x) < Math.abs(y)) return;
        if (leaf && leaf.dir !== d || leaf?.p > .06) end(leaf.p > .1);
        if (!leaf && !begin(view + d)) { drag = null; return; }
        cancelAnimationFrame(raf); drag.on = true; drag.dir = d; box.setPointerCapture(e.pointerId);
      }
      drag.v = (x - (drag.last ?? 0)); drag.last = x;
      if (leaf) progress(Math.max(0, Math.min(.98, -x * drag.dir / (W * (two ? 1.9 : 1.1)))));
    });
    for (const t of ['pointerup', 'pointercancel']) on(box, t, e => {
      if (drag?.id !== e.pointerId) return; const d = drag; drag = null;
      if (!d.on || !leaf) return;
      justDragged = true; setTimeout(() => { justDragged = false; }); const quick = performance.now() - d.t < 350 && leaf.p > .05;
      const done = t === 'pointerup' && (leaf.p > .4 || quick || -d.v * d.dir > 9); if (still.matches) end(done); else land(done);
    });

    // One turn for each push of the wheel. A page that can scroll does that first.
    let last = 0, turned = 0, sum = 0, armed = true;
    on(host, 'wheel', e => {
      if (e.defaultPrevented || e.ctrlKey || document.documentElement.scrollHeight > innerHeight + 2) return;
      const now = performance.now(), dy = (Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY) * (e.deltaMode ? 33 : 1), b = e.target.closest?.('.tall');
      if (now - last > 140) { armed = true; sum = 0; } last = now;
      if (b && (dy > 0 ? b.scrollTop + b.clientHeight < b.scrollHeight - 2 : b.scrollTop > 1)) { armed = false; return; }
      sum += dy;
      // A touchpad keeps gliding after the push, so only a new push or a real wheel notch counts again.
      if (Math.abs(sum) < 30 || now - turned < 400 || !(armed || (Math.abs(dy) >= 90 && now - turned > 650))) return;
      armed = false; turned = now; by(Math.sign(sum)); sum = 0;
    }, { passive: true });

    on(host, 'click', e => {
      if (justDragged) { justDragged = false; e.preventDefault(); return; }
      const g = e.target.closest('[data-go]'), t = e.target.closest('[data-turn]'), f = e.target.closest('.fig[data-n]');
      if (g) go(g.dataset.go); else if (t) by(+t.dataset.turn); else if (f) play(f); else if (e.target.closest('.cover')) by(1);
    });

    const sizer = new ResizeObserver(() => { cancelAnimationFrame(sizer.q); sizer.q = requestAnimationFrame(() => { if (!gone) layout(); }); });
    layout(); sizer.observe(desk);
    // Text is measured again once its typeface has arrived.
    if (!document.fonts.check('16px Vollkorn')) document.fonts.load('16px Vollkorn').then(() => { if (!gone) layout(true); }, () => {});

    book = {
      go, by, last: () => to(lastView()), first: () => to(0),
      visible: id => shown(leaf ? leaf.to : view).some(p => p.id === id),
      unmount() { gone = true; off.abort(); sizer.disconnect(); cancelAnimationFrame(raf); timers.forEach(clearTimeout); }
    };
  }
  function unmount() { book?.unmount(); book = null; }
  function key(e) {
    if (!book || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return false;
    if (e.key === ' ' && e.target.closest?.('button,a')) return false;
    const d = { ArrowRight: 1, PageDown: 1, ' ': e.shiftKey ? -1 : 1, ArrowLeft: -1, PageUp: -1 }[e.key];
    if (d) book.by(d); else if (e.key === 'Home') book.first(); else if (e.key === 'End') book.last(); else return false;
    e.preventDefault(); return true;
  }
  return { mount, unmount, key, active: () => !!book, go: id => book?.go(id), visible: id => book?.visible(id) };
})();
