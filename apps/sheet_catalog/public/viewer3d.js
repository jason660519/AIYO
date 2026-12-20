import { createParking } from "./parking.js";
import { buildGroundCourt } from "./ground_parking.js";
import { LAYERS as EXISTING_LAYERS, buildExistingSite, placeWebOdm } from "./existing_site.js";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";

const SYSTEMS = [
  { id: "site", label: "Site & Neighbours", color: "#64748b" },
  { id: "existing", label: "Existing Site (Point Cloud)", color: "#16a34a" },
  { id: "parking", label: "B1 Excavation & EV Parking", color: "#0284c7" },
  { id: "structure", label: "Structure & Transfer Beam", color: "#475569" },
  { id: "core", label: "Dual-Stair Core & Lift", color: "#dc2626" },
  { id: "slabs", label: "Floor Slabs & Setbacks", color: "#0f766e" },
  { id: "facade", label: "Glazing, Balconies & Louvers", color: "#0891b2" },
  { id: "envelope", label: "Control Envelope (Height/Setbacks)", color: "#b44926" },
];

const state = {
  fixtures: [],
  activeFixture: "sample_g9",
  model: null,
  parkingOption: "option_b_15",
  visible: new Map(SYSTEMS.map((s) => [s.id, true])),
  isolated: null,
  sectionEnabled: false,
  cutMode: "plan",
  cutPct: 55,
  sunHour: 10.5,
  sunPlaying: false,
  showLabels: true,
  liftMotion: true,
  activePreset: "overview",
  webodmEnabled: false,
  webodmOpacity: 0.72,
  webodmYOffset: 0,
  webodmBaseY: 0,
  webodmGroup: null,
  webodmUrl: null,
  existingLayers: new Map(EXISTING_LAYERS.map((l) => [l.id, l.on])),
  show: new Map(),
  showGroups: new Map(),
  existing: null,
  hoveredLevel: null,
  cameraAnim: null,
  centerX: 8.6,
  centerY: 19.2,
};

const els = {
  canvas: document.getElementById("viewport3d"),
  calloutLayer: document.getElementById("callout-layer"),
  fixtureSelect: document.getElementById("fixture-select"),
  isoBanner: document.getElementById("isolation-banner"),
  isoName: document.getElementById("iso-name"),
  btnExitIso: document.getElementById("btn-exit-isolate"),
  btnResetLayers: document.getElementById("btn-reset-layers"),
  systemsList: document.getElementById("systems-list"),
  webodmRow: document.getElementById("webodm-row"),
  chkWebodm: document.getElementById("chk-webodm"),
  webodmStatus: document.getElementById("webodm-status"),
  webodmOpacity: document.getElementById("webodm-opacity"),
  webodmYOffset: document.getElementById("webodm-y-offset"),
  existingBox: document.getElementById("existing-box"),
  existingLayers: document.getElementById("existing-layers"),
  showBox: document.getElementById("show-box"),
  showList: document.getElementById("show-list"),
  existingMeta: document.getElementById("existing-meta"),
  chkSection: document.getElementById("chk-section"),
  cutSlider: document.getElementById("cut-slider"),
  cutReadout: document.getElementById("cut-readout"),
  sunSlider: document.getElementById("sun-slider"),
  sunReadout: document.getElementById("sun-readout"),
  sunMeta: document.getElementById("sun-meta"),
  btnSunPlay: document.getElementById("btn-sun-play"),
  parkingMeta: document.getElementById("parking-meta"),
  chkLabels: document.getElementById("chk-labels"),
  chkMotion: document.getElementById("chk-motion"),
  inspectCard: document.getElementById("inspect-card"),
  levelsList: document.getElementById("levels-list"),
  metricsList: document.getElementById("metrics-list"),
  btnDownloadGlb: document.getElementById("btn-download-glb"),
  cameraBar: document.getElementById("camera-bar"),
  hudCompassNeedle: document.getElementById("hud-compass-needle"),
  hudCompassLabel: document.getElementById("hud-compass-label"),
  toast: document.getElementById("toast"),
};

let toastTimer = null;
function toast(msg) {
  els.toast.textContent = msg;
  els.toast.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => els.toast.classList.add("hidden"), 2600);
}

// Three.js renderer, scene, lights
const renderer = new THREE.WebGLRenderer({
  canvas: els.canvas,
  antialias: true,
  powerPreference: "high-performance",
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.localClippingEnabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.background = new THREE.Color("#dbe5ec");
scene.fog = new THREE.Fog("#dbe5ec", 95, 240);

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.4, 420);
camera.position.set(42, 34, 48);

const controls = new OrbitControls(camera, els.canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 8;
controls.maxDistance = 160;
controls.target.set(0, 12, 0);
controls.addEventListener("start", () => {
  state.cameraAnim = null;
});

// Hemisphere + ambient fill
const hemiLight = new THREE.HemisphereLight("#f4f9ff", "#8d9aa1", 0.92);
hemiLight.position.set(0, 80, 0);
scene.add(hemiLight);

// Shadow-casting solar light (Penrith June 21)
const sunLight = new THREE.DirectionalLight("#fff5e2", 1.85);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 5;
sunLight.shadow.camera.far = 160;
sunLight.shadow.camera.left = -45;
sunLight.shadow.camera.right = 45;
sunLight.shadow.camera.top = 50;
sunLight.shadow.camera.bottom = -40;
sunLight.shadow.bias = -0.0006;
scene.add(sunLight);

// Subtle bounce light from south-west
const fillLight = new THREE.DirectionalLight("#cfe4f2", 0.42);
fillLight.position.set(-30, 18, 35);
scene.add(fillLight);

// Global clipping plane shared across building materials
const clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 999);
const cutFrame = new THREE.Mesh(
  new THREE.PlaneGeometry(56, 56),
  new THREE.MeshBasicMaterial({
    color: "#06b6d4",
    transparent: true,
    opacity: 0.14,
    side: THREE.DoubleSide,
    depthWrite: false,
  }),
);
cutFrame.visible = false;
scene.add(cutFrame);

const cutBorder = new THREE.LineSegments(
  new THREE.EdgesGeometry(new THREE.PlaneGeometry(56, 56)),
  new THREE.LineBasicMaterial({ color: "#0891b2", transparent: true, opacity: 0.75 }),
);
cutFrame.add(cutBorder);

// Scene root groups
const worldRoot = new THREE.Group();
worldRoot.name = "aiyo_building_world";
scene.add(worldRoot);

const systemGroups = new Map();
for (const sys of SYSTEMS) {
  const g = new THREE.Group();
  g.name = `system_${sys.id}`;
  systemGroups.set(sys.id, g);
  worldRoot.add(g);
}

const hoverHighlight = new THREE.Mesh(
  new THREE.BoxGeometry(1, 0.28, 1),
  new THREE.MeshBasicMaterial({
    color: "#14b8a6",
    transparent: true,
    opacity: 0.42,
    depthWrite: false,
  }),
);
hoverHighlight.visible = false;
worldRoot.add(hoverHighlight);

const webodmAnchor = new THREE.Group();
webodmAnchor.name = "webodm_drone_mesh";
scene.add(webodmAnchor);

// Map-grid anchor (UTM axes): rotated by -grid convergence so grid content lands on true north.
const geoAnchor = new THREE.Group();
geoAnchor.name = "existing_site_grid";
scene.add(geoAnchor);

// Track dynamic animated parts, pickable meshes, callouts, and level slabs
let animatedLiftCar = null;
let parking;
let pickables = [];
let callouts = [];
let levelMetaMap = new Map();
let originalMaterials = new Map();
let gltfLoader = null;
let dracoLoader = null;

// Canonical right-handed geographic mapping (verified against design_parameters.json):
//   local frame: px = 0 is EAST (60 Union Rd, townhouses), px = frontage is WEST (66 Union Rd, apartments),
//                py = 0 is NORTH frontage (Union Rd), py increases SOUTH toward rear (Vista St).
//   Three.js world: +X = EAST, -X = WEST, +Y = UP, -Z = NORTH, +Z = SOUTH.
//   The parent applies the site rotation once. Geographic sun and drone mesh stay in world space.
function sitePoint(px, py, z = 0) {
  return new THREE.Vector3(-(px - state.centerX), z, py - state.centerY);
}

function makeClipMat(params) {
  const mat = new THREE.MeshStandardMaterial({
    ...params,
    clippingPlanes: [clipPlane],
    clipShadows: true,
  });
  return mat;
}

function makeBox(w, h, d, mat, meta = null) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = !mat.transparent;
  mesh.receiveShadow = true;
  if (meta) {
    mesh.userData.inspect = meta;
    pickables.push(mesh);
  }
  return mesh;
}

function clearGroup(group) {
  const removed = new Set();
  group.traverse((obj) => {
    removed.add(obj);
    obj.material?.map?.dispose();
    if (obj.geometry) {
      obj.geometry.dispose();
    }
    if (obj.material) {
      if (Array.isArray(obj.material)) {
        obj.material.forEach((m) => m.dispose());
      } else {
        obj.material.dispose();
      }
    }
  });
  pickables = pickables.filter((m) => !removed.has(m));
  group.clear();
}

function chainVisible(obj) {
  for (let o = obj; o; o = o.parent) if (!o.visible) return false;
  return true;
}

function addCallout(text, worldPos, systemId, variant = "", layer = null) {
  const div = document.createElement("div");
  div.className = "callout-pill" + (variant ? ` ${variant}` : "");
  div.textContent = text;
  els.calloutLayer.appendChild(div);
  callouts.push({ el: div, pos: worldPos.clone(), systemId, layer });
}

function clearCallouts() {
  els.calloutLayer.replaceChildren();
  callouts = [];
}

function buildParkingBays(group, deck, key) {
  let container = group.getObjectByName("b1_bay_container");
  if (!container) {
    container = new THREE.Group();
    container.name = "b1_bay_container";
    group.add(container);
  }
  clearGroup(container);
  const option = deck.options[key];
  parking = createParking(container, deck, option, {
    box: makeBox,
    mat: makeClipMat,
    point: sitePoint,
    clipPlane,
    focus() {
      if (state.activePreset !== "b1") applyCameraPreset("b1");
    },
  });
  document.querySelectorAll("[data-parking]").forEach((btn) => {
    btn.textContent = deck.options[btn.dataset.parking].count + " bays";
  });
  const gaps = deck.ground_driveway.side_gaps_m;
  const toward = deck.ground_driveway.side === "EAST" ? "60" : "66";
  document.getElementById("west-gaps").textContent = gaps
    ? `To ${toward} boundary · Paving ${gaps.paving.toFixed(2)} m · EV ${gaps.car.toFixed(2)} m · Lift jamb ${gaps.jamb.toFixed(3)} m`
    : "";
  els.parkingMeta.textContent = deck.vehicle
    ? `${deck.ground_driveway.w.toFixed(2)} m straight entry · Lift only · ` + option.clearance
    : "Generic test layout · static";
}

function parkingView() {
  return state.activePreset === "b1" || state.activePreset === "ground";
}

function buildSceneFromModel(data) {
  state.model = data;
  showInspect(null);
  worldRoot.rotation.y = THREE.MathUtils.degToRad(data.compass.approx_bearing_deg);
  worldRoot.updateMatrixWorld(true);
  pickables = [];
  levelMetaMap.clear();
  originalMaterials.clear();
  animatedLiftCar = null;
  parking = null;
  clearCallouts();
  for (const g of systemGroups.values()) {
    clearGroup(g);
  }
  clearGroup(geoAnchor);
  state.existing = null;

  const { site, building, levels, b1_parking, ground_parking, neighbours, streets = [] } = data;
  state.centerX = site.frontage_m / 2;
  state.centerY = site.depth_m / 2;

  // =========================================================================
  // STEP 0 (MANDATORY FIRST): GROUND, COMPASS ROSE (N/S/E/W), SURROUNDING STREETS
  // =========================================================================
  const gSite = systemGroups.get("site");
  const groundMat = makeClipMat({ color: "#cbd5da", roughness: 0.95, metalness: 0.0 });
  const lift = b1_parking?.car_lift;
  function opening() {
    const x = state.centerX - lift.x,
      y = state.centerY - lift.y;
    return new THREE.Path([
      new THREE.Vector2(x, y),
      new THREE.Vector2(x - lift.w, y),
      new THREE.Vector2(x - lift.w, y - lift.d),
      new THREE.Vector2(x, y - lift.d),
    ]);
  }
  const groundShape = new THREE.Shape([
    new THREE.Vector2(-90, -90),
    new THREE.Vector2(90, -90),
    new THREE.Vector2(90, 90),
    new THREE.Vector2(-90, 90),
  ]);
  if (lift) groundShape.holes.push(opening());
  const ground = new THREE.Mesh(new THREE.ShapeGeometry(groundShape), groundMat);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.08;
  ground.receiveShadow = true;
  gSite.add(ground);

  // 3D Ground Compass Rose (placed clearly on North-East side)
  const roseCenter = sitePoint(-17.5, 1.5, 0.14);

  const arrowConfigs = [
    [new THREE.Vector3(0, 0, -1), 0xb44926, "N"],
    [new THREE.Vector3(0, 0, 1), 0x475569, "S"],
    [new THREE.Vector3(1, 0, 0), 0x0f766e, "E"],
    [new THREE.Vector3(-1, 0, 0), 0x0f766e, "W"],
  ];
  for (const [dir, hex, lbl] of arrowConfigs) {
    dir.applyAxisAngle(THREE.Object3D.DEFAULT_UP, -worldRoot.rotation.y);
    gSite.add(new THREE.ArrowHelper(dir, roseCenter, 7.2, hex, 1.8, 1.1));
    const tipPos = roseCenter.clone().addScaledVector(dir, 8.8);
    addCallout(lbl, new THREE.Vector3(tipPos.x, 1.0, tipPos.z), "site", hex === 0xb44926 ? "hold" : "");
  }

  // Surrounding streets (Union Rd NORTH, Vista St SOUTH, Worth St EAST)
  const roadMat = makeClipMat({ color: "#4e5c64", roughness: 0.92, metalness: 0.0 });
  const pathMat = makeClipMat({ color: "#d6d3c9", roughness: 0.9, metalness: 0.0 });
  for (const st of streets) {
    const road = makeBox(st.w, 0.09, st.d, roadMat, {
      title: st.name,
      detail: `Surrounding street (${st.side} side of 64 Union Rd)`,
      sheet_id: "A-040",
    });
    road.position.copy(sitePoint(st.x + st.w / 2, st.y + st.d / 2, -0.02));
    road.userData.synthetic = true;
    gSite.add(road);

    // Subtle footpath border on street edges
    if (st.w > st.d) {
      for (const dy of [-st.d / 2 - 0.85, st.d / 2 + 0.85]) {
        const fp = makeBox(st.w, 0.12, 1.5, pathMat);
        fp.position.copy(sitePoint(st.x + st.w / 2, st.y + st.d / 2 + dy, -0.01));
        fp.userData.synthetic = true;
        gSite.add(fp);
      }
    } else {
      for (const dx of [-st.w / 2 - 0.85, st.w / 2 + 0.85]) {
        const fp = makeBox(1.5, 0.12, st.d, pathMat);
        fp.position.copy(sitePoint(st.x + st.w / 2 + dx, st.y + st.d / 2, -0.01));
        fp.userData.synthetic = true;
        gSite.add(fp);
      }
    }
    const labelPy = st.y + st.d / 2;
    const labelPx = st.side === "EAST" ? st.x + st.w / 2 : site.frontage_m / 2;
    addCallout(st.name, sitePoint(labelPx, labelPy, 0.85), "site");
  }

  // Site lot polygon: Shape rotated -PI/2 maps (sx, sy) -> world (sx, 0, -sy)
  // To match toWorld: sx = -(vx - centerX), sy = -(vy - centerY) -> world_z = -sy = +(vy - centerY)
  const lotShape = new THREE.Shape();
  site.vertices.forEach(([vx, vy], idx) => {
    const sx = -(vx - state.centerX);
    const sy = -(vy - state.centerY);
    if (idx === 0) lotShape.moveTo(sx, sy);
    else lotShape.lineTo(sx, sy);
  });
  lotShape.closePath();
  if (lift) lotShape.holes.push(opening());
  const lotGeo = new THREE.ShapeGeometry(lotShape);
  const lotMat = makeClipMat({ color: "#dce6dc", roughness: 0.9, metalness: 0.0 });
  const lotMesh = new THREE.Mesh(lotGeo, lotMat);
  lotMesh.rotation.x = -Math.PI / 2;
  lotMesh.position.y = 0.02;
  lotMesh.receiveShadow = true;
  lotMesh.userData.inspect = {
    title: data.address,
    detail: `${data.lot} · Site area ${site.area_m2} m² · Frontage ${site.frontage_m.toFixed(2)} m (North / Union Rd)`,
    sheet_id: "A-040",
  };
  lotMesh.userData.lotFill = true;
  pickables.push(lotMesh);
  gSite.add(lotMesh);

  // Lot boundary line
  const borderPts = site.vertices.map(([vx, vy]) => sitePoint(vx, vy, 0.08));
  borderPts.push(borderPts[0].clone());
  gSite.add(
    new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(borderPts),
      new THREE.LineBasicMaterial({ color: "#0f766e" }),
    ),
  );

  if (b1_parking?.vehicle) {
    const [[ex, fy], [west, wy], [, rear]] = site.vertices;
    const eastEntry = b1_parking.ground_driveway.side === "EAST";
    const eastRear = site.vertices[site.vertices.length - 1][1];
    const edgeX = eastEntry ? ex : west;
    const edgeY0 = eastEntry ? fy : wy;
    const edgeY1 = eastEntry ? eastRear : rear;
    const edge = makeBox(0.075, 0.05, edgeY1 - edgeY0, makeClipMat({ color: "#d64e29", emissive: "#8c2309" }), {
      title: eastEntry ? "64 / 60 Union · East boundary (driveway side)" : "64 / 66 Union · West boundary (driveway side)",
      detail: "Indicative title line · Verify against survey",
      sheet_id: "A-040",
    });
    edge.position.copy(sitePoint(edgeX, (edgeY0 + edgeY1) / 2, 0.1));
    gSite.add(edge);
    const frontage = makeBox(
      Math.hypot(west, wy - fy),
      0.035,
      0.06,
      makeClipMat({ color: "#d64e29", emissive: "#8c2309" }),
    );
    frontage.rotation.y = Math.atan2(wy - fy, west);
    frontage.position.copy(sitePoint(west / 2, (wy + fy) / 2, 0.1));
    gSite.add(frontage);
    // Entry forecourt finishes sit on the lobby half; mirror them when the driveway takes the east half.
    function finish(x, y, w, d, height, color) {
      const obj = makeBox(w, height, d, makeClipMat({ color }));
      obj.position.copy(sitePoint(eastEntry ? site.frontage_m - x : x, y, 0.03 + height / 2));
      gSite.add(obj);
    }
    finish(6.4, 2.9, 4.1, 5.0, 0.04, "#e5daca");
    for (const x of [3.7, 9.1]) {
      finish(x, 2.85, 0.85, 4.1, 0.28, "#bbab92");
      finish(x, 2.85, 0.7, 3.95, 0.47, "#57745d");
    }
    finish(6.4, 9.45, 2.8, 0.65, 0.95, "#b98f63");
    for (const x of [4.6, 8.2]) finish(x, 5.45, 0.16, 0.18, 2.55, "#977252");
  }

  // Neighbour buildings: 60 Union (EAST = +X, 5x 2F Townhouses), 66 Union (WEST = -X, 3F Brick Apt + balconies)
  state.showGroups.clear();
  for (const nb of neighbours) {
    // A point-cloud massing in the existing site model replaces the parametric box for that side.
    const twin = data.site_model?.landmarks?.buildings?.find((b) => b.massing && b.side === nb.side);
    const measured = Boolean(twin);
    const gNb = new THREE.Group();
    gNb.name = `neighbour_${nb.id}`;
    gSite.add(gNb);
    state.showGroups.set(`building:${twin ? twin.id : nb.id}`, gNb);
    if (!twin) state.showGroups.set(`label:${nb.id}`, nb.label);
    const nbMat = makeClipMat({ color: nb.color, roughness: 0.82, metalness: 0.04 });
    const roofMat = makeClipMat({
      color: nb.id === "west" ? "#6d5046" : "#5e6d7a",
      roughness: 0.8,
      metalness: 0.08,
    });
    const inspectMeta = {
      title: nb.label,
      detail: `${nb.built_form} · Eave ${nb.eave_m} m / Ridge ${nb.ridge_m} m · W-to-W ${nb.wall_to_wall_m} m (${nb.provenance})`,
      sheet_id: nb.sheet_id || "A-040",
    };

    const unitCount = Math.max(1, Number(nb.units || 1));
    if (measured) {
      // drawn by existing_site.js
    } else if (unitCount > 1) {
      // Stepped row of 2F townhouses (60 Union Rd, SP21164)
      const unitD = nb.d / unitCount;
      for (let u = 0; u < unitCount; u++) {
        const uy = nb.y + u * unitD;
        const gap = 0.25;
        const body = makeBox(nb.w, nb.eave_m, unitD - gap, nbMat, inspectMeta);
        body.position.copy(sitePoint(nb.x + nb.w / 2, uy + unitD / 2, nb.eave_m / 2));
        gNb.add(body);

        const roofH = Math.max(0.6, nb.ridge_m - nb.eave_m);
        const cap = makeBox(nb.w + 0.3, roofH * 0.55, unitD - gap + 0.2, roofMat, inspectMeta);
        cap.position.copy(sitePoint(nb.x + nb.w / 2, uy + unitD / 2, nb.eave_m + roofH * 0.28));
        gNb.add(cap);
      }
    } else {
      // Solid 3F apartment block (66 Union Rd, DP880723)
      const body = makeBox(nb.w, nb.eave_m, nb.d, nbMat, inspectMeta);
      const nbCenter = sitePoint(nb.x + nb.w / 2, nb.y + nb.d / 2, nb.eave_m / 2);
      body.position.copy(nbCenter);
      gNb.add(body);

      const roofH = Math.max(0.6, nb.ridge_m - nb.eave_m);
      const roofGeo = new THREE.ConeGeometry(Math.hypot(nb.w, nb.d) * 0.5, roofH, 4);
      roofGeo.rotateY(Math.PI / 4);
      roofGeo.scale((nb.w / Math.hypot(nb.w, nb.d)) * 1.41, 1, (nb.d / Math.hypot(nb.w, nb.d)) * 1.41);
      const roof = new THREE.Mesh(roofGeo, roofMat);
      roof.position.set(nbCenter.x, nb.eave_m + roofH / 2, nbCenter.z);
      roof.castShadow = true;
      roof.receiveShadow = true;
      gNb.add(roof);

      // Projecting East-facing balconies on 66 Union Rd facing 64 Union Rd
      if (nb.balconies_side === "EAST") {
        const bMat = makeClipMat({ color: "#e0d6c1", roughness: 0.75 });
        for (let fl = 0; fl < 3; fl++) {
          for (const by of [nb.y + 5.5, nb.y + nb.d - 6.5]) {
            const balc = makeBox(1.4, 0.26, 4.8, bMat, inspectMeta);
            balc.position.copy(sitePoint(nb.x - 0.7, by, 0.35 + fl * 3.1));
            gNb.add(balc);
          }
        }
      }
    }

    // Separation indicator bar between true inner walls
    const barY = 2.0;
    const xProp = nb.id === "east" ? building.x : building.x + building.width;
    const xNb = nb.id === "east" ? nb.x + nb.w : nb.x;
    const barPts = [sitePoint(xProp, nb.y + 4.5, barY), sitePoint(xNb, nb.y + 4.5, barY)];
    gNb.add(
      new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(barPts),
        new THREE.LineBasicMaterial({ color: "#0f766e" }),
      ),
    );
    const labelText = nb.balcony_clearance_m
      ? `${nb.label}: ${nb.wall_to_wall_m.toFixed(2)} m W-W (balc ${nb.balcony_clearance_m})`
      : `${nb.label}: ${nb.wall_to_wall_m.toFixed(2)} m W-W`;
    addCallout(labelText, sitePoint(nb.x + nb.w / 2, nb.y + nb.d / 2, nb.ridge_m + 1), "site", "cloud", gNb);
  }

  // Concept landscape for the subject lot (shared auto-layout + state planting controls).
  if (data.landscape) {
    const gLand = new THREE.Group();
    gLand.name = "landscape";
    gSite.add(gLand);
    state.showGroups.set("landscape", gLand);
    const ls = data.landscape;
    const deep = ls.zones.find((z) => z.kind === "deep_soil");
    const checks = ls.checks.map((c) => `${c.id} ${c.status}`).join(" · ");
    const zoneColour = { deep_soil: "#6f9f58", planting_strip: "#93b56f", planter_on_slab: "#a8b97e", hardscape: "#d4cdc1" };
    for (const z of ls.zones) {
      if (!zoneColour[z.kind]) continue;
      const mat = makeClipMat({ color: zoneColour[z.kind], roughness: 0.95 });
      const meta = { title: `Landscape · ${z.kind.replaceAll("_", " ")}`, detail: `${z.area_m2} m² · ${checks}`, sheet_id: "A-702" };
      for (const [x, y, w, d] of z.rects) {
        const slab = makeBox(w, 0.05, d, mat, meta);
        slab.castShadow = false;
        slab.position.copy(sitePoint(x + w / 2, y + d / 2, 0.075));
        gLand.add(slab);
      }
    }
    const trunkMat = makeClipMat({ color: "#6b4f3a", roughness: 0.9 });
    const crownMat = makeClipMat({ color: "#5f9a43", roughness: 0.95, flatShading: true });
    const shrubMat = makeClipMat({ color: "#4f7f3b", roughness: 0.95, flatShading: true });
    for (const pl of ls.plants) {
      const [px, py] = pl.local;
      const meta = { title: `${pl.id} · ${pl.form.replace("_", " ")} (proposed)`, detail: `Mature ≈ ${pl.height_m} m high · crown ${pl.crown_d_m} m · soil ${pl.soil_depth_m} m deep`, sheet_id: "A-702" };
      if (pl.category === "tree") {
        const r = pl.crown_d_m / 2;
        const trunkH = Math.max(1.6, pl.height_m - 1.6 * r);
        const trunk = makeBox(0.3, trunkH, 0.3, trunkMat, meta);
        trunk.position.copy(sitePoint(px, py, trunkH / 2));
        const crown = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), crownMat);
        crown.castShadow = true;
        crown.userData.inspect = meta;
        pickables.push(crown);
        crown.position.copy(sitePoint(px, py, pl.height_m - r));
        gLand.add(trunk, crown);
      } else {
        const bush = new THREE.Mesh(new THREE.IcosahedronGeometry(pl.crown_d_m / 2, 0), shrubMat);
        bush.scale.y = 0.75;
        bush.position.copy(sitePoint(px, py, pl.height_m / 2));
        gLand.add(bush);
      }
    }
    if (deep) {
      addCallout(`Deep soil ${deep.area_m2} m² · ${ls.plants.filter((p) => p.category === "tree").length} trees`, sitePoint(site.frontage_m / 2, site.depth_m - 2.5, 4), "site", "cloud", gLand);
    }
  }

  // 2. B1 EXCAVATION & EV PARKING
  const gPark = systemGroups.get("parking");
  const exc = b1_parking?.excavation;
  if (b1_parking) {
    const pitWallMat = makeClipMat({ color: "#64748b", roughness: 0.9, metalness: 0.05 });
    const pitSlabMat = makeClipMat({ color: "#94a3b8", roughness: 0.88, metalness: 0.05 });
    const pitSlab = makeBox(exc.w, 0.25, exc.d, pitSlabMat, {
      title: "B1 Basement Slab (RL -3.20 m)",
      detail: `Excavation ${exc.w.toFixed(2)} × ${exc.d.toFixed(2)} m = ${exc.area_m2} m² · Transfer beam ${b1_parking.transfer_beam_mm} mm`,
      sheet_id: "A-151",
    });
    pitSlab.position.copy(sitePoint(exc.x + exc.w / 2, exc.y + exc.d / 2, b1_parking.elevation_m - 0.12));
    gPark.add(pitSlab);

    // Shoring walls around pit (front/back/left/right)
    const wThick = b1_parking.wall_m ?? 0.28;
    const pitH = b1_parking.depth_m;
    const wallSpecs = [
      [exc.w, pitH, wThick, exc.x + exc.w / 2, exc.y + wThick / 2],
      [exc.w, pitH, wThick, exc.x + exc.w / 2, exc.y + exc.d - wThick / 2],
      [wThick, pitH, exc.d, exc.x + wThick / 2, exc.y + exc.d / 2],
      [wThick, pitH, exc.d, exc.x + exc.w - wThick / 2, exc.y + exc.d / 2],
    ];
    wallSpecs.forEach(([w, h, d, cx, cy]) => {
      const wm = makeBox(w, h, d, pitWallMat);
      wm.position.copy(sitePoint(cx, cy, -pitH / 2));
      gPark.add(wm);
    });

    buildParkingBays(gPark, b1_parking, state.parkingOption);
  }
  document.querySelector(".ev-panel").style.display = b1_parking ? "" : "none";
  document.querySelector('.cam-btn[data-cam="b1"]').style.display = b1_parking ? "" : "none";

  // 3. STRUCTURE & TRANSFER BEAM
  const gStruct = systemGroups.get("structure");
  const structMat = makeClipMat({ color: "#475569", roughness: 0.72, metalness: 0.15 });
  const beamMat = makeClipMat({ color: "#334155", roughness: 0.65, metalness: 0.2 });

  if (b1_parking) {
    // 1200 mm transfer beams at RL 0.00 spanning across B1
    const beamH = b1_parking.transfer_beam_mm / 1000;
    for (const frac of [0.36, 0.64, 0.92]) {
      const beam = makeBox(building.width + 0.4, beamH, 0.48, beamMat, {
        title: `Transfer Beam (${b1_parking.transfer_beam_mm} mm)`,
        detail: "Deep transfer beam carrying superstructure loads over B1 parking.",
        sheet_id: "A-301",
      });
      beam.position.copy(
        sitePoint(building.x + building.width / 2, building.y + building.depth * frac, -beamH / 2),
      );
      gStruct.add(beam);
    }
  }

  // Structural columns up full height
  const colPositions = [];
  for (const cx of [building.x + 0.35, building.x + building.width / 2, building.x + building.width - 0.35]) {
    for (const cy of [
      building.y + 0.35,
      building.y + building.depth * 0.33,
      building.y + building.depth * 0.67,
      building.y + building.depth - 0.35,
    ]) {
      const atPortal =
        lift &&
        cx + 0.21 > lift.x - 0.25 && cx - 0.21 < lift.x + lift.w + 0.25 && cy < lift.y + lift.d;
      colPositions.push([atPortal ? lift.x - 0.55 : cx, cy]);
    }
  }
  // Without a basement the ground floor columns are part of the vehicle court, so these start at L1.
  const colBase = ground_parking ? levels[0].height_m : 0;
  for (const [cx, cy] of colPositions) {
    const col = makeBox(0.42, building.roof_top_m - colBase, 0.42, structMat, {
      title: "Structural Column",
      detail: "Steel-framed / concrete composite column line.",
      sheet_id: "A-301",
    });
    col.position.copy(sitePoint(cx, cy, (building.roof_top_m + colBase) / 2));
    gStruct.add(col);
  }

  // 4. FLOOR SLABS & SETBACKS
  const gSlabs = systemGroups.get("slabs");
  const gFacade = systemGroups.get("facade");
  const slabMat = makeClipMat({ color: "#e8ecef", roughness: 0.78, metalness: 0.04 });
  const groundMatLobby = makeClipMat({ color: "#cbd5dc", roughness: 0.72, metalness: 0.05 });
  const glassMat = makeClipMat({
    color: "#6ec1d4",
    transparent: true,
    opacity: 0.42,
    roughness: 0.14,
    metalness: 0.25,
  });
  const balcMat = makeClipMat({ color: "#cfd8dc", roughness: 0.7, metalness: 0.06 });
  const louverMat = makeClipMat({ color: "#8c5a32", roughness: 0.45, metalness: 0.45 });

  for (const lv of levels) {
    if (lv.id === "B1") {
      levelMetaMap.set("B1", {
        ...lv,
        center: sitePoint(exc.x + exc.w / 2, exc.y + exc.d / 2, lv.elevation_m + 0.12),
        w: exc.w + 0.6,
        d: exc.d + 0.6,
      });
      continue;
    }

    if (lv.id === "G" && ground_parking) {
      buildGroundCourt(
        ground_parking,
        lv.height_m,
        { park: gPark, slabs: gSlabs, facade: gFacade, structure: gStruct },
        { box: makeBox, mat: makeClipMat, point: sitePoint, label: (text, pos) => addCallout(text, pos, "parking") },
      );
      levelMetaMap.set("G", {
        ...lv,
        center: sitePoint(building.x + building.width / 2, building.y + building.depth / 2, 0.15),
        w: building.width + 0.7,
        d: building.depth + 0.7,
      });
      continue;
    }

    const delta = lv.front_setback_delta_m || 0;
    const effY = building.y + delta;
    const effD = Math.max(8, building.depth - delta);

    if (lv.id === "ROOF") {
      const roofSlab = makeBox(building.width + 0.2, 0.34, effD + 0.2, slabMat, {
        title: `ROOF (RL ${lv.elevation_m.toFixed(2)} m)`,
        detail: `Top of parapet / roof plane · Control ${building.height_control_m.toFixed(2)} m`,
        sheet_id: lv.sheet_id,
      });
      roofSlab.position.copy(sitePoint(building.x + building.width / 2, effY + effD / 2, lv.elevation_m));
      gSlabs.add(roofSlab);

      // Parapet edge
      const parapetH = 1.05;
      const paraSpecs = [
        [building.width + 0.2, parapetH, 0.24, building.x + building.width / 2, effY + 0.12],
        [building.width + 0.2, parapetH, 0.24, building.x + building.width / 2, effY + effD - 0.12],
        [0.24, parapetH, effD, building.x + 0.12, effY + effD / 2],
        [0.24, parapetH, effD, building.x + building.width - 0.12, effY + effD / 2],
      ];
      paraSpecs.forEach(([w, h, d, cx, cy]) => {
        const pm = makeBox(w, h, d, slabMat);
        pm.position.copy(sitePoint(cx, cy, lv.elevation_m + parapetH / 2));
        gSlabs.add(pm);
      });

      levelMetaMap.set("ROOF", {
        ...lv,
        center: sitePoint(building.x + building.width / 2, effY + effD / 2, lv.elevation_m + 0.2),
        w: building.width + 0.8,
        d: effD + 0.8,
      });
      continue;
    }

    const slabCenter = sitePoint(building.x + building.width / 2, effY + effD / 2, lv.elevation_m + 0.13);
    const dwText = lv.dwellings.length
      ? lv.dwellings.map(([t, a]) => `${t} (${a} m²)`).join(" + ")
      : "Lobby, mail, plant & services";
    const sbNote = delta > 0 ? ` · Front setback +${delta.toFixed(2)} m` : "";
    const meta = {
      title: `${lv.id} (RL ${lv.elevation_m.toFixed(2)} m)`,
      detail: `${dwText}${sbNote}`,
      sheet_id: lv.sheet_id,
    };

    function addFloorBand(parent, h, elevation, material) {
      const { x, width } = building;
      function panel(x0, x1, y0, y1) {
        if (x1 <= x0 || y1 <= y0) return;
        const mesh = makeBox(x1 - x0, h, y1 - y0, material, meta);
        mesh.position.copy(sitePoint((x0 + x1) / 2, (y0 + y1) / 2, elevation));
        parent.add(mesh);
      }
      if (lv.id !== "G") {
        panel(x, x + width, effY, effY + effD);
      } else {
        const rear = lift.y + lift.d;
        panel(x, lift.x - 0.25, effY, rear);
        panel(lift.x + lift.w + 0.25, x + width, effY, rear);
        panel(x, x + width, rear, effY + effD);
      }
    }
    addFloorBand(
      gSlabs,
      0.26,
      lv.id === "G" ? -0.13 : slabCenter.y,
      lv.id === "G" ? groundMatLobby : slabMat,
    );

    levelMetaMap.set(lv.id, {
      ...lv,
      center: slabCenter.clone(),
      w: building.width + 0.7,
      d: effD + 0.7,
    });

    // Glazing curtain wall band
    const wallH = Math.max(1.8, lv.height_m - 0.26);
    addFloorBand(gFacade, wallH, lv.elevation_m + 0.26 + wallH / 2, glassMat);

    // Front & rear balconies on residential levels
    if (lv.dwellings.length > 0) {
      const fBalc = makeBox(building.width * 0.72, 0.2, 1.5, balcMat, {
        title: `${lv.id} Front Balcony`,
        detail: "Street-facing private open space with glass balustrade.",
        sheet_id: lv.sheet_id,
      });
      fBalc.position.copy(sitePoint(building.x + building.width / 2, effY - 0.75, lv.elevation_m + 0.1));
      gFacade.add(fBalc);

      const rDepth = lv.id === "L9" ? 2.4 : 1.3;
      const rBalc = makeBox(building.width * 0.68, 0.2, rDepth, balcMat, {
        title: lv.id === "L9" ? "L9 Rear POS Terrace (11 m²)" : `${lv.id} Rear Balcony`,
        detail:
          lv.id === "L9" ? "R05 added rear POS balcony resolving L9 rear unit." : "Rear private balcony.",
        sheet_id: lv.id === "L9" ? "A-403" : lv.sheet_id,
      });
      rBalc.position.copy(
        sitePoint(building.x + building.width / 2, effY + effD + rDepth / 2, lv.elevation_m + 0.1),
      );
      gFacade.add(rBalc);

      // West-facing EF-07 bronze privacy louvers (ADG 3F separation mitigation facing 66 Union Rd at px > 17.2)
      for (let i = 0; i < 6; i++) {
        const ly = effY + 2.0 + i * ((effD - 4.0) / 5);
        const fin = makeBox(0.32, wallH, 0.14, louverMat, {
          title: "EF-07 Bronze Privacy Louvers (West)",
          detail: "Mitigates overlooking toward 66 Union Rd (6.35 m W-to-W).",
          sheet_id: "A-204",
        });
        fin.position.copy(
          sitePoint(building.x + building.width + 0.16, ly, lv.elevation_m + 0.26 + wallH / 2),
        );
        gFacade.add(fin);
      }
    }
  }

  // 5. DUAL-STAIR CORE & ANIMATED LIFT
  const gCore = systemGroups.get("core");
  const [cdx, cdy, cw, cd] = building.core;
  const coreX = building.x + cdx;
  const coreY = building.y + cdy;
  const coreH = building.core_overrun_m;
  const coreMat = makeClipMat({
    color: "#b91c1c",
    roughness: 0.65,
    metalness: 0.1,
    transparent: true,
    opacity: 0.78,
  });
  const coreMeta = {
    title: `Dual-Stair Fire Core (${building.core_area_m2} m²)`,
    detail: `Top overrun ${building.core_overrun_m.toFixed(2)} m · NCC >25 m effective height dual-stair + stretcher lift.`,
    sheet_id: "A-301",
  };
  const coreCenter = sitePoint(coreX + cw / 2, coreY + cd / 2, building.core_overrun_m / 2);

  // Build hollow core walls so internal stair flights & lift stay visible in section cuts
  const cT = 0.24;
  [
    [cw, coreH, cT, coreX + cw / 2, coreY + cT / 2],
    [cw, coreH, cT, coreX + cw / 2, coreY + cd - cT / 2],
    [cT, coreH, cd, coreX + cT / 2, coreY + cd / 2],
    [cT, coreH, cd, coreX + cw - cT / 2, coreY + cd / 2],
  ].forEach(([w, h, d, cx, cy]) => {
    const wm = makeBox(w, h, d, coreMat, coreMeta);
    wm.position.copy(sitePoint(cx, cy, building.core_overrun_m / 2));
    gCore.add(wm);
  });

  // Core cap roof
  const coreCap = makeBox(cw, 0.3, cd, makeClipMat({ color: "#991b1b", roughness: 0.6 }), coreMeta);
  coreCap.position.copy(sitePoint(coreX + cw / 2, coreY + cd / 2, building.core_overrun_m - 0.15));
  gCore.add(coreCap);

  // Animated stretcher lift car inside core
  const liftCarMat = makeClipMat({ color: "#fbbf24", roughness: 0.3, metalness: 0.55 });
  animatedLiftCar = makeBox(1.75, 2.35, 2.35, liftCarMat, {
    title: "Stretcher Lift Car",
    detail: "NCC E3P6 / E3P7 compliant lift travelling G to top residential floor.",
    sheet_id: "A-301",
  });
  animatedLiftCar.position.set(coreCenter.x, 4.0, coreCenter.z);
  gCore.add(animatedLiftCar);

  addCallout(
    `Core Overrun ${building.core_overrun_m.toFixed(2)} m`,
    sitePoint(coreX + cw / 2, coreY + cd / 2, building.core_overrun_m + 1.2),
    "core",
    building.core_overrun_m > building.height_control_m ? "hold" : "",
  );

  // 6. COMPLIANCE ENVELOPE (HEIGHT CONTROL + SETBACKS)
  const gEnv = systemGroups.get("envelope");
  const ctrlH = building.height_control_m;
  const envPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(site.frontage_m + 2, site.depth_m + 2),
    new THREE.MeshBasicMaterial({
      color: "#b44926",
      transparent: true,
      opacity: 0.14,
      side: THREE.DoubleSide,
      depthWrite: false,
      clippingPlanes: [clipPlane],
    }),
  );
  envPlane.rotation.x = -Math.PI / 2;
  envPlane.position.y = ctrlH;
  gEnv.add(envPlane);

  const envWire = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(building.width + 0.4, ctrlH, building.depth + 0.4)),
    new THREE.LineBasicMaterial({ color: "#b44926", transparent: true, opacity: 0.8 }),
  );
  envWire.position.copy(
    sitePoint(building.x + building.width / 2, building.y + building.depth / 2, ctrlH / 2),
  );
  gEnv.add(envWire);

  const deltaH = building.roof_top_m - ctrlH;
  addCallout(
    `Control ${ctrlH.toFixed(2)} m (${deltaH >= 0 ? "+" : ""}${deltaH.toFixed(2)} m)`,
    sitePoint(building.x + building.width + 1.0, building.y + 2.0, ctrlH + 0.8),
    "envelope",
    deltaH > 0 ? "hold" : "cloud",
  );

  // Existing site model (map, poles, trees, roof outlines) from the georeferenced point cloud
  if (data.site_model) {
    state.existing = buildExistingSite(data.site_model, {
      group: systemGroups.get("existing"),
      geoAnchor,
      sitePoint,
      clipPlane,
      addCallout,
    });
    pickables.push(...state.existing.pickables);
    renderExistingUI(data.site_model);
  } else {
    els.existingBox.classList.add("hidden");
  }
  renderShowUI();
  const badge = document.querySelector(".concept-badge");
  if (badge) {
    badge.textContent = data.status || "CONCEPT REVIEW";
    badge.classList.toggle("fail", data.status === "CONFLICT");
  }

  // Update WebODM UI availability
  state.webodmUrl = data.assets?.webodm_glb || null;
  if (state.webodmUrl) {
    els.webodmRow.classList.remove("hidden");
    els.chkWebodm.checked = state.webodmEnabled;
    if (!state.webodmGroup) {
      els.webodmStatus.textContent = "15.0 MB Draco GLB · 241k tris (lazy-load)";
    }
  } else {
    els.webodmRow.classList.add("hidden");
    clearGroup(webodmAnchor);
    state.webodmGroup = null;
    state.webodmEnabled = false;
    els.chkWebodm.checked = false;
  }

  // Update HUD text, levels, metrics
  document.title = `${data.label} — 3D View`;
  document.getElementById("count-2d").textContent = state.fixtures.find((f) => f.id === state.activeFixture)?.sheet_count ?? 0;
  document.getElementById("link-2d").href = `/?fixture=${encodeURIComponent(state.activeFixture)}`;
  renderLevelsList(levels);
  renderMetricsList(data.metrics);
  applyVisibilityState();
  updateSectionCut();
  updateSunLight();
}

function renderExistingUI(sm) {
  els.existingBox.classList.remove("hidden");
  els.existingLayers.replaceChildren();
  for (const l of EXISTING_LAYERS.filter((x) => x.panel !== "show")) {
    const row = document.createElement("label");
    row.className = "check-row";
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = state.existingLayers.get(l.id);
    input.addEventListener("change", () => {
      state.existingLayers.set(l.id, input.checked);
      applyExistingLayers();
    });
    const span = document.createElement("span");
    span.textContent = l.label;
    row.append(input, span);
    els.existingLayers.appendChild(row);
  }
  const f = sm.frame;
  const lm = sm.landmarks;
  const chk = sm.independent_check;
  els.existingMeta.textContent =
    `True bearing ${f.site_bearing_true_deg.toFixed(2)}° (grid ${f.rotation_grid_deg.toFixed(2)}°, convergence ${f.grid_convergence_deg.toFixed(2)}°) · ` +
    `fit RMS ${f.rms_m.toFixed(2)} m · ${lm.poles.length} poles · ${lm.trees.filter((t) => !t.on_subject_lot).length} retained trees` +
    (chk ? ` · 2nd flight Δ ${Math.hypot(...chk.shift_to_primary_m).toFixed(2)} m` : "");
}

const PROPOSED_SYSTEMS = ["structure", "core", "slabs", "facade", "envelope"];

function showItems() {
  const sm = state.model?.site_model;
  const buildings = [{ key: "proposed", label: `${state.model?.address?.split(",")[0] || "Subject site"} · proposed design` }];
  for (const b of sm?.landmarks?.buildings || []) {
    if (b.side === "CONTEXT" || b.side === "SUBJECT" || b.status === "demolish") continue;
    const kind = b.massing ? b.built_form : "estimated massing";
    buildings.push({ key: `building:${b.id}`, label: `${b.address.split(",")[0]}${kind ? ` · ${kind.split(",")[0]}` : ""}`, title: b.lot_id ? `Lot ${b.lot_id}` : "" });
  }
  for (const [key, val] of state.showGroups) {
    if (key.startsWith("label:")) buildings.push({ key: `building:${key.slice(6)}`, label: val });
  }
  const trees = sm?.landmarks?.trees || [];
  const count = (kind) => trees.filter((t) => t.kind === kind).length;
  const planting = [
    state.model?.landscape
      ? { key: "landscape", label: `Subject site landscape (concept · ${state.model.landscape.plants.filter((p) => p.category === "tree").length} trees)` }
      : { key: "landscape", label: "Subject site landscape (not designed yet)", disabled: true },
    { key: "trees:street_tree", label: `Street trees (${count("street_tree")})` },
    { key: "trees:neighbour_tree", label: `Neighbour trees (${count("neighbour_tree")})` },
  ];
  return { buildings, planting };
}

function renderShowUI() {
  const { buildings, planting } = showItems();
  els.showList.replaceChildren();
  for (const [heading, items] of [["Buildings", buildings], ["Planting", planting]]) {
    const h = document.createElement("div");
    h.className = "show-heading";
    h.textContent = heading;
    els.showList.appendChild(h);
    for (const it of items) {
      if (!state.show.has(it.key)) state.show.set(it.key, !it.disabled);
      const row = document.createElement("label");
      row.className = "check-row" + (it.disabled ? " disabled" : "");
      if (it.title) row.title = it.title;
      const input = document.createElement("input");
      input.type = "checkbox";
      input.dataset.key = it.key;
      input.disabled = Boolean(it.disabled);
      input.checked = Boolean(state.show.get(it.key));
      input.addEventListener("change", () => {
        state.show.set(it.key, input.checked);
        applyVisibilityState();
      });
      const span = document.createElement("span");
      span.textContent = it.label;
      row.append(input, span);
      els.showList.appendChild(row);
    }
  }
  els.showBox.classList.remove("hidden");
}

function applyShow() {
  const on = (key) => state.show.get(key) !== false;
  for (const [key, g] of state.showGroups) if (g.isObject3D) g.visible = on(key);
  for (const [key, g] of state.existing?.subgroups || []) g.visible = on(key);
  if (!on("proposed")) for (const id of PROPOSED_SYSTEMS) systemGroups.get(id).visible = false;
}

function applyExistingLayers() {
  const on = (id) => Boolean(state.existingLayers.get(id));
  const groupOn = systemGroups.get("existing").visible;
  if (state.existing) {
    for (const [id, g] of state.existing.layers) g.visible = on(id);
  }
  applyShow();
  // The orthophoto is one opaque sheet with no lift opening: it would hide the EV below ground (P21).
  geoAnchor.visible = Boolean(state.existing) && groupOn && on("ortho") && !parkingView();
  const orthoShown = geoAnchor.visible;
  systemGroups.get("site").traverse((obj) => {
    if (obj.userData.synthetic) obj.visible = !orthoShown;
    if (obj.userData.lotFill && obj.material) {
      obj.material.transparent = orthoShown;
      obj.material.opacity = orthoShown ? 0.45 : 1;
    }
  });
}

function renderLevelsList(levels) {
  els.levelsList.replaceChildren();
  const revLevels = [...levels].reverse();
  for (const lv of revLevels) {
    const row = document.createElement("div");
    row.className = "level-row";
    row.dataset.levelId = lv.id;

    const idSpan = document.createElement("span");
    idSpan.className = "lv-id";
    idSpan.textContent = lv.id;

    const lblSpan = document.createElement("span");
    lblSpan.className = "lv-label";
    lblSpan.textContent = lv.label;

    const elevSpan = document.createElement("span");
    elevSpan.className = "lv-elev";
    elevSpan.textContent = `${lv.elevation_m >= 0 ? "+" : ""}${lv.elevation_m.toFixed(1)}m`;

    const sheetLink = document.createElement("a");
    sheetLink.className = "lv-sheet";
    sheetLink.href = `/?sheet=${encodeURIComponent(lv.sheet_id)}&fixture=${state.activeFixture}`;
    sheetLink.textContent = lv.sheet_id;
    sheetLink.title = `Open 2D sheet ${lv.sheet_id}`;
    if (state.model.ground_parking) sheetLink.style.display = "none"; // the sheet register is drawn for the G+9 scheme
    sheetLink.addEventListener("click", (e) => e.stopPropagation());

    row.append(idSpan, lblSpan, elevSpan, sheetLink);
    row.addEventListener("mouseenter", () => highlightLevel(lv.id));
    row.addEventListener("mouseleave", () => highlightLevel(null));
    row.addEventListener("click", () => {
      const meta = levelMetaMap.get(lv.id);
      showInspect({
        title: `${lv.id} — ${lv.label}`,
        detail: `Elevation RL ${lv.elevation_m.toFixed(2)} m · Floor height ${lv.height_m.toFixed(2)} m${lv.front_setback_delta_m ? ` · Front setback +${lv.front_setback_delta_m.toFixed(2)} m` : ""}`,
        sheet_id: lv.sheet_id,
      });
      if (lv.id === "B1" || lv.id === "G") {
        applyCameraPreset(lv.id === "G" ? "ground" : "b1");
      } else if (meta) {
        applyCameraPreset("overview");
        animateCamera(
          new THREE.Vector3(meta.center.x + 28, Math.max(6, meta.center.y + 10), meta.center.z + 32),
          meta.center.clone(),
        );
      }
    });
    els.levelsList.appendChild(row);
  }
}

function highlightLevel(levelId) {
  state.hoveredLevel = levelId;
  if (!levelId || !levelMetaMap.has(levelId)) {
    hoverHighlight.visible = false;
    return;
  }
  const meta = levelMetaMap.get(levelId);
  hoverHighlight.scale.set(meta.w, 1, meta.d);
  hoverHighlight.position.copy(meta.center);
  hoverHighlight.visible = true;
}

function renderMetricsList(metrics) {
  els.metricsList.replaceChildren();
  for (const m of metrics) {
    const row = document.createElement("div");
    row.className = "metric-row";

    const lbl = document.createElement("span");
    lbl.className = "metric-label";
    lbl.textContent = m.label;

    const right = document.createElement("span");
    right.className = "metric-right";

    const val = document.createElement("span");
    val.className = "metric-val";
    val.textContent = m.value;

    const pill = document.createElement("span");
    pill.className = `prov-pill ${m.tone}`;
    pill.textContent = m.provenance;

    right.append(val, pill);
    row.append(lbl, right);
    els.metricsList.appendChild(row);
  }
}

function showInspect(info) {
  els.inspectCard.replaceChildren();
  if (!info) {
    const empty = document.createElement("div");
    empty.className = "inspect-empty";
    empty.textContent =
      "Click any floor, core, parking bay, or neighbour to inspect details and jump to its 2D CAD sheet.";
    els.inspectCard.appendChild(empty);
    return;
  }
  const title = document.createElement("div");
  title.className = "inspect-title";
  title.textContent = info.title;
  const detail = document.createElement("div");
  detail.className = "inspect-detail";
  detail.textContent = info.detail;
  els.inspectCard.append(title, detail);
  if (info.sheet_id && !state.model.ground_parking) {
    const link = document.createElement("a");
    link.className = "inspect-link";
    link.href = `/?sheet=${encodeURIComponent(info.sheet_id)}&fixture=${state.activeFixture}`;
    link.textContent = `Open 2D Sheet ${info.sheet_id} →`;
    els.inspectCard.appendChild(link);
  }
}

function systemLabel(sys) {
  return sys.id === "parking" && state.model?.ground_parking ? "Ground EV Court" : sys.label;
}

function renderSystemsUI() {
  els.systemsList.replaceChildren();
  for (const sys of SYSTEMS) {
    const row = document.createElement("div");
    row.className = "system-row" + (state.isolated === sys.id ? " isolated" : "");

    const dot = document.createElement("button");
    dot.type = "button";
    dot.className = "sys-dot" + (state.visible.get(sys.id) ? "" : " off");
    dot.style.color = sys.color;
    dot.title = state.visible.get(sys.id) ? `Hide ${systemLabel(sys)}` : `Show ${systemLabel(sys)}`;
    dot.addEventListener("click", () => {
      if (parkingView()) applyCameraPreset("overview");
      state.visible.set(sys.id, !state.visible.get(sys.id));
      state.isolated = null;
      applyVisibilityState();
    });

    const name = document.createElement("span");
    name.className = "sys-name";
    name.textContent = systemLabel(sys);

    const isoBtn = document.createElement("button");
    isoBtn.type = "button";
    isoBtn.className = "sys-isolate" + (state.isolated === sys.id ? " active" : "");
    isoBtn.textContent = state.isolated === sys.id ? "Isolated" : "Isolate";
    isoBtn.addEventListener("click", () => {
      if (parkingView()) applyCameraPreset("overview");
      state.isolated = state.isolated === sys.id ? null : sys.id;
      applyVisibilityState();
    });

    row.append(dot, name, isoBtn);
    els.systemsList.appendChild(row);
  }
}

function restoreGhostMaterials() {
  for (const [mesh, orig] of originalMaterials.entries()) {
    mesh.material = orig;
  }
  originalMaterials.clear();
}

function applyVisibilityState() {
  restoreGhostMaterials();

  if (state.isolated) {
    const sys = SYSTEMS.find((s) => s.id === state.isolated);
    els.isoBanner.classList.remove("hidden");
    els.isoName.textContent = sys ? systemLabel(sys) : state.isolated;

    const ghostMat = new THREE.MeshStandardMaterial({
      color: "#cbd5e1",
      transparent: true,
      opacity: 0.14,
      depthWrite: false,
      clippingPlanes: [clipPlane],
    });
    for (const [id, group] of systemGroups.entries()) {
      if (id === state.isolated) {
        group.visible = true;
      } else if (id === "slabs" || id === "structure") {
        group.visible = true;
        group.traverse((obj) => {
          if (obj.isMesh && obj.material) {
            originalMaterials.set(obj, obj.material);
            obj.material = ghostMat;
          }
        });
      } else {
        group.visible = false;
      }
    }
  } else {
    els.isoBanner.classList.add("hidden");
    for (const [id, group] of systemGroups.entries()) {
      group.visible = Boolean(state.visible.get(id));
    }
  }
  if (parkingView()) {
    for (const [id, group] of systemGroups)
      group.visible =
        id === "parking" ||
        (state.activePreset === "ground" && ["site", "existing", "slabs", "structure", "core", "facade"].includes(id));
  }
  if (parking) parking.setView(state.activePreset);
  webodmAnchor.visible = state.webodmEnabled && !parkingView();
  applyExistingLayers();
  // Keep checkboxes strictly synchronized (never desync on isolate)
  els.chkLabels.checked = state.showLabels;
  els.chkMotion.checked = state.liftMotion;
  els.chkSection.checked = state.sectionEnabled;
  renderSystemsUI();
}

function updateSectionCut() {
  const b = state.model?.building;
  const maxTop = b ? Math.max(b.core_overrun_m + 1.5, 34) : 34;
  if (!state.sectionEnabled) {
    clipPlane.set(new THREE.Vector3(0, -1, 0), 999);
    cutFrame.visible = false;
    els.cutReadout.textContent = "Off";
    return;
  }

  const t = state.cutPct / 100;
  cutFrame.visible = !parkingView();
  if (state.cutMode === "plan") {
    const y = -3.4 + t * (maxTop + 3.4);
    clipPlane.set(new THREE.Vector3(0, -1, 0), y);
    cutFrame.rotation.set(-Math.PI / 2, 0, 0);
    cutFrame.position.set(0, y, 0);
    els.cutReadout.textContent = `RL ${y.toFixed(1)}m`;
  } else if (state.cutMode === "ew") {
    const z = -22 + t * 44;
    clipPlane.set(new THREE.Vector3(0, 0, 1), -z);
    cutFrame.rotation.set(0, 0, 0);
    cutFrame.position.set(0, maxTop / 2 - 2, z);
    els.cutReadout.textContent = `Z ${z.toFixed(1)}m`;
  } else {
    const x = -18 + t * 36;
    clipPlane.set(new THREE.Vector3(-1, 0, 0), x);
    cutFrame.rotation.set(0, Math.PI / 2, 0);
    cutFrame.position.set(x, maxTop / 2 - 2, 0);
    els.cutReadout.textContent = `X ${x.toFixed(1)}m`;
  }
}

// Accurate Penrith (-33.75 deg S) June 21 solar position (declination +23.44 deg N)
function updateSunLight() {
  if (!state.model) return;
  const compass = state.model.compass;
  const f = (state.sunHour - 9) * 4;
  const i = Math.min(23, Math.floor(f));
  const sun = new THREE.Vector3()
    .fromArray(compass.solar_vectors[i])
    .lerp(new THREE.Vector3().fromArray(compass.solar_vectors[i + 1]), f - i)
    .normalize();
  const alt = Math.asin(sun.y);
  const azDeg = (THREE.MathUtils.radToDeg(Math.atan2(sun.x, -sun.z)) + 360) % 360;
  sunLight.position.copy(sun).multiplyScalar(78);

  const hh = Math.floor(Math.round(state.sunHour * 60) / 60);
  const mm = Math.round((state.sunHour - hh) * 60);
  els.sunReadout.textContent = `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
  els.sunMeta.textContent = `Penrith · Az ${azDeg.toFixed(0)}° · Alt ${((alt * 180) / Math.PI).toFixed(1)}° · ${compass.north_reference} (${-compass.approx_bearing_deg}° E frontage)`;
}

function animateCamera(pos, target) {
  state.cameraAnim = {
    toPos: state.activePreset === "plan" ? pos.clone() : worldRoot.localToWorld(pos.clone()),
    toTarget: worldRoot.localToWorld(target.clone()),
  };
}

function applyCameraPreset(preset) {
  const b = state.model?.building;
  const top = b ? b.roof_top_m : 31.15;
  if (!state.model) return;
  if (preset === "b1" && !state.model.b1_parking) preset = "ground";
  state.activePreset = preset;
  state.sectionEnabled = false;
  if (parkingView()) state.isolated = null;
  applyVisibilityState();
  updateSectionCut();
  document.querySelectorAll("[data-cam]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.cam === preset);
  });

  if (preset === "overview") {
    // From North-East (Union Rd foreground): 60 Union (Townhouses) LEFT, 66 Union (Apartments) RIGHT
    animateCamera(new THREE.Vector3(38, top * 1.12, -46), new THREE.Vector3(0, top * 0.38, 0));
  } else if (preset === "front") {
    // Standing on Union Rd (North) looking South: 60 Union (E) LEFT, 66 Union (W) RIGHT
    // Across Union Rd and above the street-tree canopy, square to the lot frontage.
    animateCamera(sitePoint(state.centerX, -42, top * 0.85), sitePoint(state.centerX, 10, top * 0.3));
  } else if (preset === "plan") {
    const roads = state.model.streets.filter((s) => s.side === "NORTH" || s.side === "SOUTH");
    const mid = roads.reduce((sum, r) => sum + r.y + r.d / 2, 0) / roads.length;
    const target = sitePoint(state.centerX, mid);
    const distance = (state.model.ground_parking || state.model.b1_parking?.vehicle) ? 151 : 110;
    const pos = worldRoot.localToWorld(target.clone()).add(new THREE.Vector3(0, distance, 0.6));
    animateCamera(pos, target);
  } else if (preset === "east") {
    // From above the Union Rd / Worth St corner (north-east), looking over 60 Union's roofs at the east flank.
    animateCamera(sitePoint(-34, -26, top * 0.95), sitePoint(-6, 20, top * 0.22));
  } else if (preset === "west") {
    // From above Union Rd north-west of 66 Union, looking over its hip roof at the west flank.
    const fw = state.model.site.frontage_m;
    animateCamera(sitePoint(fw + 34, -26, top * 0.95), sitePoint(fw + 6, 20, top * 0.22));
  } else if (preset === "b1") {
    const t = sitePoint(state.centerX, 12.7, -1.6);
    animateCamera(t.clone().add(new THREE.Vector3(0, 69, 15)), t);
  } else if (preset === "ground") {
    state.sectionEnabled = true;
    state.cutMode = "plan";
    state.cutPct = 15;
    els.chkSection.checked = true;
    els.cutSlider.value = "15";
    document
      .querySelectorAll("[data-cut]")
      .forEach((btn) => btn.classList.toggle("active", btn.dataset.cut === "plan"));
    updateSectionCut();
    if (state.model.ground_parking) animateCamera(sitePoint(state.centerX, -10, 50), sitePoint(state.centerX, 18, 0));
    else animateCamera(sitePoint(state.centerX, -14, 37), sitePoint(state.centerX, 3.9, 0));
  } else if (preset === "section") {
    state.sectionEnabled = true;
    state.cutMode = "ns";
    state.cutPct = 52;
    els.chkSection.checked = true;
    els.cutSlider.value = "52";
    document.querySelectorAll("[data-cut]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.cut === "ns");
    });
    updateSectionCut();
    animateCamera(new THREE.Vector3(48, top * 0.5, -14), new THREE.Vector3(0, top * 0.4, 0));
  }
}

async function toggleWebOdm(enabled) {
  state.webodmEnabled = enabled;
  if (!enabled) {
    webodmAnchor.visible = false;
    return;
  }
  if (!state.webodmUrl) {
    return;
  }
  if (state.webodmGroup) {
    webodmAnchor.visible = state.webodmEnabled && !parkingView();
    return;
  }
  els.webodmStatus.textContent = "Loading & decoding Draco GLB…";
  try {
    if (!dracoLoader) {
      dracoLoader = new DRACOLoader();
      dracoLoader.setDecoderPath("/vendor/three/examples/jsm/libs/draco/gltf/");
    }
    if (!gltfLoader) {
      gltfLoader = new GLTFLoader();
      gltfLoader.setDRACOLoader(dracoLoader);
    }
    const gltf = await gltfLoader.loadAsync(state.webodmUrl);
    const root = gltf.scene;
    const sm = state.model?.site_model;
    const georef = Boolean(sm?.webodm);
    if (georef) {
      // Exact placement from the WebODM model offset and the fitted lot frame (no bounding-box guess).
      placeWebOdm(sm, root, webodmAnchor);
    } else {
      // Fallback without an existing site model: Z-up GLB centred on its bounding box.
      root.rotation.x = -Math.PI / 2;
      root.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(root);
      const center = new THREE.Vector3();
      box.getCenter(center);
      root.position.set(-center.x, -(box.min.y + 4.2), -center.z);
    }
    webodmAnchor.position.y = state.webodmYOffset;

    let triCount = 0;
    root.traverse((obj) => {
      if (obj.isMesh) {
        if (obj.geometry) {
          const idx = obj.geometry.index;
          const pos = obj.geometry.attributes?.position;
          triCount += idx ? idx.count / 3 : pos ? pos.count / 3 : 0;
        }
        if (obj.material) {
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {
            m.transparent = state.webodmOpacity < 0.99;
            m.opacity = state.webodmOpacity;
            m.depthWrite = state.webodmOpacity >= 0.99;
            m.clippingPlanes = [clipPlane];
          });
        }
      }
    });
    clearGroup(webodmAnchor);
    webodmAnchor.add(root);
    webodmAnchor.visible = state.webodmEnabled && !parkingView();
    state.webodmGroup = root;
    const trisK = Math.round(triCount / 1000);
    els.webodmStatus.textContent = georef
      ? `Loaded · ${trisK}k tris · Georeferenced (fit RMS ${sm.frame.rms_m.toFixed(2)} m)`
      : `Loaded · ${trisK}k tris · Approx. alignment (no site model)`;
    toast(`WebODM drone mesh loaded (${trisK}k tris)`);
  } catch (err) {
    const msg = err?.message || String(err);
    els.webodmStatus.textContent = `Load failed: ${msg}`;
    toast(`WebODM load failed: ${msg}`);
    state.webodmEnabled = false;
    els.chkWebodm.checked = false;
  }
}

function exportGlb() {
  const exporter = new GLTFExporter();
  const prevState = { iso: state.isolated, preset: state.activePreset };
  if (parkingView()) {
    state.activePreset = "overview";
    applyVisibilityState();
  }
  function restoreView() {
    state.activePreset = prevState.preset;
    state.isolated = prevState.iso;
    applyVisibilityState();
  }
  if (prevState.iso) {
    state.isolated = null;
    applyVisibilityState();
  }
  exporter.parse(
    worldRoot,
    (result) => {
      const blob = new Blob([result], { type: "model/gltf-binary" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `aiyo_draw_${state.activeFixture}.glb`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      toast(`Exported ${a.download}`);
      restoreView();
    },
    (err) => {
      restoreView();
      toast(`GLB export failed: ${err.message || err}`);
    },
    { binary: true },
  );
}

// Raycast click to inspect
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let downXY = null;
els.canvas.addEventListener("pointerdown", (e) => {
  downXY = [e.clientX, e.clientY];
});
els.canvas.addEventListener("pointerup", (e) => {
  if (!downXY) return;
  const dist = Math.hypot(e.clientX - downXY[0], e.clientY - downXY[1]);
  downXY = null;
  if (dist > 5) return;

  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const visiblePickables = pickables.filter((mesh) => {
    let cur = mesh;
    while (cur) {
      if (!cur.visible) return false;
      cur = cur.parent;
    }
    return true;
  });
  const hits = raycaster
    .intersectObjects(visiblePickables, false)
    .filter((hit) => !state.sectionEnabled || clipPlane.distanceToPoint(hit.point) >= 0);
  if (hits.length > 0 && hits[0].object.userData.inspect) {
    const info = hits[0].object.userData.inspect;
    if (info.bay && parking?.select) {
      parking.select(info.bay);
      applyCameraPreset("b1");
    }
    showInspect(info);
  }
});

// Wire controls
function wireEvents() {
  els.fixtureSelect.addEventListener("change", () => {
    state.activeFixture = els.fixtureSelect.value;
    state.isolated = null;
    loadModel(state.activeFixture);
  });

  els.btnExitIso.addEventListener("click", () => {
    state.isolated = null;
    applyVisibilityState();
  });

  els.btnResetLayers.addEventListener("click", () => {
    state.isolated = null;
    if (parkingView()) applyCameraPreset("overview");
    for (const s of SYSTEMS) state.visible.set(s.id, true);
    applyVisibilityState();
  });

  els.chkSection.addEventListener("change", () => {
    state.sectionEnabled = els.chkSection.checked;
    updateSectionCut();
  });

  document.querySelectorAll("[data-cut]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.cutMode = btn.dataset.cut;
      document.querySelectorAll("[data-cut]").forEach((b) => {
        b.classList.toggle("active", b.dataset.cut === state.cutMode);
      });
      if (!state.sectionEnabled) {
        state.sectionEnabled = true;
        els.chkSection.checked = true;
      }
      updateSectionCut();
    });
  });

  els.cutSlider.addEventListener("input", () => {
    state.cutPct = Number(els.cutSlider.value);
    if (!state.sectionEnabled) {
      state.sectionEnabled = true;
      els.chkSection.checked = true;
    }
    updateSectionCut();
  });

  els.sunSlider.addEventListener("input", () => {
    state.sunHour = Number(els.sunSlider.value);
    updateSunLight();
  });

  els.btnSunPlay.addEventListener("click", () => {
    state.sunPlaying = !state.sunPlaying;
    els.btnSunPlay.textContent = state.sunPlaying ? "Pause" : "Play";
  });

  document.querySelectorAll("[data-parking]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.parkingOption = btn.dataset.parking;
      document.querySelectorAll("[data-parking]").forEach((b) => {
        b.classList.toggle("active", b.dataset.parking === state.parkingOption);
      });
      if (state.model) {
        buildParkingBays(systemGroups.get("parking"), state.model.b1_parking, state.parkingOption);
        applyCameraPreset("b1");
      }
    });
  });

  els.chkLabels.addEventListener("change", () => {
    state.showLabels = els.chkLabels.checked;
  });

  els.chkMotion.addEventListener("change", () => {
    state.liftMotion = els.chkMotion.checked;
  });

  els.chkWebodm.addEventListener("change", () => {
    if (parkingView()) applyCameraPreset("overview");
    toggleWebOdm(els.chkWebodm.checked);
  });

  els.webodmOpacity.addEventListener("input", () => {
    state.webodmOpacity = Number(els.webodmOpacity.value);
    if (state.webodmGroup) {
      state.webodmGroup.traverse((obj) => {
        if (obj.isMesh && obj.material) {
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {
            m.transparent = state.webodmOpacity < 0.99;
            m.opacity = state.webodmOpacity;
            m.depthWrite = state.webodmOpacity >= 0.99;
          });
        }
      });
    }
  });

  if (els.webodmYOffset) {
    els.webodmYOffset.addEventListener("input", () => {
      state.webodmYOffset = Number(els.webodmYOffset.value);
      webodmAnchor.position.y = state.webodmYOffset;
    });
  }

  document.querySelectorAll("[data-cam]").forEach((btn) => {
    btn.addEventListener("click", () => applyCameraPreset(btn.dataset.cam));
  });

  els.btnDownloadGlb.addEventListener("click", exportGlb);

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  window.addEventListener("keydown", (e) => {
    if (e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return;
    if (e.key === "Escape") {
      state.isolated = null;
      applyCameraPreset("overview");
      return;
    }
    const keys = {
      1: "overview",
      2: "front",
      3: "plan",
      4: "east",
      5: "west",
      6: "b1",
      7: "section",
      8: "ground",
    };
    if (keys[e.key]) {
      applyCameraPreset(keys[e.key]);
    }
  });
}

async function loadModel(fixtureId) {
  try {
    const res = await fetch(`/api/model3d?fixture=${encodeURIComponent(fixtureId)}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (state.activeFixture !== fixtureId) return;
    buildSceneFromModel(data);
    applyCameraPreset("overview");
  } catch (err) {
    toast(`Failed to load 3D model: ${err.message}`);
  }
}

async function init() {
  wireEvents();
  try {
    const catRes = await fetch("/api/sheets");
    const cat = await catRes.json();
    state.fixtures = (cat.fixtures || []).filter((f) => f.has_3d);
    els.fixtureSelect.replaceChildren();
    for (const fx of state.fixtures) {
      const opt = document.createElement("option");
      opt.value = fx.id;
      opt.textContent = fx.group === "Demo" ? `Demo: ${fx.label}` : fx.label;
      els.fixtureSelect.appendChild(opt);
    }
    const studyFx = state.fixtures.find((f) => f.id === "study");
    const requested = new URLSearchParams(window.location.search).get("fixture");
    state.activeFixture =
      state.fixtures.find((f) => f.id === requested)?.id ??
      studyFx?.id ??
      state.fixtures[0]?.id ??
      "sample_g9";
    els.fixtureSelect.value = state.activeFixture;
    await loadModel(state.activeFixture);
  } catch (err) {
    toast(`Catalog load error: ${err.message}`);
  }
}

// Animation loop
let lastFrame = performance.now();
let elapsed = 0;
const projVec = new THREE.Vector3();

function tick() {
  requestAnimationFrame(tick);
  const now = performance.now();
  const dt = Math.min((now - lastFrame) / 1000, 0.1);
  lastFrame = now;
  elapsed += dt;

  if (state.sunPlaying) {
    state.sunHour += dt * 0.7;
    if (state.sunHour > 15.0) state.sunHour = 9.0;
    els.sunSlider.value = state.sunHour.toFixed(2);
    updateSunLight();
  }

  if (state.liftMotion) {
    const top = state.model?.building?.roof_top_m || 30;
    if (animatedLiftCar) {
      const phase = (Math.sin(elapsed * 0.35) + 1) * 0.5;
      animatedLiftCar.position.y = 1.2 + phase * (top - 2.5);
    }
  }
  if (parking) {
    parking.labels.visible = state.showLabels;
    parking.tick?.(dt);
  }

  if (state.cameraAnim) {
    const alpha = Math.min(1, dt * 5.2);
    camera.position.lerp(state.cameraAnim.toPos, alpha);
    controls.target.lerp(state.cameraAnim.toTarget, alpha);
    if (
      camera.position.distanceTo(state.cameraAnim.toPos) < 0.002 &&
      controls.target.distanceTo(state.cameraAnim.toTarget) < 0.002
    ) {
      camera.position.copy(state.cameraAnim.toPos);
      controls.target.copy(state.cameraAnim.toTarget);
      state.cameraAnim = null;
    }
  }

  controls.update();
  renderer.render(scene, camera);

  // Update live 2D HUD compass needle from camera forward direction (-Z = North, +X = East)
  if (els.hudCompassNeedle && els.hudCompassLabel) {
    const fwd = new THREE.Vector3();
    camera.getWorldDirection(fwd);
    const bearingDeg = ((Math.atan2(fwd.x, -fwd.z) * 180) / Math.PI + 360) % 360;
    const ring = els.hudCompassNeedle.parentElement;
    ring.style.setProperty("--north-angle", `${-bearingDeg}deg`);
    ring.style.setProperty("--text-angle", `${bearingDeg}deg`);
    const dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
    const cardinal = dirs[Math.round(bearingDeg / 45) % 8];
    els.hudCompassLabel.textContent = `Facing ${cardinal} (${Math.round(bearingDeg) % 360}°)`;
  }

  // Project 3D HTML callouts and clip them cleanly against the active section plane
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const c of callouts) {
    const sysVisible =
      systemGroups.get(c.systemId).visible &&
      (!c.layer || chainVisible(c.layer)) &&
      (!parkingView() || (state.activePreset === "ground" && (c.systemId === "existing" || (c.systemId === "parking" && state.model.ground_parking))));
    worldRoot.localToWorld(projVec.copy(c.pos));
    const clipped = state.sectionEnabled && clipPlane.distanceToPoint(projVec) < 0;
    if (
      !state.showLabels ||
      !sysVisible ||
      clipped ||
      (state.activePreset === "plan" && c.systemId !== "site")
    ) {
      c.el.style.display = "none";
      continue;
    }
    projVec.project(camera);
    if (projVec.z > 1 || projVec.z < -1) {
      c.el.style.display = "none";
      continue;
    }
    c.el.style.display = "block";
    c.el.style.left = `${(projVec.x * 0.5 + 0.5) * w}px`;
    c.el.style.top = `${(-projVec.y * 0.5 + 0.5) * h}px`;
  }
}

init();
tick();
