// Presentation films of the driverless EV lift parking, drawn from the same deck geometry as /3d.
// Deliberately loads no orthophoto, point cloud, neighbours or address.
//   /3d/film?film=arrival   street -> hold -> lift -> B1 (sectioned ground)
//   /3d/film?film=basement  lift -> aisle -> bay (lid removed)
// Every frame is a pure function of time: window.film.seek(seconds) lets the renderer step exactly.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const query = new URLSearchParams(location.search);
const FILM = query.get("film") === "basement" ? "basement" : "arrival";
const OPTION = "option_b_15";
const HERO_BAY = "P10";

const COLOR = {
  paper: "#e6ecf0",
  white: "#f5f6f5",
  concrete: "#c3cace",
  cut: "#566570",
  road: "#59636b",
  path: "#cfd3d3",
  lawn: "#a0b58d",
  soil: "#a98f76",
  subsoil: "#8d745e",
  floor: "#4b5862",
  accent: "#149ddd",
  hero: "#ff7a14",
  parked: "#cdd4d9",
};

const model = await fetch("/api/model3d?fixture=sample_g9").then((r) => {
  if (!r.ok) throw new Error(`model3d HTTP ${r.status}`);
  return r.json();
});
const deck = model.b1_parking;
const option = deck.options[OPTION];
const lift = deck.car_lift;
const B1 = deck.elevation_m;
const cx = model.site.frontage_m / 2;
const cy = model.site.depth_m / 2;
// Same handedness as viewer3d.js sitePoint(): px grows toward -X, py (into the lot) toward +Z.
const at = (px, py, z = 0) => new THREE.Vector3(cx - px, z, py - cy);

// ---------------------------------------------------------------- stage
const canvas = document.getElementById("view");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 0.92;
const scene = new THREE.Scene();
scene.background = new THREE.Color(COLOR.paper);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
const camera = new THREE.PerspectiveCamera(28, 16 / 9, 1, 260);

const sun = new THREE.DirectionalLight("#fff3e2", 2.7);
sun.position.copy(FILM === "arrival" ? new THREE.Vector3(34, 46, -30) : new THREE.Vector3(-16, 52, -20));
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 5, far: 130 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.radius = 3;
scene.add(sun, new THREE.HemisphereLight("#ffffff", "#8f9ba3", 0.5));

const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...extra });
const glow = (color, strength = 1.6) =>
  new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: strength, roughness: 0.6 });
const glass = (opacity = 0.28, color = "#9fc4d6") =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.08, metalness: 0.1, transparent: true, opacity, depthWrite: false });
const M = Object.fromEntries(Object.entries(COLOR).map(([k, v]) => [k, mat(v)]));

function solid(px0, px1, py0, py1, z0, z1, material, parent = scene) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(px1 - px0, z1 - z0, py1 - py0), material);
  mesh.position.copy(at((px0 + px1) / 2, (py0 + py1) / 2, (z0 + z1) / 2));
  mesh.castShadow = !material.transparent;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}
const rectSolid = (r, z0, z1, material, parent) =>
  solid(r.x, r.x + r.w, r.y, r.y + r.d, z0, z1, material, parent);

// ---------------------------------------------------------------- vehicle, +Z is the nose
function vehicle(color, hero = false) {
  const { w, d, h } = deck.vehicle;
  const car = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({
    color,
    roughness: hero ? 0.32 : 0.5,
    metalness: 0.05,
    clearcoat: hero ? 0.8 : 0.3,
    clearcoatRoughness: 0.2,
  });
  const dark = mat("#1b252d", { roughness: 0.18, metalness: 0.2 });
  const tyre = mat("#151b20", { roughness: 0.9 });
  const rim = mat("#c9d0d4", { roughness: 0.35, metalness: 0.6 });
  const L = d / 2;
  const axle = 1.4;
  const arch = 0.42;

  function extrude(points, width, bevel, material) {
    const geo = new THREE.ExtrudeGeometry(points, {
      depth: width - 2 * bevel,
      bevelEnabled: true,
      bevelSize: bevel,
      bevelThickness: bevel,
      bevelSegments: 4,
      curveSegments: 20,
    });
    geo.translate(0, 0, -(width - 2 * bevel) / 2);
    geo.rotateY(-Math.PI / 2); // shape x runs along the car
    const mesh = new THREE.Mesh(geo, material);
    mesh.castShadow = mesh.receiveShadow = true;
    car.add(mesh);
    return mesh;
  }
  const b = 0.07;
  const body = new THREE.Shape();
  body.moveTo(-L + b, 0.34);
  body.lineTo(-axle - arch, 0.3);
  body.absarc(-axle, 0.3, arch, Math.PI, 0, true);
  body.lineTo(axle - arch, 0.3);
  body.absarc(axle, 0.3, arch, Math.PI, 0, true);
  body.lineTo(L - b, 0.34);
  body.quadraticCurveTo(L - b, 0.68, L - 0.28, 0.76);
  body.quadraticCurveTo(1.5, 0.9, 1.0, 0.93);
  body.lineTo(-1.75, 0.95);
  body.quadraticCurveTo(-L + b, 0.95, -L + b, 0.72);
  body.closePath();
  extrude(body, w, b, paint);

  const cabin = new THREE.Shape();
  cabin.moveTo(1.12, 0.9);
  cabin.quadraticCurveTo(0.6, 1.36, 0.15, h - 0.11);
  cabin.lineTo(-1.0, h - 0.11);
  cabin.quadraticCurveTo(-1.7, 1.32, -1.92, 0.9);
  cabin.closePath();
  extrude(cabin, w * 0.86, 0.06, dark);
  const roof = new THREE.Shape();
  roof.moveTo(0.14, h - 0.07);
  roof.lineTo(-1.02, h - 0.07);
  roof.lineTo(-1.02, h - 0.035);
  roof.lineTo(0.14, h - 0.035);
  roof.closePath();
  extrude(roof, w * 0.8, 0.034, paint);

  const part = (pw, ph, pd, material, x, y, z) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(pw, ph, pd), material);
    mesh.position.set(x, y, z);
    car.add(mesh);
  };
  const head = hero ? glow("#fff4d6", 2.2) : mat("#f4f5f2");
  const tail = hero ? glow("#e2231a", 1.5) : mat("#a3494a");
  part(w * 0.8, 0.05, 0.05, head, 0, 0.67, L - 0.05);
  part(w * 0.8, 0.06, 0.05, tail, 0, 0.8, -L + 0.03);

  const wheels = [];
  for (const side of [-1, 1])
    for (const z of [-axle, axle]) {
      const hub = new THREE.Group(); // yaw = steering
      hub.position.set(side * (w / 2 - 0.17), 0.33, z);
      const roll = new THREE.Group();
      const t = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.22, 32), tyre);
      const r = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.21, 0.235, 6), rim);
      t.rotation.z = r.rotation.z = Math.PI / 2;
      t.castShadow = true;
      roll.add(t, r);
      hub.add(roll);
      car.add(hub);
      wheels.push({ hub, roll });
    }
  car.userData.wheels = wheels;
  return car;
}
const hero = vehicle(COLOR.hero, true);
scene.add(hero);

// ---------------------------------------------------------------- shared basement
const hole = { x0: lift.x, x1: lift.x + lift.w, y0: lift.y, y1: lift.y + lift.d };
const inner = deck.inside_walls;
const exc = deck.excavation;
const platform = new THREE.Group();
scene.add(platform);
{
  solid(hole.x0 + 0.04, hole.x1 - 0.04, hole.y0 + 0.04, hole.y1 - 0.04, -0.2, 0, mat("#8fa1ab", { metalness: 0.2, roughness: 0.6 }), platform);
  const edge = glow(COLOR.accent, 1.1);
  for (const [a, b2, c, d2] of [
    [hole.x0 + 0.02, hole.x0 + 0.16, hole.y0 + 0.02, hole.y1 - 0.02],
    [hole.x1 - 0.16, hole.x1 - 0.02, hole.y0 + 0.02, hole.y1 - 0.02],
  ])
    solid(a, b2, c, d2, -0.1, 0.015, edge, platform);
}

function basement(cutX) {
  const x0 = Math.max(exc.x, cutX);
  solid(x0, exc.x + exc.w, exc.y, exc.y + exc.d, B1 - 0.35, B1, M.floor);
  const wallTop = FILM === "arrival" ? -0.3 : 0;
  // The basement film is seen from the high-px side, so that wall is cut down to a kerb.
  const near = inner.x + inner.w;
  const nearTop = FILM === "arrival" ? wallTop : B1 + 0.18;
  solid(near, exc.x + exc.w, exc.y, exc.y + exc.d, B1, nearTop, M.white);
  for (const [a, b2, c, d2] of [
    [x0, near, exc.y, inner.y],
    [x0, near, inner.y + inner.d, exc.y + exc.d],
    ...(cutX < exc.x ? [[exc.x, inner.x, exc.y, exc.y + exc.d]] : []),
  ])
    solid(a, b2, c, d2, B1, wallTop, M.white);
  for (const c of deck.columns) if (c.x >= cutX) rectSolid(c, B1, c.cx > near - 0.5 ? nearTop + 0.02 : wallTop, M.concrete);

  const line = mat("#f2f5f6");
  for (const b of option.bays) {
    const entryY = b.path.at(-2)[1];
    const closed = entryY > b.cy ? b.y : b.y + b.d;
    for (const x of [b.x, b.x + b.w]) solid(x - 0.035, x + 0.035, b.y, b.y + b.d, B1, B1 + 0.014, line);
    solid(b.x, b.x + b.w, closed - 0.035, closed + 0.035, B1, B1 + 0.014, line);
    if (b.id === HERO_BAY) continue;
    const car = vehicle(COLOR.parked);
    car.position.copy(at(b.cx, b.cy, B1 + 0.01));
    scene.add(car);
  }
}

function shaft(top, z0, openSide = null) {
  const steel = mat("#33434e", { metalness: 0.4, roughness: 0.45 });
  for (const j of deck.jambs) {
    const open = j === openSide; // the jamb between the car and the camera is drawn as a frame only
    if (!open) rectSolid(j, z0, top, glass(0.16));
    for (const y of open ? [j.y, j.y + j.d - 0.14] : [j.y, j.y + j.d / 2 - 0.07, j.y + j.d - 0.14])
      solid(j.x + 0.05, j.x + 0.2, y, y + 0.14, z0, top, steel);
    if (!open || FILM === "arrival") solid(j.x + 0.05, j.x + 0.2, j.y, j.y + j.d, top, top + 0.14, steel);
  }
}

// Route: unlit strip ahead of the car, removed behind it.
function routeStrip(points, z, width = 0.16) {
  const strips = [];
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]];
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(1, 0.012, 1), glow(COLOR.accent, 1.3));
    scene.add(mesh);
    strips.push({ a, b, mesh });
  }
  return (leg, k) =>
    strips.forEach(({ a, b, mesh }, i) => {
      mesh.visible = i >= leg && !(i === leg && k > 0.995);
      if (!mesh.visible) return;
      const s = i === leg ? k : 0;
      const p = [a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s];
      mesh.position.copy(at((p[0] + b[0]) / 2, (p[1] + b[1]) / 2, z));
      mesh.scale.set(Math.abs(p[0] - b[0]) + width, 1, Math.abs(p[1] - b[1]) + width);
    });
}

// ---------------------------------------------------------------- motion helpers
const clamp01 = (v) => Math.min(1, Math.max(0, v));
const smooth = (v) => ((v = clamp01(v)), v * v * v * (v * (v * 6 - 15) + 10));
// Constant cruise speed with eased start and stop; rolling=true enters already at speed.
function drive(distance, speed, ramp, rolling = false) {
  const area = (u) => ramp * (u ** 3 - u ** 4 / 2); // integral of smoothstep
  const dur = distance / speed + (rolling ? ramp / 2 : ramp);
  return {
    dur,
    at(t) {
      t = Math.min(dur, Math.max(0, t));
      const left = dur - t;
      let s;
      if (left < ramp) s = distance - speed * area(left / ramp);
      else if (rolling) s = speed * t;
      else if (t < ramp) s = speed * area(t / ramp);
      else s = speed * (t - ramp / 2);
      return s / distance;
    },
  };
}
function timeline(steps) {
  let start = 0;
  for (const s of steps) {
    s.start = start;
    start += s.dur;
  }
  steps.total = start;
  return steps;
}
// Catmull-Rom camera keys give one continuous move with no visible cuts.
function cameraPath(keys) {
  const pos = new THREE.Vector3(), look = new THREE.Vector3();
  const hermite = (p0, p1, p2, p3, t0, t1, t2, t3, t) => {
    const h = t2 - t1, u = (t - t1) / h;
    const m1 = t1 === t0 ? 0 : ((p2 - p0) / (t2 - t0)) * h;
    const m2 = t3 === t2 ? 0 : ((p3 - p1) / (t3 - t1)) * h;
    return (2 * u ** 3 - 3 * u ** 2 + 1) * p1 + (u ** 3 - 2 * u ** 2 + u) * m1 + (3 * u ** 2 - 2 * u ** 3) * p2 + (u ** 3 - u ** 2) * m2;
  };
  return (t) => {
    t = Math.min(keys.at(-1).t, Math.max(0, t));
    let i = 1;
    while (i < keys.length - 1 && t > keys[i].t) i++;
    const [k0, k1, k2, k3] = [keys[Math.max(0, i - 2)], keys[i - 1], keys[i], keys[Math.min(keys.length - 1, i + 1)]];
    for (const [out, f] of [[pos, "pos"], [look, "look"]])
      for (const [c, n] of ["x", "y", "z"].entries())
        out[n] = hermite(k0[f][c], k1[f][c], k2[f][c], k3[f][c], k0.t, k1.t, k2.t, k3.t, t);
    camera.position.copy(pos);
    camera.lookAt(look);
  };
}
function poseWheels(travel, steer) {
  for (const { hub, roll } of hero.userData.wheels) {
    hub.rotation.y = steer;
    roll.rotation.x = travel / 0.33;
  }
}

// ---------------------------------------------------------------- film 1: arrival
function arrival() {
  // Section plane just inside the lift's outer jamb: everything nearer the camera is removed.
  const CUT = lift.x - 0.01;
  const W1 = 24, Y0 = -13.5, Y1 = 42, BASE = -5.2;
  const road = model.streets.find((s) => s.side === "NORTH");
  const r0 = Math.max(Y0, road.y), r1 = road.y + road.d;

  // ground block, sectioned
  const soil = (x0, x1, y0, y1, top) => {
    solid(x0, x1, y0, y1, BASE, -2.2, M.subsoil);
    solid(x0, x1, y0, y1, -2.2, top, M.soil);
  };
  soil(CUT, W1, Y0, exc.y, -0.25);
  soil(CUT, W1, exc.y + exc.d, Y1, -0.25);
  soil(exc.x + exc.w, W1, exc.y, exc.y + exc.d, -0.25);
  solid(CUT, W1, exc.y, exc.y + exc.d, BASE, B1 - 0.35, M.subsoil);
  // surfaces
  solid(CUT, W1, Y0, r0, -0.25, 0, M.path);
  solid(CUT, W1, r0, r1, -0.25, -0.1, M.road);
  solid(CUT, W1, r1, 0.6, -0.25, 0, M.path);
  solid(CUT, W1, 0.6, exc.y, -0.25, 0, M.lawn);
  solid(CUT, W1, exc.y + exc.d, Y1, -0.25, 0, M.lawn);
  solid(exc.x + exc.w, W1, exc.y, exc.y + exc.d, -0.25, 0, M.lawn);
  for (let x = CUT + 1; x < W1; x += 4) solid(x, Math.min(W1, x + 2), (r0 + r1) / 2 - 0.07, (r0 + r1) / 2 + 0.07, -0.1, -0.088, M.white);
  // driveway, continuous to the lift sill
  const dr = deck.ground_driveway;
  solid(dr.x, dr.x + dr.w, r1 - 0.02, lift.y, -0.24, 0.02, mat("#8b979f"));
  // ground slab with the lift opening
  const slab = M.white;
  solid(CUT, exc.x + exc.w, exc.y, hole.y0, -0.3, 0.01, slab);
  solid(hole.x1, exc.x + exc.w, hole.y0, hole.y1, -0.3, 0.01, slab);
  solid(CUT, exc.x + exc.w, hole.y1, exc.y + exc.d, -0.3, 0.01, slab);
  basement(CUT);

  // building
  const b = model.building;
  const [bx0, bx1, by0, by1] = [b.x, b.x + b.width, b.y, b.y + b.depth];
  const pane = glass(0.5, "#8fb6c9");
  const warm = mat("#e7d8c0");
  const floors = model.levels.filter((l) => l.elevation_m >= 2 && l.elevation_m < b.roof_top_m - 1);
  for (const l of floors) {
    const z = l.elevation_m, top = z + l.height_m;
    solid(bx0, bx1, by0, by1, z - 0.25, z + 0.05, M.white);
    solid(bx0 + 1.1, bx1 - 0.5, by0 + 1.5, by1 - 0.6, z + 0.05, top - 0.25, warm);
    solid(bx0 + 0.95, bx1 - 0.4, by0 + 1.35, by1 - 0.5, z + 0.05, top - 0.25, pane);
    solid(bx0 + 0.04, bx1 - 0.04, by0 + 0.04, by0 + 0.1, z + 0.05, z + 1.05, glass(0.35));
    solid(bx0 + 0.04, bx0 + 0.1, by0 + 0.04, by1 - 0.04, z + 0.05, z + 1.05, glass(0.35));
    for (let i = 0; i < 9; i++) {
      const y = by0 + 2.4 + i * 2.75;
      solid(bx0 + 0.7, bx0 + 0.96, y, y + 0.9, z + 0.05, top - 0.25, M.white);
    }
    for (const x of [bx0 + 1, bx0 + 5.4, bx1 - 1.4]) solid(x, x + 0.9, by0 + 1.15, by0 + 1.36, z + 0.05, top - 0.25, M.white);
  }
  solid(bx0, bx1, by0, by1, b.roof_top_m - 0.3, b.roof_top_m, M.white);
  // ground floor: lobby behind the vehicle zone
  const wallX = deck.jambs.reduce((m, j) => Math.max(m, j.x + j.w), 0) + 0.35;
  solid(wallX, wallX + 0.2, by0 + 0.4, by1, 0, 2.55, M.white);
  solid(wallX + 0.2, bx1 - 0.4, by0 + 0.4, by0 + 0.5, 0, 2.55, pane);
  solid(wallX + 0.6, bx1 - 0.8, by0 + 2.4, by1 - 0.6, 0, 2.55, warm);
  solid(hole.x0 + 1.4, wallX, hole.y1 + 0.5, hole.y1 + 0.7, 0, 2.55, M.white);

  shaft(2.5, B1, deck.jambs.reduce((m, j) => (j.x < m.x ? j : m)));
  const signalRed = glow("#e5372b", 2), signalGreen = glow("#28c76f", 2);
  const signal = solid(dr.x, dr.x + dr.w, lift.y - 0.12, lift.y, 2.26, 2.42, signalRed);

  // street trees, west of the driveway so nothing hides the car
  const leaf = mat("#8fb07f", { roughness: 1 });
  for (const [x, y, s] of [[9.5, -0.9, 1], [15.6, -0.9, 1.15], [21.5, -0.9, 0.95], [19.5, 8, 1.2], [20.5, 18, 1], [19.6, 28, 1.25]]) {
    solid(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0, 1.9 * s, mat("#8a7462"));
    for (const [dx, dy, z, r] of [[0, 0, 3, 1.35], [0.6, 0.4, 2.5, 0.95], [-0.6, -0.3, 2.6, 1]]) {
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r * s, 4), leaf);
      m.position.copy(at(x + dx * s, y + dy * s, z * s));
      m.castShadow = m.receiveShadow = true;
      scene.add(m);
    }
  }
  for (let x = wallX + 1; x < bx1; x += 0.95) {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 3), leaf);
    m.position.copy(at(x, 4.4, 0.35));
    m.castShadow = true;
    scene.add(m);
  }

  const [p0, p1, p2] = dr.entry_path;
  const approach = drive(p1[1] - p0[1], 2.9, 1.3, true);
  const board = drive(p2[1] - p1[1], 2.3, 1.0);
  const steps = timeline([
    { id: "approach", dur: approach.dur, n: 1, text: "Drives straight in from the street" },
    { id: "hold", dur: 1.0, n: 2, text: "Waits for the lift" },
    { id: "board", dur: board.dur, n: 2, text: "Rolls straight onto the lift" },
    { id: "settle", dur: 0.5, n: 2, text: "Rolls straight onto the lift" },
    { id: "lower", dur: 4.2, n: 3, text: "Lowers 3.2 m to the basement" },
    { id: "end", dur: 1.9, n: 4, text: "Arrives at B1, no ramp needed" },
  ]);
  const [ap, , bo, , lo, en] = steps;
  const strip = routeStrip([p0, p2], 0.035);
  const eye = cameraPath([
    { t: 0, pos: [62, 25, -70], look: [2.5, 10.5, -9] },
    { t: 1.1, pos: [58, 22.5, -63], look: [2.6, 8.9, -10] },
    { t: ap.dur + 0.5, pos: [38, 11.5, -33], look: [4, 1.2, -12.2] },
    { t: lo.start, pos: [30.5, 6.2, -20], look: [4.5, -0.3, -9.6] },
    { t: en.start, pos: [28, 3.6, -15.5], look: [4.5, -1.3, -8.2] },
    { t: steps.total, pos: [27.4, 3.3, -14.6], look: [4.5, -1.35, -7.8] },
  ]);
  return {
    steps,
    draw(t, step, u) {
      let y = p2[1], z = 0;
      if (step.id === "approach") y = p0[1] + (p1[1] - p0[1]) * approach.at(u);
      if (step.id === "hold") y = p1[1];
      if (step.id === "board") y = p1[1] + (p2[1] - p1[1]) * board.at(u);
      if (step.id === "lower") z = B1 * smooth(u / step.dur);
      if (step.id === "end") z = B1;
      platform.position.y = z + 0.012;
      hero.position.copy(at(p0[0], y, z + 0.02));
      // the carriageway sits 0.1 m below the crossover
      if (z === 0) hero.position.y -= 0.12 * (1 - smooth((y - (r1 - 2.3)) / 1.2));
      poseWheels(y - p0[1], 0);
      strip(0, clamp01((y - p0[1]) / (p2[1] - p0[1])));
      signal.material = t > bo.start - 0.45 && t < lo.start ? signalGreen : signalRed;
      eye(t);
    },
  };
}

// ---------------------------------------------------------------- film 2: basement
function parkingRun() {
  const frame = 2.6;
  const ground = M.path;
  const [gx0, gx1, gy0, gy1] = [exc.x - frame, exc.x + exc.w, exc.y - frame - 3, exc.y + exc.d + frame];
  for (const [a, b, c, d] of [
    [gx0, gx1, gy0, exc.y],
    [gx0, gx1, exc.y + exc.d, gy1],
    [gx0, exc.x, exc.y, exc.y + exc.d],
  ])
    solid(a, b, c, d, B1 - 0.35, -0.02, ground);
  basement(-99);
  shaft(0.1, B1, deck.jambs.reduce((m, j) => (j.x > m.x ? j : m)));
  const dr = deck.ground_driveway;
  solid(dr.x, dr.x + dr.w, gy0, lift.y, -0.02, 0.012, mat("#8b979f"));

  const bay = option.bays.find((b) => b.id === HERO_BAY);
  const target = rectSolid(bay, B1 + 0.001, B1 + 0.01, glow(COLOR.accent, 0.55));
  const path = bay.path;
  const legs = path.slice(1).map((b, i) => {
    const a = path[i];
    const lateral = a[0] !== b[0];
    const dist = Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);
    return { a, b, lateral, dist, run: drive(dist, lateral ? 3.2 : 3.6, 1.1) };
  });
  const text = ["Drives straight out of the lift", "Slides sideways along the aisle", `Straight into bay ${HERO_BAY}`];
  const list = [{ id: "land", dur: 1.5, n: 1, text: "Lift arrives at B1" }, { id: "rest", dur: 0.45, n: 1, text: "Lift arrives at B1" }];
  legs.forEach((leg, i) => {
    if (i) list.push({ id: "steer", dur: 0.75, leg: i, n: i + 2, text: leg.lateral ? "Wheels turn 90°, the car does not" : text[i] });
    list.push({ id: "leg", dur: leg.run.dur, leg: i, n: i + 2, text: text[i] });
  });
  list.push({ id: "end", dur: 1.9, n: legs.length + 1, text: `Parked in ${HERO_BAY}` });
  const steps = timeline(list);
  const strip = routeStrip(path, B1 + 0.022, 0.2);
  const T = steps.total;
  const eye = cameraPath([
    { t: 0, pos: [-27, 35.5, -9.5], look: [-0.9, -3.2, -1.3] },
    { t: 4.2, pos: [-29, 37, -5.5], look: [-1.7, -3.2, 0] },
    { t: T - 5.5, pos: [-30, 36, 0], look: [-1.6, -3.2, 0.9] },
    { t: T - 1.2, pos: [-29, 30, 4], look: [-2.3, -3.2, 3] },
    { t: T, pos: [-28.8, 29.5, 4.2], look: [-2.4, -3.2, 3.1] },
  ]);
  return {
    steps,
    draw(t, step, u) {
      let p = path[0], z = B1, leg = 0, k = 0, steer = 0, travel = 0;
      const end = (i) => (legs[i]?.lateral ? Math.PI / 2 : 0);
      if (step.id === "land") z = B1 * (0.45 + 0.55 * Math.sin((clamp01(u / step.dur) * Math.PI) / 2));
      if (step.id === "leg") {
        leg = step.leg;
        k = legs[leg].run.at(u);
        const { a, b } = legs[leg];
        p = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
        steer = end(leg);
        travel = k * legs[leg].dist;
      }
      if (step.id === "steer") {
        leg = step.leg;
        p = legs[leg].a;
        const s = smooth(u / step.dur);
        steer = end(leg - 1) + (end(leg) - end(leg - 1)) * s;
      }
      if (step.id === "end") {
        leg = legs.length;
        p = path.at(-1);
      }
      platform.position.y = z + 0.012;
      hero.position.copy(at(p[0], p[1], z + 0.02));
      const sign = legs[leg]?.lateral ? Math.sign(legs[leg].a[0] - legs[leg].b[0]) : 1;
      poseWheels(travel * sign, steer);
      strip(leg, k);
      target.material.emissiveIntensity = 0.5 + 0.18 * Math.sin(t * 3.2);
      eye(t);
    },
  };
}

// ---------------------------------------------------------------- output
const film = FILM === "arrival" ? arrival() : parkingRun();
const composer = new EffectComposer(
  renderer,
  new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 4 }),
);
composer.addPass(new RenderPass(scene, camera));
const ao = new GTAOPass(scene, camera, 16, 16);
ao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.4, thickness: 1.2, scale: 1.15, samples: 24 });
ao.blendIntensity = 0.9;
composer.addPass(ao);
composer.addPass(new OutputPass());

const stage = document.getElementById("stage");
const ratio = Number(query.get("ratio")) || Math.min(devicePixelRatio, 2);
function resize() {
  const w = stage.clientWidth, h = Math.round((w * 9) / 16);
  renderer.setPixelRatio(ratio);
  renderer.setSize(w, h, false);
  composer.setPixelRatio(ratio);
  composer.setSize(w, h);
}
addEventListener("resize", resize);
resize();

const ui = {
  n: document.querySelector("#caption b"),
  text: document.querySelector("#caption span"),
  fade: document.getElementById("fade"),
};
const duration = film.steps.total;
function seek(t) {
  t = Math.min(duration, Math.max(0, t));
  const step = film.steps.findLast((s) => t >= s.start);
  film.draw(t, step, t - step.start);
  ui.n.textContent = step.n;
  ui.text.textContent = step.text;
  ui.fade.style.opacity = Math.max(1 - t / 0.35, 1 - (duration - t) / 0.45, 0);
  composer.render();
}
window.film = { duration, seek, steps: film.steps.map(({ id, start, dur }) => ({ id, start, dur })), hero, camera };
seek(0);
if (!query.has("manual")) {
  const t0 = performance.now();
  renderer.setAnimationLoop(() => seek(((performance.now() - t0) / 1000) % duration));
}
