// Existing Site Model layers (from /api/model3d -> site_model).
// Local lot-frame items live under worldRoot (already rotated to true north);
// map-grid items (orthophoto, WebODM mesh) live under a scene anchor rotated by -grid convergence.
import * as THREE from "three";

export const LAYERS = [
  { id: "ortho", label: "Orthophoto basemap (WebODM 2018)", on: true },
  { id: "controls", label: "Lot corners & fit residuals", on: true },
  { id: "neighbours", label: "Neighbour buildings", on: true, panel: "show" },
  { id: "buildings", label: "Roof outlines (raw point cloud)", on: false },
  { id: "trees", label: "Trees", on: true, panel: "show" },
  { id: "poles", label: "Power poles", on: true },
  { id: "wires", label: "Overhead wires (estimated)", on: true },
];

export function gridAnchorRotation(sm) {
  return THREE.MathUtils.degToRad(-sm.frame.grid_convergence_deg);
}

// UTM -> lot frame (px toward 66 Union / west, py toward rear / south)
function utmToLocal(sm, e, n) {
  const [cx, cy] = sm.frame.site_centre_local;
  const [ce, cn] = sm.frame.site_centre_utm;
  const a = THREE.MathUtils.degToRad(sm.frame.rotation_grid_deg);
  const de = e - ce;
  const dn = n - cn;
  const re = de * Math.cos(a) + dn * Math.sin(a);
  const rn = -de * Math.sin(a) + dn * Math.cos(a);
  return [cx - re, cy - rn];
}

export function placeWebOdm(sm, root, anchor) {
  const [ce, cn] = sm.frame.site_centre_utm;
  const [oe, on] = sm.webodm.offset_utm;
  root.rotation.set(-Math.PI / 2, 0, 0);
  root.position.set(-(ce - oe), -(sm.webodm.ground_z ?? 0), cn - on);
  anchor.rotation.y = gridAnchorRotation(sm);
}

export function buildExistingSite(sm, { group, geoAnchor, sitePoint, clipPlane, addCallout }) {
  const layers = new Map();
  for (const l of LAYERS) {
    const g = new THREE.Group();
    g.name = `existing_${l.id}`;
    (l.id === "ortho" ? geoAnchor : group).add(g);
    layers.set(l.id, g);
  }
  geoAnchor.rotation.y = gridAnchorRotation(sm);
  const clip = (params) => new THREE.MeshStandardMaterial({ ...params, clippingPlanes: [clipPlane] });
  const pickables = [];
  const label = (text, pos, layer, variant = "") => addCallout(text, pos, "existing", variant, layers.get(layer));

  // Orthophoto: a single textured plane in grid coordinates, sitting just under the lot fill.
  const tile = sm.orthophoto;
  if (tile) {
    const [e0, n0, e1, n1] = tile.bounds_utm;
    const [ce, cn] = sm.frame.site_centre_utm;
    const tex = new THREE.TextureLoader().load(tile.url);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    const plane = new THREE.Mesh(
      new THREE.PlaneGeometry(e1 - e0, n1 - n0),
      new THREE.MeshLambertMaterial({ map: tex, clippingPlanes: [clipPlane] }),
    );
    plane.rotation.x = -Math.PI / 2;
    plane.position.set((e0 + e1) / 2 - ce, 0.0, -((n0 + n1) / 2 - cn));
    plane.receiveShadow = true;
    layers.get("ortho").add(plane);
  }

  // Control points: DP corner (lot frame) vs orthophoto pick (map), joined by the residual.
  const cpMat = new THREE.MeshBasicMaterial({ color: "#dc2626" });
  const pickMat = new THREE.MeshBasicMaterial({ color: "#facc15" });
  for (const cp of sm.control_points) {
    const a = sitePoint(cp.local[0], cp.local[1], 0.18);
    const [mx, my] = utmToLocal(sm, cp.utm[0], cp.utm[1]);
    const b = sitePoint(mx, my, 0.18);
    const s1 = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), cpMat);
    s1.position.copy(a);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.06, 8, 24), pickMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.copy(b);
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: "#facc15" }));
    s1.userData.inspect = {
      title: `${cp.id} · ${cp.label || "Control point"}`,
      detail: `DP corner (${cp.local.join(", ")}) vs orthophoto pick · residual ${cp.residual_m.toFixed(3)} m · ${cp.method || ""}`,
      sheet_id: "A-040",
    };
    pickables.push(s1);
    layers.get("controls").add(s1, ring, line);
    label(`${cp.id} ±${cp.residual_m.toFixed(2)} m`, sitePoint(cp.local[0], cp.local[1], 1.6), "controls");
  }

  // Roof outlines from the point cloud: dashed, at eave height, so the parametric neighbours can be checked.
  for (const b of sm.landmarks.buildings) {
    if (b.side === "CONTEXT") continue;
    const pts = b.footprint_local.map(([x, y]) => sitePoint(x, y, b.eave_m));
    pts.push(pts[0].clone());
    const colour = b.status === "demolish" ? "#94a3b8" : "#ea580c";
    const line = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineDashedMaterial({ color: colour, dashSize: 0.8, gapSize: 0.45, clippingPlanes: [clipPlane] }),
    );
    line.computeLineDistances();
    layers.get("buildings").add(line);
    const ridge = sitePoint(b.local[0], b.local[1], b.ridge_m + 0.6);
    label(
      `${b.id} roof ${b.roof_extent_m[0]}×${b.roof_extent_m[1]} m · ridge ${b.ridge_m} m${b.status === "demolish" ? " · demolish" : ""}`,
      ridge,
      "buildings",
      b.status === "demolish" ? "" : "cloud",
    );
  }

  // One subgroup per lot so each neighbour can be shown or hidden on its own.
  const subgroups = new Map();
  const sub = (key, parent) => {
    if (!subgroups.has(key)) {
      const g = new THREE.Group();
      g.name = key;
      parent.add(g);
      subgroups.set(key, g);
    }
    return subgroups.get(key);
  };
  for (const b of sm.landmarks.buildings) {
    if (b.side === "CONTEXT" || b.side === "SUBJECT" || b.status === "demolish") continue;
    const g = sub(`building:${b.id}`, layers.get("neighbours"));
    const labelHere = (t, p) => addCallout(t, p, "existing", "cloud", g);
    buildMassing(b.massing ? b : { ...b, massing: estimatedMassing(b) }, g, { sitePoint, clip, pickables, label: labelHere });
  }

  // Trees outside the subject lot are retained; lot trees go with the redevelopment.
  const trunkMat = clip({ color: "#6b4f3a", roughness: 0.9 });
  const crownMat = clip({ color: "#4d7c3a", roughness: 0.95, flatShading: true });
  for (const t of sm.landmarks.trees) {
    if (t.on_subject_lot) continue;
    const h = t.height_m;
    const r = Math.min(t.crown_r_m, h * 0.55);
    const trunkH = Math.max(1.2, h - 1.6 * r);
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, trunkH, 8), trunkMat);
    trunk.position.copy(sitePoint(t.local[0], t.local[1], trunkH / 2));
    const crown = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), crownMat);
    crown.scale.y = Math.min(1, (h - trunkH * 0.8) / (2 * r));
    crown.position.copy(sitePoint(t.local[0], t.local[1], h - r * crown.scale.y));
    for (const m of [trunk, crown]) {
      m.castShadow = true;
      m.userData.inspect = {
        title: `${t.id} · ${t.kind.replaceAll("_", " ")}`,
        detail: `Height ${h} m · crown r ${t.crown_r_m} m · ${t.status} · ${t.source}`,
        sheet_id: "A-040",
      };
      pickables.push(m);
    }
    sub(`trees:${t.kind}`, layers.get("trees")).add(trunk, crown);
  }

  // Poles: base from vertical point continuity; estimated poles drawn translucent.
  const poleTops = new Map();
  for (const p of sm.landmarks.poles) {
    const h = Math.max(p.top_m, 8.5);
    const estimated = p.confidence !== "detected";
    const mat = clip({ color: "#8a7f73", roughness: 0.8, transparent: estimated, opacity: estimated ? 0.45 : 1 });
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.17, h, 10), mat);
    pole.position.copy(sitePoint(p.local[0], p.local[1], h / 2));
    pole.castShadow = true;
    const arm = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 0.12), mat);
    arm.position.copy(sitePoint(p.local[0], p.local[1], h - 0.6));
    pole.userData.inspect = {
      title: `${p.id} · power pole${estimated ? " (estimated)" : ""}`,
      detail: `Lot frame (${p.local.join(", ")}) · top ≈ ${p.top_m} m above ground · ${p.source}. ${p.note || ""}`,
      sheet_id: "A-040",
    };
    pickables.push(pole);
    layers.get("poles").add(pole, arm);
    poleTops.set(p.id, { p, h });
    label(`${p.id}${estimated ? " ?" : ""}`, sitePoint(p.local[0], p.local[1], h + 0.9), "poles", estimated ? "" : "hold");
  }

  // Wires: three conductors with a parabolic sag between aligned poles (route inferred, not measured).
  const wireMat = new THREE.LineBasicMaterial({ color: "#1f2937", transparent: true, opacity: 0.85, clippingPlanes: [clipPlane] });
  for (const w of sm.landmarks.wires || []) {
    const a = poleTops.get(w.from);
    const b = poleTops.get(w.to);
    if (!a || !b) continue;
    const pa = sitePoint(a.p.local[0], a.p.local[1], a.h - 0.55);
    const pb = sitePoint(b.p.local[0], b.p.local[1], b.h - 0.55);
    const along = pb.clone().sub(pa).setY(0).normalize();
    const across = new THREE.Vector3(-along.z, 0, along.x);
    const sag = 0.025 * w.span_m;
    for (const off of [-0.9, 0, 0.9]) {
      const pts = [];
      for (let i = 0; i <= 24; i++) {
        const f = i / 24;
        const v = pa.clone().lerp(pb, f).addScaledVector(across, off);
        v.y -= 4 * sag * f * (1 - f);
        pts.push(v);
      }
      layers.get("wires").add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), wireMat));
    }
  }

  // Driveway conflicts from the CAD service: a red ring and a FAIL tag at the object.
  const failMat = new THREE.MeshBasicMaterial({ color: "#dc2626", transparent: true, opacity: 0.85, side: THREE.DoubleSide });
  for (const c of sm.conflicts || []) {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.25, 40), failMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.copy(sitePoint(c.local[0], c.local[1], 0.12));
    ring.userData.inspect = { title: `FAIL · ${c.id} ${c.kind}`, detail: c.message, sheet_id: "A-100" };
    pickables.push(ring);
    layers.get("poles").add(ring);
    addCallout(`FAIL ${c.id} in driveway`, sitePoint(c.local[0], c.local[1], 10.5), "existing", "hold", layers.get("poles"));
  }

  return { layers, subgroups, pickables };
}

// Lots without a massing config: a plain hip roof on the roof box, capped so canopy spikes do not become roofs.
function estimatedMassing(b) {
  const [x0, y0, x1, y1] = b.footprint_local[0].concat(b.footprint_local[2]);
  const eave = Math.max(2.6, Math.min(b.eave_m, 7));
  const alongY = y1 - y0 >= x1 - x0;
  const half = (alongY ? x1 - x0 : y1 - y0) / 2;
  const rise = Math.min(Math.max(b.ridge_m - eave, 1.2), half * Math.tan(THREE.MathUtils.degToRad(25)));
  return {
    body_roof_box: [x0, y0, x1, y1],
    eave_m: +eave.toFixed(1),
    ridge_m: +(eave + rise).toFixed(1),
    ridge_axis: alongY ? "y" : "x",
    ridge_pos: alongY ? (x0 + x1) / 2 : (y0 + y1) / 2,
    hip_inset_m: [half, half],
    pitch_deg: +THREE.MathUtils.radToDeg(Math.atan(rise / half)).toFixed(0),
    roof_form: "hip",
    storeys: Math.max(1, Math.round(eave / 3)),
    units: 1,
    wall_colour: "#b8aa98",
    low_parts: [],
    estimated: true,
  };
}

// Neighbour massing measured from the point cloud: walls, windows, hip/gable roof, party walls, low parts.
const OVERHANG = 0.45;

function buildMassing(b, group, { sitePoint, clip, pickables, label }) {
  const m = b.massing;
  const [bx0, by0, bx1, by1] = m.body_roof_box;
  const e = m.eave_m;
  const r = m.ridge_m;
  const wallMat = clip({ color: m.wall_colour, roughness: 0.88 });
  const roofMat = clip({ color: m.roof_colour || "#7a6a63", roughness: 0.82, side: THREE.DoubleSide, flatShading: true });
  const glassMat = clip({ color: "#27313b", roughness: 0.3, metalness: 0.2 });
  const inspect = {
    title: `${b.id} · ${b.address}`,
    detail: `${b.lot_id ? `Lot ${b.lot_id} · ` : ""}${b.built_form || ""}${m.estimated ? " · estimated box from roof outline, not measured" : ""} · eave ${e} m / ridge ${r} m · ${m.roof_form} roof ${m.pitch_deg}° · ${b.source} (heights above WebODM ground, not AHD)`,
    sheet_id: "A-040",
  };
  const add = (mesh, pick = true) => {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData.inspect = inspect;
    if (pick) pickables.push(mesh);
    group.add(mesh);
    return mesh;
  };
  const box = (x0, y0, x1, y1, z0, z1, mat) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(Math.abs(x1 - x0), z1 - z0, Math.abs(y1 - y0)), mat);
    mesh.position.copy(sitePoint((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2));
    return mesh;
  };

  // Walls sit inside the eave line by the overhang.
  const wx0 = bx0 + OVERHANG;
  const wx1 = bx1 - OVERHANG;
  const wy0 = by0 + OVERHANG;
  const wy1 = by1 - OVERHANG;
  add(box(wx0, wy0, wx1, wy1, 0, e, wallMat));

  // Windows: one band per storey on every face.
  const fh = e / m.storeys;
  const winH = Math.min(1.4, fh - 1.1);
  const faces = [
    [wx0, wy0, wx1, wy0, 0, -1],
    [wx0, wy1, wx1, wy1, 0, 1],
    [wx0, wy0, wx0, wy1, -1, 0],
    [wx1, wy0, wx1, wy1, 1, 0],
  ];
  for (let k = 0; k < m.storeys; k++) {
    const z = k * fh + 0.95 + winH / 2;
    for (const [ax, ay, cx, cy, nx, ny] of faces) {
      const len = Math.hypot(cx - ax, cy - ay);
      const n = Math.max(1, Math.floor(len / 3.2));
      for (let i = 0; i < n; i++) {
        const f = (i + 0.5) / n;
        const px = ax + (cx - ax) * f + nx * 0.04;
        const py = ay + (cy - ay) * f + ny * 0.04;
        const along = Math.abs(cx - ax) > Math.abs(cy - ay);
        const w = new THREE.Mesh(new THREE.BoxGeometry(along ? 1.3 : 0.08, winH, along ? 0.08 : 1.3), glassMat);
        w.position.copy(sitePoint(px, py, z));
        group.add(w);
      }
    }
  }

  // Roof from the eave rectangle; (u, v) = (cross, along) the ridge.
  const alongY = m.ridge_axis === "y";
  const P = (u, v, h) => (alongY ? sitePoint(u, v, h) : sitePoint(v, u, h));
  const [u0, u1, v0, v1] = alongY ? [bx0, bx1, by0, by1] : [by0, by1, bx0, bx1];
  const [ha, hb] = Array.isArray(m.hip_inset_m) ? m.hip_inset_m : [m.hip_inset_m, m.hip_inset_m];
  const A = P(u0, v0, e);
  const B = P(u1, v0, e);
  const C = P(u1, v1, e);
  const D = P(u0, v1, e);
  const R1 = P(m.ridge_pos, v0 + ha, r);
  const R2 = P(m.ridge_pos, v1 - hb, r);
  const tri = (pts) => new THREE.BufferGeometry().setFromPoints(pts);
  const slopes = [A, R1, R2, A, R2, D, B, C, R2, B, R2, R1];
  const ends = [A, B, R1, D, R2, C];
  const roofGeo = tri(m.roof_form === "gable" && ha === 0 && hb === 0 ? slopes : [...slopes, ...ends]);
  roofGeo.computeVertexNormals();
  add(new THREE.Mesh(roofGeo, roofMat));
  if (m.roof_form === "gable" && ha === 0 && hb === 0) {
    const gable = tri(ends.map((p) => p.clone()));
    gable.computeVertexNormals();
    add(new THREE.Mesh(gable, clip({ color: m.wall_colour, roughness: 0.88, side: THREE.DoubleSide })), false);
  }

  // Party walls (equal split along the ridge) shown as dark lines over the roof.
  if (m.units > 1) {
    const lineMat = new THREE.LineBasicMaterial({ color: "#2f2a28" });
    for (let k = 1; k < m.units; k++) {
      const v = v0 + ((v1 - v0) * k) / m.units;
      const pts = [P(u0, v, e + 0.08), P(m.ridge_pos, v, r + 0.08), P(u1, v, e + 0.08)];
      group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat));
    }
  }

  // Low attached parts: balcony stacks (66) or single-storey porches / garages (60).
  const slabMat = clip({ color: "#d8d0c4", roughness: 0.8 });
  const railMat = clip({ color: "#9fb3bf", roughness: 0.2, transparent: true, opacity: 0.45 });
  for (const part of m.low_parts) {
    const [x0, y0, x1, y1] = part.box;
    const h = part.height_m;
    if (part.kind === "balcony") {
      for (let z = fh; z < h - 0.5; z += fh) {
        add(box(x0, y0, x1, y1, z - 0.18, z, slabMat), false);
        add(box(x0, y0, x1, y1, z, z + 1.0, railMat), false);
      }
      add(box(x0, y0, x1, y1, h - 0.15, h, roofMat), false);
    } else {
      add(box(x0, y0, x1, y1, 0, h - 0.2, wallMat));
      add(box(x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, h - 0.2, h, roofMat), false);
    }
  }

  label(`${b.id} ${m.estimated ? "≈ estimated" : `eave ${e} m · ridge ${r} m · ${m.roof_form}`}`, sitePoint((bx0 + bx1) / 2, (by0 + by1) / 2, r + 1.2));
}
