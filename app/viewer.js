// 3D view used on Home and on model pages. Drag to turn; the page keeps scrolling normally.
import * as T from './vendor/three.min.js';

const UP = new T.Vector3(0, 1, 0), RAD = Math.PI / 180, FOV = 30, LIFT = 16;
const css = (el, n) => getComputedStyle(el).getPropertyValue(n).trim();

// One WebGL context draws every view and copies the result into that view's own canvas.
let gl;
function shared() {
  if (gl) return gl;
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  // Phones drop the context in the background. Start again with a fresh one when that happens.
  renderer.domElement.addEventListener('webglcontextlost', () => { gl = null; dispatchEvent(new Event('viewlost')); }, { once: true });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap;
  const pm = new T.PMREMGenerator(renderer), env = pm.fromScene(new T.RoomEnvironment(), .04); pm.dispose();
  return gl = { renderer, env: env.texture };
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

// bare: only the model, with no floor, grid or zoom.
// model: { glb, wire, details, turn } or { cube: true }
export async function mount(host, model, { mode = 'final', clickToZoom = false, bare = false, onready } = {}) {
  const { renderer, env } = shared(), canvas = document.createElement('canvas'), paper = canvas.getContext('2d');
  canvas.tabIndex = 0; canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', `3D model: ${model.title}. Arrow keys turn it${bare ? '' : ', plus and minus zoom'}.`);
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(FOV, 1), root = new T.Group();
  scene.add(root);
  scene.environment = env; scene.environmentIntensity = .55;
  const key = new T.DirectionalLight('#fff4e6', 2.6), rim = new T.DirectionalLight('#cfe2ff', .9);
  scene.add(key, key.target, rim);

  let dead = false, ready = false, queued = 0;
  const off = new AbortController(), on = (t, e, f, o = {}) => t.addEventListener(e, f, { signal: off.signal, ...o });
  const dispose = () => {
    if (dead) return; dead = true; off.abort(); sizer.disconnect(); cancelAnimationFrame(queued);
    scene.traverse(o => { o.geometry?.dispose(); for (const m of [o.material, o.userData.own].flat().filter(Boolean)) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } });
    key.shadow.map?.dispose(); canvas.remove();
  };
  const sizer = new ResizeObserver(() => size());

  const clay = new T.MeshStandardMaterial({ color: '#b9b6b0', roughness: .8, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  let wire = null;
  try {
    if (model.cube) {
      const m = new T.Mesh(new T.BoxGeometry(2, 2, 2), new T.MeshStandardMaterial({ color: '#c9c7c2', roughness: .6 })); m.position.y = 1; root.add(m);
      wire = new T.BufferGeometry();
      const c = [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 2, -1], [1, 2, -1], [1, 2, 1], [-1, 2, 1]];
      wire.setAttribute('position', new T.BufferAttribute(new Float32Array(c.flat()), 3));
      wire.setIndex([0, 1, 1, 2, 2, 3, 3, 0, 4, 5, 5, 6, 6, 7, 7, 4, 0, 4, 1, 5, 2, 6, 3, 7]);
    } else {
      const [gltf, w] = await Promise.all([bytes(model.glb).then(b => new T.GLTFLoader().parseAsync(b, '')), model.wire && model.details?.wire ? wireFrom(model.wire, model.details.wire) : null]);
      root.add(gltf.scene); wire = w;
    }
  } catch (e) { dispose(); throw e; }
  if (dead) return null;
  root.updateMatrixWorld(true);
  const meshes = []; root.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.own = o.material; meshes.push(o); } });

  const lines = new T.Group(), ink = new T.LineBasicMaterial(); lines.visible = false; scene.add(lines);
  if (wire) lines.add(new T.LineSegments(wire, ink));
  else for (const m of meshes) { const l = new T.LineSegments(new T.WireframeGeometry(m.geometry), ink); l.applyMatrix4(m.matrixWorld); lines.add(l); }

  const box = new T.Box3().setFromObject(root), ball = box.getBoundingSphere(new T.Sphere()), dim = box.getSize(new T.Vector3());
  const R = ball.radius || 1, home = { a: (model.turn ?? -30) * RAD, e: LIFT * RAD, z: 1 }, cam = { ...home };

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

  const draw = () => {
    queued = 0; if (dead) return;
    const d = R / Math.sin(FOV / 2 * RAD) * Math.max(1.1, 1.04 / camera.aspect) * cam.z;
    camera.position.set(Math.sin(cam.a) * Math.cos(cam.e), Math.sin(cam.e), Math.cos(cam.a) * Math.cos(cam.e)).multiplyScalar(d).add(ball.center);
    camera.up.copy(UP); camera.lookAt(ball.center); camera.near = Math.max(d - R * 6, R * .01); camera.far = d + R * 10; camera.updateProjectionMatrix();
    grid.visible = floor.visible = !bare && cam.e > -.02;
    const big = renderer.domElement; if (big.width !== canvas.width || big.height !== canvas.height) renderer.setSize(canvas.width, canvas.height, false);
    renderer.render(scene, camera);
    paper.clearRect(0, 0, canvas.width, canvas.height); paper.drawImage(renderer.domElement, 0, 0);
  };
  const ask = () => { queued ||= requestAnimationFrame(draw); };
  function size() { const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; const k = Math.min(devicePixelRatio, 2), W = Math.round(w * k), H = Math.round(h * k); if (canvas.width === W && canvas.height === H) return; canvas.width = W; canvas.height = H; camera.aspect = w / h; if (ready) { cancelAnimationFrame(queued); draw(); } }
  const turn = (x, y) => { cam.a -= x; cam.e = Math.max(-1.45, Math.min(1.5, cam.e + y)); ask(); };
  const api = {
    dispose, square: cell,
    zoom(f) { if (bare) return; cam.z = Math.max(.25, Math.min(2.5, cam.z * f)); ask(); },
    reset() { Object.assign(cam, home); ask(); },
    mode(m) { for (const o of meshes) o.material = m === 'final' ? o.userData.own : clay; lines.visible = m === 'topology'; ask(); },
    theme() { grid.material.color = new T.Color(css(host, '--grid')); ink.color = new T.Color(css(host, '--wire')); ask(); },
    angle: () => cam.a / RAD, level: () => cam.z
  };

  const down = new Map(); let gap = 0, armed = !clickToZoom;
  on(canvas, 'pointerleave', () => { armed = !clickToZoom; });
  on(canvas, 'pointerdown', e => { if (e.button) return; armed = true; down.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture(e.pointerId); gap = 0; });
  on(canvas, 'pointermove', e => {
    const p = down.get(e.pointerId); if (!p) return;
    const x = e.clientX - p[0], y = e.clientY - p[1]; down.set(e.pointerId, [e.clientX, e.clientY]);
    if (down.size === 2) { const [a, b] = [...down.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) api.zoom(gap / g); gap = g; }
    else turn(x * .0085, y * .0085);
  });
  for (const t of ['pointerup', 'pointercancel']) on(canvas, t, e => { down.delete(e.pointerId); gap = 0; });
  // The wheel zooms. In the Home feed it scrolls the page until the model is clicked, so scrolling never gets stuck.
  on(canvas, 'wheel', e => { if (bare || !armed && !e.ctrlKey && !document.fullscreenElement) return; e.preventDefault(); api.zoom(Math.exp(Math.max(-100, Math.min(100, e.deltaY * (e.deltaMode ? 33 : 1))) * .0015)); }, { passive: false });
  on(canvas, 'keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const s = 12 * RAD, k = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, s], ArrowDown: [0, -s] }[e.key];
    if (k) turn(...k); else if (bare) return; else if (e.key === '+' || e.key === '=') api.zoom(.85); else if (e.key === '-') api.zoom(1.18); else return;
    e.preventDefault();
  });

  size(); api.theme(); api.mode(mode); cancelAnimationFrame(queued); queued = 0;
  // Shaders are prepared in the background, so the page does not freeze. The picture stays until then.
  await renderer.compileAsync(scene, camera).catch(() => {});
  if (dead) return null;
  ready = true; host.append(canvas); size(); sizer.observe(host); draw();
  onready?.(api);
  return api;
}
