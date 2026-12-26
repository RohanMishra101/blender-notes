// 3D view used on model pages. Drag to turn; the page keeps scrolling normally.
import * as T from './vendor/three.min.js';

const UP = new T.Vector3(0, 1, 0), RAD = Math.PI / 180, FOV = 30, LIFT = 16;
const css = (el, n) => getComputedStyle(el).getPropertyValue(n).trim();

// One WebGL context for the whole site. A page shows one view at a time, so its canvas moves along and nothing is copied.
let gl;
function shared() {
  if (gl) return gl;
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  // Phones drop the context in the background. Start again with a fresh one when that happens.
  renderer.domElement.addEventListener('webglcontextlost', () => { gl = null; dispatchEvent(new Event('viewlost')); }, { once: true });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap;
  const pm = new T.PMREMGenerator(renderer), env = pm.fromScene(new T.RoomEnvironment(), .04); pm.dispose();
  return gl = { renderer, env: env.texture, owner: null };
}

// The last few files stay in memory, so a model that comes round again is not downloaded again.
const files = new Map(), KEEP = 16;
function bytes(url) {
  if (!files.has(url)) files.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.arrayBuffer(); }).catch(e => { files.delete(url); throw e; }));
  else { const f = files.get(url); files.delete(url); files.set(url, f); }
  if (files.size > KEEP) files.delete(files.keys().next().value);
  return files.get(url);
}
async function wireFrom(url, count) {
  const buf = await bytes(url).catch(() => null); if (!buf) return null;
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(buf, 0, count.verts * 3), 3));
  g.setIndex(new T.BufferAttribute(new Uint32Array(buf, count.verts * 12, count.edges * 2), 1));
  return g;
}

// Trees. The colors and the light of leaves, blossoms and snow are stored in the model. Here the leaf picture is added, and a soft wind that bends every surface.
const pictures = new Map(), picture = name => { if (!pictures.has(name)) pictures.set(name, fetch(`content/leaves/${name}.webp`).then(r => { if (!r.ok) throw new Error(`${name}: ${r.status}`); return r.blob(); }).then(b => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).catch(e => { pictures.delete(name); throw e; })); return pictures.get(name); };
const WIND = `#include <begin_vertex>
  { float t = windTime * .6283, h = clamp(position.y / 4.3, 0., 1.), x = h * h * windSway * (sin(t * 2.) * .8 + .2), y = 0., z = 0.;
  #ifdef LEAFY
    float own = _wind.x * 6.2832, wave = t * 3. - position.x * 1.5 - position.y * .7, a = .06 * _wind.z * clamp((position.y - 1.5) * .5, 0., 1.), f = .018 * _wind.y, s = f * sin(t * 5. + own);
    x += sin(wave) * a + s; y = cos(wave) * a * .6 + s; z = -f * sin(t * 6. + own * 1.7);
  #endif
  transformed += windPower * vec3(x, y, z); }`;
const FLOWER = `float grey = texture2D(map, vMapUv).r, tone = (vColor.y - .5) * 2. * flowerRange + grey * 3.1 - 2.1;
  vec3 flower = mix(mix(flowerColors[0], flowerColors[1], clamp(tone * 2., 0., 1.)), flowerColors[2], clamp(tone * 2. - 1., 0., 1.));
  diffuseColor.rgb = (grey < .6 ? flowerColors[3] : flower) * vColor.x * 2.;`;
async function grow(tree, Texture, air) {
  const work = []; let windy = false;
  tree.traverse(o => {
    const m = o.material, u = m?.userData; if (!u?.kind) return;
    m.color.setScalar(u.kind === 'wood' ? .84 : 2);
    const leafy = !!o.geometry.attributes._wind, sway = u.sway; if (sway) windy = true;
    if (u.kind === 'cards') {
      o.userData.card = true; m.alphaTest = .4; m.alphaToCoverage = true;
      // Soft leaf edges: the edge pixels mix with what is behind them.
      Object.assign(m, { blending: 5, blendSrc: 204, blendDst: 205, blendSrcAlpha: 201, blendDstAlpha: 205 });
      work.push(picture(u.picture).then(img => { const t = new Texture(img); t.flipY = false; t.generateMipmaps = true; t.magFilter = 1006; t.minFilter = 1008; t.anisotropy = 4; t.needsUpdate = true; m.map = t; }));
    }
    if (sway || u.colors) {
      m.defines = { ...m.defines, ...(leafy ? { LEAFY: 1 } : {}) };
      m.onBeforeCompile = s => {
        if (sway) { Object.assign(s.uniforms, air, { windSway: { value: sway } }); s.vertexShader = `uniform float windTime, windPower, windSway;\n${leafy ? 'attribute vec3 _wind;\n' : ''}` + s.vertexShader.replace('#include <begin_vertex>', WIND); }
        if (u.colors) { Object.assign(s.uniforms, { flowerColors: { value: u.colors.map(c => new T.Vector3(...c)) }, flowerRange: { value: u.difference } }); s.fragmentShader = 'uniform vec3 flowerColors[4]; uniform float flowerRange;\n' + s.fragmentShader.replace('#include <color_fragment>', FLOWER); }
      };
      m.customProgramCacheKey = () => `tree${sway ? 1 : 0}${leafy ? 1 : 0}${u.colors ? 1 : 0}`;
    }
  });
  await Promise.all(work); return windy;
}

// bare: only the model, with no floor or grid. It zooms only in full screen.
// start: gives the step and the side to begin with, so the first picture is already in the right place.
// model: { glb, wire, details, turn, seasons: { autumn: url }, season }
export async function mount(host, model, { mode = 'final', bare = false, calm = false, start, gone = () => false, onready } = {}) {
  const mine = shared(), { renderer, env } = mine, canvas = renderer.domElement, me = {};
  const dress = () => { mine.owner = me; canvas.tabIndex = 0; canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', `3D model: ${model.title}. Arrow keys turn it${bare ? '. In full screen, plus and minus zoom' : ', plus and minus zoom'}.`); };
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(FOV, 1), root = new T.Group();
  scene.add(root);
  scene.environment = env; scene.environmentIntensity = .55;
  const key = new T.DirectionalLight('#fff4e6', 2.6), rim = new T.DirectionalLight('#cfe2ff', .9);
  scene.add(key, key.target, rim);

  let dead = false, ready = false, queued = 0, steps = null, coast = null, rest, rest2;
  const off = new AbortController(), on = (t, e, f, o = {}) => t.addEventListener(e, f, { signal: off.signal, ...o });
  const dispose = () => {
    if (dead) return; dead = true; steps?.stop(); off.abort(); sizer.disconnect(); cancelAnimationFrame(queued); clearTimeout(rest); clearTimeout(rest2);
    scene.traverse(o => { o.geometry?.dispose(); for (const m of [o.material, o.userData.own].flat().filter(Boolean)) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } });
    key.shadow.map?.dispose(); if (mine.owner === me) { canvas.remove(); mine.owner = null; }
  };
  const sizer = new ResizeObserver(() => size());

  const clay = new T.MeshStandardMaterial({ color: '#b9b6b0', roughness: .8, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  let wire = null, windy = false; const air = { windTime: { value: 0 }, windPower: { value: 0 } };
  try {
    const [gltf, w] = await Promise.all([bytes(model.glb).then(b => new T.GLTFLoader().parseAsync(b, '')), model.wire && model.details?.wire ? wireFrom(model.wire, model.details.wire) : null]);
    root.add(gltf.scene); wire = w; windy = await grow(gltf.scene, env.constructor, air);
  } catch (e) { dispose(); throw e; }
  if (dead) return null;
  root.updateMatrixWorld(true); root.traverse(o => { o.matrixAutoUpdate = false; });
  const collect = from => { const list = []; from.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.own = o.material; list.push(o); } }); return list; };
  const meshes = collect(root);

  const lines = new T.Group(), ink = new T.LineBasicMaterial(); lines.visible = false; scene.add(lines);
  if (wire) lines.add(new T.LineSegments(wire, ink));
  else for (const m of meshes) { const l = new T.LineSegments(new T.WireframeGeometry(m.geometry), ink); l.applyMatrix4(m.matrixWorld); lines.add(l); }

  const box = new T.Box3().setFromObject(root), ball = box.getBoundingSphere(new T.Sphere()), dim = box.getSize(new T.Vector3());
  const R = ball.radius || 1, home = { a: (model.turn ?? -30) * RAD, e: LIFT * RAD, z: 1 };
  // s, at and x are set by the steps of a model that changes form: distance, what to look at, and how far off center.
  const cam = { ...home, s: 1, at: new T.Vector3(), x: 0 };

  // Floor grid with a real-world square size, fading out with distance.
  const cell = 10 ** (Math.ceil(Math.log10(Math.max(dim.x, dim.y, dim.z)) - 1e-6) - 1), reach = R * 3.2, n = Math.min(60, Math.ceil(reach / cell));
  const pos = [], fade = [], cx = Math.round(ball.center.x / cell) * cell, cz = Math.round(ball.center.z / cell) * cell;
  const put = (x, z) => { pos.push(cx + x, 0, cz + z); fade.push(1, 1, 1, Math.max(0, 1 - Math.hypot(x, z) / reach) ** 1.4); };
  for (let i = -n; i <= n; i++) for (let j = -n; j < n; j++) { put(i * cell, j * cell); put(i * cell, (j + 1) * cell); put(j * cell, i * cell); put((j + 1) * cell, i * cell); }
  const gg = new T.BufferGeometry(); gg.setAttribute('position', new T.BufferAttribute(new Float32Array(pos), 3)); gg.setAttribute('color', new T.BufferAttribute(new Float32Array(fade), 4));
  const grid = new T.LineSegments(gg, new T.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false })); grid.position.y = box.min.y - R * .002; scene.add(grid);
  const floor = new T.Mesh(new T.PlaneGeometry(R * 8, R * 8), new T.ShadowMaterial({ opacity: .32, depthWrite: false })); floor.rotation.x = -Math.PI / 2; floor.position.set(ball.center.x, box.min.y - R * .001, ball.center.z); floor.receiveShadow = true; scene.add(floor);
  key.position.copy(ball.center).add(new T.Vector3(-1.1, 1.9, 1.5).multiplyScalar(R * 2)); key.target.position.copy(ball.center); rim.position.copy(ball.center).add(new T.Vector3(2, 1, -2).multiplyScalar(R));
  // Only the camera moves, so the shadow is drawn once and kept.
  key.castShadow = true; key.shadow.autoUpdate = false; key.shadow.needsUpdate = true; key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 4; key.shadow.normalBias = R * .01;
  Object.assign(key.shadow.camera, { left: -R * 1.6, right: R * 1.6, top: R * 1.6, bottom: -R * 1.6, near: R * .1, far: R * 10 });

  // If this computer cannot keep up while things move, the picture gets fewer pixels. It is sharp again as soon as it rests.
  let W = 0, H = 0, idle = false, blown = 0, slow = 0, look = mode, quality = 1, last = 0, pace = 0, count = 0, before = 0, settled = false;
  const pixels = q => { const w = Math.round(W * q), h = Math.round(H * q); if (canvas.width !== w || canvas.height !== h) renderer.setSize(w, h, false); };
  function keepUp(now) {
    const gap = now - last; last = now; if (gap <= 0 || gap > 120) { count = 0; return; }
    pace = count++ ? pace + (gap - pace) * .15 : gap; if (settled || count < 20) return;
    if (before && pace > before * .9) { quality = Math.min(1, quality + .2); settled = true; }
    else if (pace > 22 && quality > .55) { before = pace; quality -= .2; count = 0; }
    else before = 0;
  }
  // Leaves move only on the finished model. When nothing else happens, 30 pictures a second are enough.
  // A computer that cannot do that shows the tree standing still.
  const still = matchMedia('(prefers-reduced-motion:reduce)'), blowing = () => windy && !calm && !still.matches && slow < 25 && look === 'final' && (!steps || steps.finished());
  const draw = now => {
    queued = 0; if (dead || mine.owner !== me) return;
    if (idle && now && now - blown < 30) { queued = requestAnimationFrame(draw); return; }
    if (idle && now) slow = now - blown > 75 && now - blown < 1000 ? slow + 1 : Math.max(0, slow - 1);
    if (windy) { const n = now ?? performance.now(), dt = Math.min(.1, (n - blown) / 1000); blown = n; const on = blowing(); air.windPower.value = on ? Math.min(1, air.windPower.value + dt * .8) : look === 'final' ? Math.max(0, air.windPower.value - dt * 1.4) : 0; if (air.windPower.value) air.windTime.value = (air.windTime.value + dt) % 1000; }
    if (now && !idle) keepUp(now);
    pixels(now && !idle ? quality : 1); clearTimeout(rest); if (now && !idle && quality < 1) rest = setTimeout(() => { if (!queued) draw(); }, 160);
    if (coast) { const n = now ?? performance.now(), dt = Math.min(.05, (n - coast.t) / 1000); coast.t = n; turn(coast.x * dt, coast.y * dt); const k = Math.exp(-dt * 4.2); coast.x *= k; coast.y *= k; if (Math.hypot(coast.x, coast.y) < .03) coast = null; }
    const move = steps?.tick(now ?? performance.now()); if (move?.shape) key.shadow.needsUpdate = true; if (move?.busy) queued = requestAnimationFrame(draw);
    const d = R / Math.sin(FOV / 2 * RAD) * Math.max(1.1, 1.04 / camera.aspect) * cam.z * cam.s, eye = ball.center.clone().add(cam.at);
    camera.position.set(Math.sin(cam.a) * Math.cos(cam.e), Math.sin(cam.e), Math.cos(cam.a) * Math.cos(cam.e)).multiplyScalar(d).add(eye);
    camera.up.copy(UP); camera.lookAt(eye); camera.near = Math.max(d - R * 6, R * .01); camera.far = d + R * 10;
    const off = document.fullscreenElement === host || host.classList.contains('full') ? 0 : cam.x; camera.setViewOffset(W, H, -off * W, 0, W, H);
    grid.visible = floor.visible = !bare && cam.e > -.02;
    renderer.render(scene, camera);
    idle = false; if (!queued && blowing()) { idle = true; queued = requestAnimationFrame(draw); }
  };
  const ask = () => { idle = false; queued ||= requestAnimationFrame(draw); };
  function size() { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; const k = Math.min(devicePixelRatio, 2), x = Math.round(w * k), y = Math.round(h * k); if (W === x && H === y) return; W = x; H = y; camera.aspect = w / h; if (ready) { cancelAnimationFrame(queued); draw(); } }
  const turn = (x, y) => { cam.a -= x; cam.e = Math.max(-1.45, Math.min(1.5, cam.e + y)); steps?.held(); ask(); };
  const canZoom = () => !bare || document.fullscreenElement === host || host.classList.contains('full');
  const looks = new Map([['summer', { root: root.children[0], meshes, lines, windy }]]); let worn = looks.get('summer'), wish = 'summer';
  function wear(id) { worn = looks.get(id); for (const s of looks.values()) s.root.visible = s === worn; windy = worn.windy; api.mode(look); return true; }
  // bareWood: a step shows the wood without its leaves.
  let bareWood = false;
  function dressUp() { for (const s of looks.values()) for (const o of s.meshes) { o.material = look === 'final' ? o.userData.own : clay; o.visible = (look === 'final' || !o.userData.card) && !(bareWood && o.userData.own.userData.kind && o.userData.own.userData.kind !== 'wood'); } key.shadow.needsUpdate = true; }
  const api = {
    dispose, square: cell,
    zoom(f) { if (!canZoom()) return; cam.z = Math.max(.25, Math.min(2.5, cam.z * f)); ask(); },
    unzoom() { cam.z = 1; ask(); },
    stage(b, x, snap) { coast = null; steps?.go(b, x, snap); },
    toward(b, x, k) { if (b && k && !down.size) coast = null; steps?.toward(b, x, k); },
    unfold(flat) { coast = null; steps?.unfold(flat); },
    reset() { Object.assign(cam, home); ask(); },
    mode(m) { look = m; for (const s of looks.values()) s.lines.visible = m === 'topology' && s === worn; dressUp(); ask(); },
    // Another season is another model in the same place. It is downloaded when it is asked for.
    async season(id) {
      wish = id;
      if (!looks.has(id)) {
        const g = await bytes(model.seasons[id]).then(b => new T.GLTFLoader().parseAsync(b, '')).catch(() => null); if (dead || !g || looks.has(id)) return looks.has(id) && wish === id && !dead ? wear(id) : false;
        const blows = await grow(g.scene, env.constructor, air).catch(() => null); if (dead || blows === null) return false;
        g.scene.updateMatrixWorld(true); g.scene.traverse(o => { o.matrixAutoUpdate = false; }); const list = collect(g.scene), net = new T.Group(); g.scene.visible = false; root.add(g.scene); net.visible = false; lines.parent.add(net);
        for (const m of list) { m.userData.own.clippingPlanes = meshes[0].userData.own.clippingPlanes; const l = new T.LineSegments(new T.WireframeGeometry(m.geometry), ink); net.add(l); }
        looks.set(id, { root: g.scene, meshes: list, lines: net, windy: blows }); g.scene.visible = true; await renderer.compileAsync(g.scene, camera, scene).catch(() => {}); g.scene.visible = false; if (dead) return false;
      }
      return wish === id && wear(id);
    },
    theme() { grid.material.color = new T.Color(css(host, '--grid')); ink.color = new T.Color(css(host, '--wire')); steps?.theme(css(host, '--bg'), css(host, '--fg')); ask(); },
    angle: () => cam.a / RAD, level: () => cam.z
  };

  if (bare) on(document, 'fullscreenchange', () => { if (!document.fullscreenElement) api.unzoom(); });
  const down = new Map(), speed = { x: 0, y: 0, t: 0 }; let gap = 0;
  on(canvas, 'pointerdown', e => { if (e.button) return; down.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture(e.pointerId); steps?.grip(true); gap = 0; coast = null; speed.x = speed.y = 0; speed.t = e.timeStamp; });
  on(canvas, 'pointermove', e => {
    const p = down.get(e.pointerId); if (!p) return;
    const x = e.clientX - p[0], y = e.clientY - p[1]; down.set(e.pointerId, [e.clientX, e.clientY]);
    if (down.size === 2) { const [a, b] = [...down.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) api.zoom(gap / g); gap = g; }
    else { turn(x * .0085, y * .0085); const s = Math.max(.008, (e.timeStamp - speed.t) / 1000), k = Math.min(1, s / .05); speed.x += (x * .0085 / s - speed.x) * k; speed.y += (y * .0085 / s - speed.y) * k; speed.t = e.timeStamp; }
  });
  for (const t of ['pointerup', 'pointercancel']) on(canvas, t, e => { const one = down.delete(e.pointerId) && !down.size && !gap; gap = 0; if (!down.size) steps?.grip(false); if (one && t === 'pointerup' && !calm && e.timeStamp - speed.t < 60 && Math.hypot(speed.x, speed.y) > .3) { coast = { x: Math.max(-7, Math.min(7, speed.x)), y: Math.max(-3, Math.min(3, speed.y)), t: performance.now() }; ask(); } });
  // The wheel zooms where zoom is allowed. Elsewhere it scrolls the page.
  on(canvas, 'wheel', e => { if (!canZoom()) return; e.preventDefault(); api.zoom(Math.exp(Math.max(-100, Math.min(100, e.deltaY * (e.deltaMode ? 33 : 1))) * .0015)); }, { passive: false });
  on(canvas, 'keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const s = 12 * RAD, k = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, s], ArrowDown: [0, -s] }[e.key];
    if (k) turn(...k); else if (!canZoom()) return; else if (e.key === '+' || e.key === '=') api.zoom(.85); else if (e.key === '-') api.zoom(1.18); else return;
    e.preventDefault();
  });

  if (model.stages) {
    const [S, p] = await Promise.all([import('./stages.js'), model.parts ? bytes(model.parts).then(b => new T.GLTFLoader().parseAsync(b, '')) : null]); if (dead) return null;
    const final = new T.Group(); scene.add(final); final.add(root, lines); renderer.localClippingEnabled = true;
    steps = S.direct({ spec: model.stages, partsScene: p?.scene, scene, final, finalMats: [...meshes.map(m => m.userData.own), clay, ink], meshes: meshes.filter(m => !m.userData.card), ball, box, cam, ask, calm, strip: on => { if (bareWood !== on) { bareWood = on; dressUp(); } }, lens: () => ({ tan: Math.tan(FOV / 2 * RAD), aspect: camera.aspect, base: R / Math.sin(FOV / 2 * RAD) * Math.max(1.1, 1.04 / camera.aspect) }) });
  }
  size(); api.theme(); api.mode(mode); cancelAnimationFrame(queued); queued = 0;
  // Shaders are prepared in the background, so the page does not freeze. The picture stays until then.
  // At the start of a page only the finished model is needed, the other forms follow later.
  const first = steps && start?.()[0] === model.stages.intro ? root.parent : scene;
  await renderer.compileAsync(first, camera, scene).catch(() => {});
  if (dead) return null;
  const from = steps && start?.(); if (from) { size(); steps.go(...from, true); cancelAnimationFrame(queued); queued = 0; }
  if (gone()) { dispose(); return null; }
  dress(); ready = true; host.append(canvas); pixels(1); size(); sizer.observe(host); draw();
  // Every other form is drawn once while nothing moves, and painted over at once. So the first scroll does not wait for the graphics card.
  const forms = steps?.forms() || [];
  if (model.season && model.season !== 'summer') api.season(model.season);
  const later = first === scene ? Promise.resolve() : renderer.compileAsync(scene, camera).catch(() => {});
  later.then(function prepare() {
    if (!forms.length || dead) return;
    rest2 = setTimeout(() => {
      if (dead || mine.owner !== me) return;
      if ((!queued || idle) && !down.size) { cancelAnimationFrame(queued); queued = 0; const show = forms.shift(); show(true); renderer.render(scene, camera); show(false); key.shadow.needsUpdate = true; draw(); }
      prepare();
    }, 120);
  });
  onready?.(api);
  return api;
}
