// One model that shows its parts: they slide out while the rest dims, layers wipe over each other, the surface unfolds into its UV layout.
// The steps come from stages/stages.json next to the model. Used by viewer.js.
import * as T from './vendor/three.min.js';

const RAD = Math.PI / 180, ease = t => t * t * t * (t * (t * 6 - 15) + 10), clamp = t => Math.max(0, Math.min(1, t));

// Edges where the surface bends, or ends.
function creases(geo, matrix) {
  const p = geo.attributes.position, ix = geo.index, n = ix ? ix.count : p.count, seen = new Map(), out = [], v = i => new T.Vector3().fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(matrix), key = a => `${Math.round(a.x * 1e4)},${Math.round(a.y * 1e4)},${Math.round(a.z * 1e4)}`;
  for (let i = 0; i < n; i += 3) {
    const t = [v(i), v(i + 1), v(i + 2)], up = t[1].clone().sub(t[0]).cross(t[2].clone().sub(t[0])).normalize(), k = t.map(key);
    for (let e = 0; e < 3; e++) { const a = t[e], b = t[(e + 1) % 3], id = [k[e], k[(e + 1) % 3]].sort().join('|'), old = seen.get(id); if (!old) seen.set(id, { a, b, up }); else if (old.up) { if (old.up.dot(up) < .9) out.push(a, b); old.up = null; } }
  }
  for (const e of seen.values()) if (e.up) out.push(e.a, e.b);
  return new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array(out.flatMap(a => [a.x, a.y, a.z])), 3));
}

// final: the finished model's group. Returns { go, tick, theme, stop }.
export function direct({ spec, partsScene, scene, final, finalMats, meshes, ball, box, cam, ask, calm, lens, strip }) {
  const R = ball.radius, sets = spec.sets || {}, open = { normal: new T.Vector3(0, -1, 0), constant: 1e6 };
  const cuts = {}, layers = {}, add = (id, group, mats) => { cuts[id] = { normal: open.normal.clone(), constant: 1e6, clone() { return this; } }; mats.forEach(m => { m.clippingPlanes = [cuts[id]]; }); layers[id] = group; if (group.parent !== scene) scene.add(group); group.visible = false; };
  add('final', final, finalMats);

  // Finds parts by name or group. "nails@up" means only those on top.
  function among(list) { const all = list.split(' ').map(s => { const [n, up] = s.split('@'); return [new RegExp(`^(${(sets[n] || [n]).join('|')})$`), up]; }); return q => all.some(([re, up]) => re.test(q.name) && (!up || q.up)); }
  // Separate parts. Each knows the way out of the model, and has its own colors so it can dim.
  const shine = new T.LineBasicMaterial({ color: '#ffd9a0', transparent: true, opacity: 0 }), rims = spec.rims && among(spec.rims);
  const flat = spec.sideways && new RegExp(`^(${spec.sideways})$`), skip = spec.skip && new RegExp(`^(${spec.skip})$`), parts = [], pMats = [shine], heaps = new Map(), rimmed = { p: [], runs: [] }, P = new T.Group(), ghost = new T.Color(), warm = new T.Color('#ff9436');
  if (partsScene) {
    partsScene.updateMatrixWorld(true); const half = box.getSize(new T.Vector3()).multiplyScalar(.5);
    for (const o of [...partsScene.children]) {
      if (o.name.includes('--') || skip?.test(o.name)) continue;
      const b = new T.Box3().setFromObject(o), c = b.getCenter(new T.Vector3()), d = c.clone().sub(ball.center), n = [d.x / half.x, d.y / half.y, d.z / half.z].map((v, j) => j === 1 && flat?.test(o.name) ? 0 : v), i = n.reduce((m, x, j) => Math.abs(x) > Math.abs(n[m]) ? j : m, 0);
      const runs = [], solid = []; o.traverse(m => { if (m.isMesh) solid.push(m); });
      // All parts of one kind of surface share one shape, so the graphics card gets 3 things to draw instead of 100. Each part remembers its run of points.
      for (const m of solid) {
        const f = m.material, id = `${f.roughness}|${f.metalness}`, g = m.geometry.clone().applyMatrix4(m.matrixWorld), ix = g.index, count = g.attributes.position.count;
        if (!heaps.has(id)) heaps.set(id, { p: [], n: [], ix: [], f, total: 0 });
        const h = heaps.get(id), from = h.total; h.p.push(g.attributes.position.array); h.n.push(g.attributes.normal.array); for (let k = 0, c = ix ? ix.count : count; k < c; k++) h.ix.push(from + (ix ? ix.getX(k) : k)); h.total += count;
        runs.push({ heap: h, from, count, color: f.color.clone() });
        if (rims?.({ name: o.name })) { const c = creases(m.geometry, m.matrixWorld).attributes.position; rimmed.runs.push([o.name, rimmed.total ??= 0, c.count]); rimmed.p.push(c.array); rimmed.total += c.count; }
      }
      parts.push({ name: o.name, up: i === 1 && n[1] > 0, runs, dir: new T.Vector3(...[0, 1, 2].map(j => j === i ? Math.sign(n[j]) : 0)), late: 0, out: 0, speed: 0, far: 0, dim: 0, fade: 0, mark: 0, lit: 0, wait: 0, corners: [0, 1, 2, 3, 4, 5, 6, 7].map(k => new T.Vector3(k & 1 ? b.max.x : b.min.x, k & 2 ? b.max.y : b.min.y, k & 4 ? b.max.z : b.min.z).sub(ball.center)) });
    }
  }
  const flatten = list => { const out = new Float32Array(list.reduce((n, a) => n + a.length, 0)); let at = 0; for (const a of list) { out.set(a, at); at += a.length; } return out; };
  const still = (geo, name, list) => { const a = flatten(list); geo.setAttribute(name, new T.BufferAttribute(a, 3)); return a; };
  for (const h of heaps.values()) {
    const g = h.geo = new T.BufferGeometry(); still(g, 'position', h.p); h.home = g.attributes.position.array.slice(); still(g, 'normal', h.n); g.setAttribute('color', new T.BufferAttribute(new Float32Array(h.total * 3), 3)); g.setIndex(h.ix);
    const mat = new T.MeshStandardMaterial({ roughness: h.f.roughness, metalness: h.f.metalness, side: h.f.side, vertexColors: true }), mesh = new T.Mesh(g, mat); mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; pMats.push(mat); P.add(mesh);
  }
  if (rimmed.p.length) {
    const h = rimmed; h.geo = new T.BufferGeometry(); still(h.geo, 'position', h.p); h.home = h.geo.attributes.position.array.slice(); const l = new T.LineSegments(h.geo, shine); l.frustumCulled = false; P.add(l);
    for (const [name, from, count] of h.runs) parts.find(q => q.name === name).runs.push({ heap: h, from, count });
  }
  // Everything on one side leaves together, side after side. Small things follow a moment later.
  for (const q of parts) q.late = (q.dir.y ? 4 : Math.round((Math.atan2(q.dir.x, q.dir.z) / Math.PI * 2 + 4) % 4)) * .06 + (q.corners[0].distanceTo(q.corners[7]) < R * .2 ? .09 : 0);
  add('parts', P, pMats);

  // A line drawing: paper-colored sides and ink edges. Three slightly shifted lines make a thicker, sketchy one.
  const sheet = new T.MeshStandardMaterial({ color: '#000', metalness: 1, roughness: 1, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 1 }), pen = new T.LineBasicMaterial(), D = new T.Group();
  const edges = meshes.map(m => creases(m.geometry, m.matrixWorld)), sketch = (to, mat, k) => { for (const g of edges) for (const [x, y] of [[0, 0], [k, k * .6], [-k * .5, k]]) { const l = new T.LineSegments(g, mat); l.position.set(x, y, x); to.add(l); } };
  for (const m of meshes) { const c = new T.Mesh(m.geometry, sheet); c.applyMatrix4(m.matrixWorld); D.add(c); }
  sketch(D, pen, R * .0022); add('drawing', D, [sheet, pen]);


  // The finished surface with a checker image, able to unfold into its UV layout.
  const U = new T.Group(), folds = [], uvMeshes = meshes.filter(m => m.geometry.attributes.uv && !m.userData.card), img = document.createElement('canvas'); img.width = img.height = 32;
  { const c = img.getContext('2d'); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { c.fillStyle = (x + y) % 2 ? '#efeade' : '#3b78a3'; c.fillRect(x, y, 1, 1); } }
  const Tex = scene.environment.constructor, check = new Tex(img); check.colorSpace = 'srgb'; check.magFilter = check.minFilter = 1003; check.generateMipmaps = false; check.needsUpdate = true;
  const tile = new T.MeshStandardMaterial({ map: check, roughness: .9, side: 2 }), fa = (spec.unfoldTurn ?? 0) * RAD, fwd = new T.Vector3(Math.sin(fa), 0, Math.cos(fa)), right = new T.Vector3(Math.cos(fa), 0, -Math.sin(fa)), S = R * 1.62;
  for (const m of uvMeshes) {
    const g = m.geometry.clone().applyMatrix4(m.matrixWorld), a = g.attributes.position.array.slice(), n = g.attributes.normal.array.slice(), uv = g.attributes.uv, b = new Float32Array(a.length);
    for (let i = 0; i < uv.count; i++) { const x = (uv.getX(i) - .5) * S, y = (.5 - uv.getY(i)) * S; b.set([ball.center.x + right.x * x, ball.center.y + y, ball.center.z + right.z * x], i * 3); }
    // Each piece of the layout leaves in one go, so find which corners belong together.
    const up = [...Array(uv.count).keys()], top = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, seen = new Map(), ix = g.index, at = i => ix ? ix.getX(i) : i;
    for (let i = 0; i < uv.count; i++) { const k = [uv.getX(i).toFixed(4), uv.getY(i).toFixed(4), ...[0, 1, 2].map(j => a[i * 3 + j].toFixed(4))].join(); if (seen.has(k)) up[top(i)] = top(seen.get(k)); else seen.set(k, i); }
    for (let i = 0, c = ix ? ix.count : uv.count; i < c; i += 3) { up[top(at(i))] = top(at(i + 1)); up[top(at(i + 1))] = top(at(i + 2)); }
    // The outer and upper pieces go first.
    const lead = new Map(), wait = new Float32Array(uv.count); for (let i = 0; i < uv.count; i++) { const r = top(i), h = a[i * 3 + 1]; lead.set(r, Math.max(lead.get(r) ?? -1e9, h)); }
    for (let i = 0; i < uv.count; i++) wait[i] = 1 - clamp((lead.get(top(i)) - box.min.y) / (box.max.y - box.min.y));
    const mesh = new T.Mesh(g, tile); mesh.frustumCulled = false; U.add(mesh); folds.push({ g, a, n, b, wait });
  }
  add('uv', U, [tile]);
  function fold(f) {
    for (const { g, a, n, b, wait } of folds) {
      const p = g.attributes.position.array, q = g.attributes.normal.array;
      for (let i = 0; i < wait.length; i++) { const k = ease(clamp(f * 1.7 - wait[i] * .7)), lift = Math.sin(k * Math.PI) * R * .8; for (let j = 0, o = i * 3; j < 3; j++) { const w = j === 1 ? 0 : j ? fwd.z : fwd.x; p[o + j] = a[o + j] + (b[o + j] - a[o + j]) * k + w * lift; q[o + j] = n[o + j] + (w - n[o + j]) * k; } }
      g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
    }
  }

  // Everything that moves has a value now and a goal.
  const val = { unfold: 0, rims: 0 }, goal = { ...val }; let layer = 'final', wipe = null, spin = 0, beat = null, timer = 0, last = 0, free = false;
  // Where the camera of the current step wants to be, how far the page is on its way to a neighbor, and the speeds of the spring that follows.
  // own: the angle the reader turned a step to. Scrolling on starts from there. gripped: a finger or the mouse holds the model now.
  let here = null, there = null, way = 0, jump = false, own = null, gripped = false; const speed = { a: 0, e: 0, s: 0, x: 0, i: 0, j: 0, k: 0 };
  const short = d => Math.atan2(Math.sin(d), Math.cos(d));
  // How far away the camera must be so that nothing is cut off, whatever the shape of the screen.
  function fit(b, s, x) {
    const { tan, aspect, base } = lens(), e = (s.up ?? b.up ?? 16) * RAD, a = (s.turn ?? b.turn ?? 0) * RAD, at = new T.Vector3(...(s.at || b.at || ball.center.toArray())).sub(ball.center), v = new T.Vector3(), high = tan * .93, wide = tan * aspect * (.9 - 2 * Math.abs(x)); let d = 0;
    if (b.states.some(o => o.unfold)) d = R * .81 / Math.min(high, wide);
    const out = (s.layer || b.layer || 'parts') === 'parts' ? Object.entries(s.out || {}).map(([k, f]) => [among(k), f]) : [];
    for (const q of parts) {
      const far = (out.find(o => o[0](q))?.[1] ?? 0) * R * 1.04;
      for (const c of q.corners) { v.copy(c).addScaledVector(q.dir, far).sub(at); const side = v.x * Math.cos(a) - v.z * Math.sin(a), ahead = v.x * Math.sin(a) + v.z * Math.cos(a), up = v.y * Math.cos(e) - ahead * Math.sin(e), near = v.y * Math.sin(e) + ahead * Math.cos(e); d = Math.max(d, near + Math.abs(up) / high, near + Math.abs(side) / wide); }
    }
    return Math.max(s.zoom ?? b.zoom ?? 1, d / base);
  }
  let shape0 = 0;
  const pose = (b, s, x) => ({ from: [b, s, x], a: own?.b === b ? own.a : (s.turn ?? b.turn ?? 0) * RAD, e: own?.b === b ? own.e : (s.up ?? b.up ?? 16) * RAD, s: fit(b, s, x), at: new T.Vector3(...(s.at || b.at || ball.center.toArray())).sub(ball.center), x });
  layers.final.visible = true;
  const lowest = box.min.y - R * .25, highest = box.max.y + R * .45;
  const settle = () => { for (const [id, g] of Object.entries(layers)) { g.visible = id === layer; cuts[id].normal.set(0, -1, 0); cuts[id].constant = 1e6; } wipe = null; };
  const tint = new T.Color();
  const shade = q => {
    const k = ease(q.dim) * .86, w = ease(q.mark) * .8;
    for (const { heap, from, count, color } of q.runs) if (color) { tint.copy(color).lerp(ghost, k).lerp(warm, w); const to = heap.geo.attributes.color, a = to.array; for (let i = from * 3, e = i + count * 3; i < e; i += 3) { a[i] = tint.r; a[i + 1] = tint.g; a[i + 2] = tint.b; } to.needsUpdate = true; }
  };
  const place = q => {
    const x = q.dir.x * q.out * R, y = q.dir.y * q.out * R, z = q.dir.z * q.out * R;
    for (const { heap, from, count } of q.runs) { const to = heap.geo.attributes.position, a = to.array, b = heap.home; for (let i = from * 3, e = i + count * 3; i < e; i += 3) { a[i] = b[i] + x; a[i + 1] = b[i + 1] + y; a[i + 2] = b[i + 2] + z; } to.needsUpdate = true; }
  };
  function arrange(s, wait, snap) {
    const out = Object.entries(s.out || {}).map(([k, v]) => [among(k), v]), lit = s.focus && among(s.focus);
    for (const q of parts) { const far = out.find(o => o[0](q))?.[1] ?? 0; q.wait = wait + (far !== q.far ? q.late : 0); q.far = far; q.fade = lit && !lit(q) ? 1 : 0; q.lit = s.mark && !q.fade ? 1 : 0; }
    if (snap) for (const q of parts) { q.out = q.far; q.dim = q.fade; q.mark = q.lit; q.speed = q.wait = 0; place(q); shade(q); }
  }
  function state(s, snap) {
    const next = s.layer || beat.layer || 'parts', fresh = next === 'parts' && layer !== 'parts';
    if (next === 'final') strip?.(!!s.bare);
    goal.unfold = s.unfold || 0; goal.rims = s.rims ? 1 : 0;
    // After another layer the whole model appears first, then its parts move.
    if (fresh) arrange({}, 0, true);
    arrange(next === 'parts' ? s : {}, fresh && !snap ? .6 : 0, snap);
    if (next === 'uv' && layer !== 'uv') { val.unfold = 0; fold(0); }
    if (next !== layer) { settle(); wipe = snap ? null : { from: layer, t: 0 }; layer = next; layers[next].visible = true; if (snap) settle(); }
    if (snap) { Object.assign(val, goal); fold(val.unfold); }
    here = pose(beat, s, here?.x ?? 0); spin = calm ? 0 : (s.spin ?? beat.spin ?? 0) * RAD; if (snap) jump = true;
  }
  function run(i, snap) {
    clearTimeout(timer); const list = beat.states; state(list[i], snap); ask();
    // Plays once on arrival, then stays in its last form.
    if (i < list.length - 1 && !calm) timer = setTimeout(() => run(i + 1), 1000 * (list[i].hold ?? beat.every ?? 1));
  }
  return {
    go(b, x, snap) { beat = b; free = gripped && !snap; if (snap) own = null; here = pose(b, b.states[0], x); run(calm ? b.states.length - 1 : 0, snap || calm); },
    // The page is k of the way (0 to 1) from the current step to its neighbor b.
    toward(b, x, k) {
      if (!b || !k) { if (own && own.b !== beat) own = null; if (!there) return; there = null; way = 0; return ask(); }
      if (free && !gripped && here) { own = { b: beat, a: here.a = cam.a, e: here.e = cam.e }; free = false; }
      if (there?.from[0] === b && there.from[2] === x && way === k) return;
      if (there?.from[0] !== b || there.from[2] !== x) there = pose(b, b.states[0], x); way = k; ask();
    },
    // Lays the surface flat, or puts it back on the model.
    unfold(flat) { if (!beat) return; const s = flat ? beat.states.findLast(o => o.unfold) : beat.states.find(o => !o.unfold); if (!s) return; clearTimeout(timer); free = false; own = null; state(s, calm); ask(); },
    // Dragging takes over the turning until the next step.
    held() { free = true; spin = speed.a = speed.e = 0; },
    grip(on) { gripped = on; },
    // Shows each form for a moment, so it can be prepared.
    forms: () => Object.values(layers).map(g => on => { if (on) { for (const o of Object.values(layers)) o.visible = o === g; shine.visible = true; } else { settle(); shine.visible = val.rims > 0; } }),
    // True while only the finished model is on screen.
    finished: () => layer === 'final' && !wipe,
    stop() { clearTimeout(timer); },
    theme(paper, ink) { sheet.emissive.set(paper); pen.color.set(ink); ghost.set(paper).lerp(new T.Color(ink), .07); parts.forEach(shade); },
    // Moves everything a little. Returns true while something still has to move.
    tick(now) {
      const dt = Math.min(.1, (now - last) / 1000 || .016); last = now; let busy = false, shape = false;
      const { aspect } = lens(); if (aspect !== shape0) { shape0 = aspect; for (const p of [here, there]) if (p) p.s = fit(...p.from); }
      if (here) {
        if (spin && !there) { here.a += spin * dt; busy = true; }
        const k = there ? way : 0, m = (a, b) => a + (b - a) * k, o = there || here, a = here.a + short(o.a - here.a) * k;
        const goalOf = { a: free ? cam.a : cam.a + short(a - cam.a), e: free ? cam.e : m(here.e, o.e), s: m(here.s, o.s), x: m(here.x, o.x) }, at = here.at.clone().lerp(o.at, k);
        // A spring without bounce: it starts and stops softly, and can change its mind halfway.
        const glide = (now, to, id) => { if (jump) { speed[id] = 0; return to; } const w = 2 / .17, z = w * dt, q = 1 / (1 + z + .48 * z * z + .235 * z * z * z), d = now - to, v = (speed[id] + w * d) * dt; speed[id] = (speed[id] - w * v) * q; const n = to + (d + v) * q; if (Math.abs(n - to) < 2e-4 && Math.abs(speed[id]) < 2e-3) { speed[id] = 0; return to; } busy = true; return n; };
        for (const id of ['a', 'e', 's', 'x']) cam[id] = glide(cam[id], goalOf[id], id);
        cam.at.set(glide(cam.at.x, at.x, 'i'), glide(cam.at.y, at.y, 'j'), glide(cam.at.z, at.z, 'k')); jump = false;
      }
      if (wipe) { wipe.t = Math.min(1, wipe.t + dt / .9); const h = lowest + (highest - lowest) * ease(wipe.t); cuts[layer].normal.set(0, -1, 0); cuts[layer].constant = h; cuts[wipe.from].normal.set(0, 1, 0); cuts[wipe.from].constant = -h; if (wipe.t === 1) settle(); busy = shape = true; }
      if (val.unfold !== goal.unfold) { const d = goal.unfold - val.unfold, s = dt / (d > 0 ? 2.2 : wipe ? .8 : 1.6); val.unfold = Math.abs(d) <= s ? goal.unfold : val.unfold + Math.sign(d) * s; fold(val.unfold); busy = shape = true; }
      if (val.rims !== goal.rims) { const d = goal.rims - val.rims, s = dt / .7; val.rims = Math.abs(d) <= s ? goal.rims : val.rims + Math.sign(d) * s; busy = true; }
      shine.opacity = ease(val.rims); shine.visible = val.rims > 0;
      if (P.visible) for (const q of parts) {
        if (q.out === q.far && q.dim === q.fade && q.mark === q.lit && !q.speed) continue; busy = true;
        if (q.wait > 0) { q.wait -= dt; continue; }
        // A soft spring with a hint of overshoot, in small steps so it stays the same at any frame rate.
        if (q.out !== q.far || q.speed) { for (let n = Math.ceil(dt / .008), h = dt / n; n--;) { q.speed += ((q.far - q.out) * 64 - q.speed * 13) * h; q.out += q.speed * h; } if (Math.abs(q.far - q.out) < 4e-4 && Math.abs(q.speed) < 4e-3) { q.out = q.far; q.speed = 0; } place(q); shape = true; }
        const go = (a, b) => Math.abs(b - a) <= dt / .55 ? b : a + Math.sign(b - a) * dt / .55; if (q.dim !== q.fade || q.mark !== q.lit) { q.dim = go(q.dim, q.fade); q.mark = go(q.mark, q.lit); shade(q); }
      }
      return { busy, shape };
    }
  };
}
