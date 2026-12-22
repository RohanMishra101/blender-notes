// The on-screen Blender keyboard: explore and practice. Data comes from content/cheatsheet/1-shortcuts.md.
window.Keyboard = (() => {
  const groups = (window.SITE?.sheets || []).flatMap(s => s.groups).filter(g => g.items[0]?.t);
  const find = n => groups.find(g => g.title === n)?.items || [];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const MODES = [['object', 'Object', 'Object Mode', true], ['edit', 'Edit', 'Edit Mode', true], ['sculpt', 'Sculpt', 'Sculpt Mode', true], ['uv', 'UV', 'UV Editor', false], ['animation', 'Animation', 'Animation', true]];
  const TYPES = ['Shape', 'Create', 'Transform', 'Select', 'Clean up', 'View', 'Manage'];
  const cls = t => 't-' + t.toLowerCase().replace(/\W/g, '');
  const MODS = ['Ctrl', 'Shift', 'Alt'];

  function parse(k) {
    const m = k.match(/^((?:(?:Ctrl|Shift|Alt)\+)*)(.+)$/);
    const mods = MODS.filter(x => m[1].includes(x + '+'));
    return { mods, base: m[2], id: [...mods, m[2]].join('+') };
  }
  // Later tables win: the mode's own keys replace the general ones, as in Blender.
  const MAPS = {};
  for (const [id, , table, in3d] of MODES) {
    const map = new Map();
    for (const it of [...find('Everywhere'), ...(in3d ? find('3D View') : []), ...find(table)]) { const p = parse(it.k); map.set(p.id, { ...it, ...p }); }
    MAPS[id] = map;
  }

  // [name, event.code, column, width, row, height] in quarter keys.
  const KEYS = [];
  const row = (y, x, list) => { for (const [n, code, w = 4] of list) { if (n) KEYS.push([n, code, x, w, y, 1]); x += w; } };
  const L = s => [...s].map(c => [c, 'Key' + c]);
  row(1, 1, [['Esc', 'Escape'], [null, null], ...[1, 2, 3, 4].map(n => ['F' + n, 'F' + n]), [null, null, 2], ...[5, 6, 7, 8].map(n => ['F' + n, 'F' + n]), [null, null, 2], ...[9, 10, 11, 12].map(n => ['F' + n, 'F' + n])]);
  row(2, 1, [['Backtick', 'Backquote'], ...[...'1234567890'].map(n => [n, 'Digit' + n]), ['-', 'Minus'], ['=', 'Equal'], ['Backspace', 'Backspace', 8]]);
  row(3, 1, [['Tab', 'Tab', 6], ...L('QWERTYUIOP'), ['[', 'BracketLeft'], [']', 'BracketRight'], ['\\', 'Backslash', 6]]);
  row(4, 1, [['Caps', 'CapsLock', 7], ...L('ASDFGHJKL'), [';', 'Semicolon'], ["'", 'Quote'], ['Enter', 'Enter', 9]]);
  row(5, 1, [['Shift', 'ShiftLeft', 9], ...L('ZXCVBNM'), [',', 'Comma'], ['.', 'Period'], ['/', 'Slash'], ['Shift', 'ShiftRight', 11]]);
  row(6, 1, [['Ctrl', 'ControlLeft', 5], ['Win', 'MetaLeft', 5], ['Alt', 'AltLeft', 5], ['Space', 'Space', 25], ['Alt', 'AltRight', 5], ['Win', 'MetaRight', 5], ['Menu', 'ContextMenu', 5], ['Ctrl', 'ControlRight', 5]]);
  row(2, 62, [['Ins', 'Insert'], ['Home', 'Home'], ['PgUp', 'PageUp']]);
  row(3, 62, [['Del', 'Delete'], ['End', 'End'], ['PgDn', 'PageDown']]);
  row(5, 66, [['Up', 'ArrowUp']]);
  row(6, 62, [['Left', 'ArrowLeft'], ['Down', 'ArrowDown'], ['Right', 'ArrowRight']]);
  row(2, 75, [['Num', 'NumLock'], ['Numpad /', 'NumpadDivide'], ['Numpad *', 'NumpadMultiply'], ['Numpad -', 'NumpadSubtract']]);
  [[3, '789'], [4, '456'], [5, '123']].forEach(([y, s]) => row(y, 75, [...s].map(n => ['Numpad ' + n, 'Numpad' + n])));
  row(6, 75, [['Numpad 0', 'Numpad0', 8], ['Numpad .', 'NumpadDecimal']]);
  KEYS.push(['Numpad +', 'NumpadAdd', 87, 4, 3, 2], ['Numpad Enter', 'NumpadEnter', 87, 4, 5, 2]);
  const BY_CODE = Object.fromEntries(KEYS.map(k => [k[1], k[0]]));
  const LEGEND = { Backtick: '`', Up: '↑', Down: '↓', Left: '←', Right: '→', 'Numpad Enter': 'Enter' };
  const legend = n => LEGEND[n] || n.replace('Numpad ', '');
  const onBoard = new Set(KEYS.map(k => k[0]));

  // Practice progress stays in this browser.
  const load = () => { try { return JSON.parse(localStorage.getItem('practice')) || {}; } catch { return {}; } };
  const save = p => { try { localStorage.setItem('practice', JSON.stringify(p)); } catch {} };
  const BLOCKED = /^(Ctrl\+(Shift\+)?[TNW]|Ctrl\+Tab|(.*\+)?Tab|(.*\+)?Numpad .*|F\d+)$/;
  // General keys are practiced once, in Object Mode; other modes ask only for their own.
  const own = Object.fromEntries(MODES.map(([id, , table]) => [id, new Set(find(table).map(i => parse(i.k).id))]));
  const pool = mode => [...MAPS[mode].values()].filter(i => onBoard.has(i.base) && !BLOCKED.test(i.id) && (mode === 'object' || own[mode].has(i.id)));
  const known = (p, mode, i) => (p[mode + ':' + i.id] || 0) >= 2;
  function progress() {
    const p = load();
    return MODES.map(([id, name]) => ({ id, name, known: pool(id).filter(i => known(p, id, i)).length, total: pool(id).length }));
  }

  const touch = matchMedia('(pointer:coarse)').matches;
  let el, st = null;
  const mods = () => MODS.filter(m => st.held.has(m) || st.sticky.has(m));
  const combo = base => [...mods(), base].join('+');
  const kbd = id => { const p = parse(id); return [...p.mods, p.base].map(x => `<kbd>${esc(x.replace('Backtick', '`'))}</kbd>`).join('<span class="plus">+</span>'); };

  function mount(main, mode, want, practice) {
    st = { mode: MAPS[mode] ? mode : 'edit', held: new Set(), sticky: new Set(), listen: true, sel: null, practice, q: null, last: null, tries: 0, right: 0, done: 0, shown: false };
    if (want) { const p = parse(want); st.sel = p.base; p.mods.forEach(m => st.sticky.add(m)); }
    main.innerHTML = `
      <div class="page-head"><h1>${practice ? 'Practice' : 'Keyboard'}</h1>
        <div class="seg" role="group" aria-label="View"><a href="#/keyboard/${st.mode}" ${practice ? '' : 'aria-current="true"'}>Explore</a><a href="#/practice/${st.mode}" ${practice ? 'aria-current="true"' : ''}>Practice</a></div></div>
      <div class="kb-bar">
        <div class="seg" role="group" aria-label="Blender mode">${MODES.map(([id, n]) => `<button type="button" data-mode="${id}" aria-pressed="${id === st.mode}">${n}</button>`).join('')}</div>
        <button type="button" class="listen" data-listen></button>
      </div>
      <div class="readout" aria-live="polite"></div>
      <div class="kb-wrap" tabindex="0" role="region" aria-label="Keyboard, scrolls sideways on small screens"><div class="kb"></div></div>
      <ul class="legend">${TYPES.map(t => `<li class="${cls(t)}">${t}</li>`).join('')}</ul>
      <section class="kb-list"></section>`;
    el = main;
    el.querySelector('.kb').innerHTML = KEYS.map(([n, code, x, w, y, h]) =>
      `<button type="button" class="key" data-code="${code}" style="grid-column:${x}/span ${w};grid-row:${y}/span ${h}"><span class="cap"><b>${esc(legend(n))}</b><i></i></span></button>`).join('');
    if (practice) next(); 
    draw();
    if (st.sel) { const k = KEYS.find(k => k[0] === st.sel); const b = k && el.querySelector(`[data-code="${k[1]}"]`), w = el.querySelector('.kb-wrap'); if (b) w.scrollLeft = b.offsetLeft - w.clientWidth / 2; }
  }

  function draw() {
    const map = MAPS[st.mode], on = mods();
    for (const b of el.querySelectorAll('.key')) {
      const n = BY_CODE[b.dataset.code], it = map.get(combo(n)), isMod = MODS.includes(n);
      const others = !it && [...map.values()].filter(i => i.base === n).length;
      const hide = st.practice && !st.shown;
      b.className = 'key' + (it && !hide ? ' ' + cls(it.t) + ' has' : '') + (isMod ? ' mod' : '') + (isMod && on.includes(n) ? ' on' : '') + (st.sel === n ? ' sel' : '') + (others && !hide && !isMod ? ' more' : '');
      b.querySelector('i').textContent = hide ? '' : it ? it.s : '';
      b.setAttribute('aria-label', isMod ? n : `${n}${it && !hide ? ': ' + it.a : ''}`);
      isMod ? b.setAttribute('aria-pressed', on.includes(n)) : b.removeAttribute('aria-pressed');
    }
    for (const b of el.querySelectorAll('[data-mode]')) b.setAttribute('aria-pressed', b.dataset.mode === st.mode);
    const l = el.querySelector('[data-listen]');
    l.setAttribute('aria-pressed', st.listen);
    l.innerHTML = st.listen ? 'Reading your keys. <kbd>Esc</kbd> to stop' : 'Read my keys';
    readout();
    if (!st.practice) list();
  }

  function readout() {
    const r = el.querySelector('.readout'), map = MAPS[st.mode];
    if (st.practice) {
      if (!st.q) { r.innerHTML = `<p class="big">You know every shortcut in this mode.</p><button type="button" class="btn" data-again>Practice them again</button>`; return; }
      const prog = progress().find(p => p.id === st.mode);
      r.innerHTML = `<div class="ask"><p class="meta">${touch ? 'Which keys?' : 'Press the keys for'}</p><p class="big">${esc(st.q.a)}</p>${st.last ? `<p class="${st.last.ok ? 'good' : 'bad'}">${st.last.html}</p>` : `<p class="meta">${touch ? 'Tap' : 'Or click'} them below: Ctrl, Shift or Alt first.</p>`}</div>
        <div class="ask-side"><p><b>${prog.known}</b> of ${prog.total} learned</p><progress max="${prog.total}" value="${prog.known}" aria-label="Shortcuts learned"></progress>
        <button type="button" class="btn" data-show>${st.shown ? 'Next' : 'Show me'}</button></div>`;
      return;
    }
    if (!st.sel) { r.innerHTML = `<p class="big">${touch ? 'Tap a key' : 'Press any key'}</p><p class="meta">${touch ? 'Tap' : 'Hold'} Ctrl, Shift or Alt to see what they change. A dot means the key does more with one of them.</p>`; return; }
    const id = combo(st.sel), it = map.get(id);
    const rest = [...map.values()].filter(i => i.base === st.sel && i.id !== id);
    r.innerHTML = `<p class="big">${kbd(id)} <span>${it ? esc(it.a) : 'Not in the cheat sheet for this mode'}</span></p>` +
      (rest.length ? `<ul class="also">${rest.map(i => `<li><button type="button" data-id="${esc(i.id)}">${kbd(i.id)} ${esc(i.a)}</button></li>`).join('')}</ul>` : '');
  }

  function list() {
    const items = [...MAPS[st.mode].values()], name = MODES.find(m => m[0] === st.mode)[1];
    const box = el.querySelector('.kb-list');
    if (box.dataset.mode === st.mode) return;
    box.dataset.mode = st.mode;
    box.innerHTML = `<h2>All ${name} shortcuts</h2><div class="cols">` + TYPES.map(t => {
      const own = items.filter(i => i.t === t);
      return own.length ? `<div class="block ${cls(t)}"><h3>${t}</h3><ul>${own.map(i => `<li><button type="button" data-id="${esc(i.id)}"><span>${esc(i.a)}</span><span class="combo">${kbd(i.id)}</span></button></li>`).join('')}</ul></div>` : '';
    }).join('') + '</div>';
  }

  function pick(id) { const p = parse(id); st.sticky = new Set(p.mods); st.sel = p.base; draw(); }
  function next() {
    const p = load(), left = pool(st.mode).filter(i => !known(p, st.mode, i) && i.id !== st.q?.id);
    const all = left.length ? left : pool(st.mode).filter(i => !known(p, st.mode, i));
    st.q = all.length ? all[Math.floor(Math.random() * all.length)] : null;
    st.shown = false; st.missed = false; st.sel = null; st.sticky.clear();
  }
  function answer(base) {
    if (!st.q || st.shown) return;
    const id = combo(base), hit = MAPS[st.mode].get(id), p = load(), key = st.mode + ':' + st.q.id;
    if (hit && hit.a === st.q.a) {
      const was = st.q;
      if (!st.missed) p[key] = (p[key] || 0) + 1;
      save(p); next();
      st.last = { ok: true, html: `Correct: ${kbd(was.id)} ${esc(was.a)}` };
    } else {
      p[key] = 0; save(p); st.missed = true;
      st.last = { ok: false, html: `${kbd(id)} ${hit ? 'is ' + esc(hit.a) : 'does nothing here'}. Try again.` };
      st.sticky.clear();
    }
    draw();
  }
  function use(base) {
    if (st.practice) return answer(base);
    st.sel = base; draw();
  }

  function click(e) {
    if (!st || !el) return;
    const t = e.target, k = t.closest('.key'), m = t.closest('[data-mode]'), id = t.closest('[data-id]');
    if (m) { location.hash = `#/${st.practice ? 'practice' : 'keyboard'}/${m.dataset.mode}`; return; }
    if (k) {
      const n = BY_CODE[k.dataset.code];
      if (MODS.includes(n)) { st.sticky.has(n) ? st.sticky.delete(n) : st.sticky.add(n); draw(); } else use(n);
    } else if (id) {
      const inList = id.closest('.kb-list'); pick(id.dataset.id);
      if (inList) el.querySelector('.readout').scrollIntoView({ block: 'nearest' });
    } else if (t.closest('[data-listen]')) { st.listen = !st.listen; st.held.clear(); draw(); }
    else if (t.closest('[data-show]')) {
      if (st.shown) { next(); st.last = null; }
      else { const p = load(); p[st.mode + ':' + st.q.id] = 0; save(p); st.shown = true; const c = parse(st.q.id); st.sticky = new Set(c.mods); st.sel = c.base; st.last = { ok: true, html: kbd(st.q.id) }; }
      draw(); el.querySelector('[data-show]')?.focus({ preventScroll: true });
    } else if (t.closest('[data-again]')) { const p = load(); pool(st.mode).forEach(i => delete p[st.mode + ':' + i.id]); save(p); st.last = null; next(); draw(); }
  }

  const modOf = c => /^Control/.test(c) ? 'Ctrl' : /^Shift/.test(c) ? 'Shift' : /^Alt/.test(c) ? 'Alt' : null;
  // Returns true when the key was used here, so the site's own shortcuts stay quiet.
  function keydown(e) {
    if (!st?.listen) return false;
    if (e.code === 'Escape') { st.listen = false; st.held.clear(); draw(); return true; }
    if (e.metaKey || ['Tab', 'F5', 'F11', 'F12'].includes(e.code)) return false;
    if ((e.code === 'Enter' || e.code === 'Space') && e.target.closest?.('button,a')) return true;
    const m = modOf(e.code), n = BY_CODE[e.code];
    if (!m && !n) return false;
    e.preventDefault();
    st.held = new Set([e.ctrlKey && 'Ctrl', e.shiftKey && 'Shift', e.altKey && 'Alt'].filter(Boolean));
    if (m) { if (e.repeat) return true; st.sticky.clear(); st.held.add(m); draw(); return true; }
    if (e.repeat) return true;
    if (st.held.size === 0) st.sticky.clear();
    use(n);
    if (!st.practice) { st.sticky = new Set(st.held); draw(); }
    return true;
  }
  function keyup(e) {
    const m = modOf(e.code);
    if (!st || !m) return;
    if (st.listen) e.preventDefault();
    st.held.delete(m);
    // After a full combination, keep showing it until the next key.
    if (!st.sel || st.practice) st.sticky.clear();
    draw();
  }
  const unmount = () => { st = null; el = null; };
  addEventListener('blur', () => { if (st) { st.held.clear(); draw(); } });
  document.addEventListener('keyup', keyup);
  document.addEventListener('click', click);
  const modeOf = title => MODES.find(m => m[2] === title)?.[0] || 'object';
  return { mount, unmount, keydown, progress, kbd, modeOf, cls, active: () => !!st, listening: () => !!st?.listen };
})();
