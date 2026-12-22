import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';

const canvas = document.getElementById('viewer-canvas');
const stage = document.getElementById('viewer-stage');
const loading = document.getElementById('viewer-loading');
const statusEl = document.getElementById('viewer-status');
const modeButtons = Array.from(document.querySelectorAll('[data-view-mode]'));
const rotateButton = document.getElementById('btn-rotate');
const resetButton = document.getElementById('btn-reset');

function fail(message) {
  if (loading) {
    loading.classList.add('is-error');
    loading.innerHTML = `<strong>3D-просмотр недоступен</strong><span>${message}</span>`;
  }
  console.error('[AeroDisc viewer]', message);
}

function decodeBase64(base64) {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
  return bytes.buffer;
}

function buildGeometry(base64) {
  const loader = new STLLoader();
  const geometry = loader.parse(decodeBase64(base64));
  // STL: z<0 — наружу. Поворачиваем, чтобы наружная сторона смотрела на камеру (+Z).
  geometry.rotateX(Math.PI);
  geometry.computeBoundingBox();
  geometry.computeBoundingSphere();
  return toCreasedNormals(geometry, THREE.MathUtils.degToRad(34));
}

function start() {
  const data = window.AERODISC_DATA;
  if (!data || !data.cover || !data.nut) {
    fail('Не загружены данные модели (assets/models-data.js).');
    return;
  }
  if (!canvas || !stage) return;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (error) {
    fail('WebGL не поддерживается этим браузером. Откройте страницу в Chrome, Edge или Firefox.');
    return;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.localClippingEnabled = true;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  scene.environment = pmrem.fromScene(envScene, 0.035).texture;
  if ('environmentIntensity' in scene) scene.environmentIntensity = 0.72;
  envScene.dispose?.();
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(34, 1, 10, 4000);
  const HOME_POSITION = new THREE.Vector3(110, 160, 1010);
  const HOME_TARGET = new THREE.Vector3(0, -6, -6);
  const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches === true;
  camera.position.copy(HOME_POSITION);

  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(HOME_TARGET);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.enablePan = false;
  controls.minDistance = 360;
  controls.maxDistance = 1900;
  controls.minPolarAngle = 0.16;
  controls.maxPolarAngle = Math.PI - 0.16;
  controls.rotateSpeed = 0.68;
  controls.zoomSpeed = 0.75;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.85;
  controls.update();

  // Свет
  const key = new THREE.DirectionalLight(0xfff4e6, 2.6);
  key.position.set(-360, 520, 620);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -380;
  key.shadow.camera.right = 380;
  key.shadow.camera.top = 380;
  key.shadow.camera.bottom = -380;
  key.shadow.camera.near = 100;
  key.shadow.camera.far = 1800;
  key.shadow.bias = -0.0006;
  key.shadow.radius = 4;
  scene.add(key);

  const fill = new THREE.DirectionalLight(0xbfd7ff, 1.3);
  fill.position.set(520, 80, 420);
  scene.add(fill);

  const rim = new THREE.DirectionalLight(0xffffff, 2.0);
  rim.position.set(180, 320, -520);
  scene.add(rim);

  const warm = new THREE.PointLight(0xff8a4c, 40, 1400, 2);
  warm.position.set(-340, -160, 260);
  scene.add(warm);

  // Мягкая тень под диском
  const shadowPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(2200, 2200),
    new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.42, transparent: true })
  );
  shadowPlane.rotation.x = -Math.PI / 2;
  shadowPlane.position.y = -268;
  shadowPlane.receiveShadow = true;
  scene.add(shadowPlane);

  const coverMaterial = new THREE.MeshPhysicalMaterial({
    color: 0xc9ced6,
    metalness: 0.9,
    roughness: 0.25,
    clearcoat: 0.5,
    clearcoatRoughness: 0.12,
    envMapIntensity: 1.1,
    side: THREE.DoubleSide,
    clippingPlanes: [],
    clipShadows: true,
  });

  const nutMaterial = new THREE.MeshPhysicalMaterial({
    color: 0x333941,
    metalness: 0.94,
    roughness: 0.21,
    clearcoat: 0.35,
    clearcoatRoughness: 0.14,
    envMapIntensity: 1.25,
    side: THREE.DoubleSide,
    clippingPlanes: [],
    clipShadows: true,
  });

  const coverGeometry = buildGeometry(data.cover);
  const nutGeometry = buildGeometry(data.nut);

  const cover = new THREE.Mesh(coverGeometry, coverMaterial);
  cover.name = 'AeroDisc_Cover_v4';
  cover.castShadow = true;
  cover.receiveShadow = true;

  const nut = new THREE.Mesh(nutGeometry, nutMaterial);
  nut.name = 'AeroDisc_Nut_v4';
  nut.castShadow = true;
  nut.receiveShadow = true;

  // Небольшая поворотка вокруг оси Z, чтобы «собрано» не выглядело статично при orbit.
  const assembly = new THREE.Group();
  assembly.add(cover, nut);
  scene.add(assembly);

  const clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
  const state = {
    mode: 'assembled',
    explode: 0,
    explodeTarget: 0,
    rotate: !reducedMotion,
    clip: false,
    wireframe: false,
  };

  const labels = {
    assembled: 'Собрано: накладка + гайка в кармане',
    exploded: 'Разнесено: гайка выдвинута вперёд',
    section: 'Разрез: верхняя половина скрыта плоскостью',
    wireframe: 'Сетка: видна триангуляция STL',
  };

  function applyMode(mode) {
    state.mode = mode;
    state.explodeTarget = mode === 'exploded' ? 178 : 0;
    state.clip = mode === 'section';
    state.wireframe = mode === 'wireframe';

    for (const material of [coverMaterial, nutMaterial]) {
      material.clippingPlanes = state.clip ? [clipPlane] : [];
      material.wireframe = state.wireframe;
      material.needsUpdate = true;
    }
    shadowPlane.visible = !state.clip;

    for (const button of modeButtons) {
      const active = button.dataset.viewMode === mode;
      button.classList.toggle('is-active', active);
      button.setAttribute('aria-pressed', String(active));
    }
    if (statusEl) statusEl.textContent = labels[mode];
    document.documentElement.dataset.viewerMode = mode;
  }

  function setRotate(enabled) {
    state.rotate = enabled;
    controls.autoRotate = enabled;
    if (rotateButton) {
      rotateButton.classList.toggle('is-active', enabled);
      rotateButton.setAttribute('aria-pressed', String(enabled));
    }
  }

  function resetView() {
    camera.position.copy(HOME_POSITION);
    controls.target.copy(HOME_TARGET);
    controls.update();
    setRotate(!reducedMotion);
    applyMode('assembled');
  }

  for (const button of modeButtons) {
    button.addEventListener('click', () => applyMode(button.dataset.viewMode));
  }
  if (rotateButton) rotateButton.addEventListener('click', () => setRotate(!state.rotate));
  if (resetButton) resetButton.addEventListener('click', resetView);

  function resize() {
    const width = stage.clientWidth;
    const height = stage.clientHeight;
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }

  const resizeObserver = new ResizeObserver(resize);
  resizeObserver.observe(stage);
  window.addEventListener('resize', resize);
  resize();

  let lastTime = performance.now();
  let firstFrame = true;

  function animate(now) {
    const delta = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    // Плавное выдвижение гайки: вперёд и немного в сторону, чтобы было видно карман
    state.explode += (state.explodeTarget - state.explode) * Math.min(1, delta * 7.5);
    nut.position.set(state.explode * 0.44, state.explode * 0.18, state.explode);

    // При включённом разрезе чуть доворачиваем, чтобы сечение было видно
    controls.update(delta);
    renderer.render(scene, camera);

    if (firstFrame) {
      firstFrame = false;
      loading?.classList.add('is-hidden');
      window.__viewerReady = true;
    }
    requestAnimationFrame(animate);
  }

  applyMode('assembled');
  setRotate(!reducedMotion);
  requestAnimationFrame(animate);
}

try {
  start();
} catch (error) {
  console.error(error);
  fail(error instanceof Error ? error.message : String(error));
}
