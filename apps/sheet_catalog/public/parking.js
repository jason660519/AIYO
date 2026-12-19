import * as THREE from "three";

const ui = Object.fromEntries(
  ["bay", "enter", "exit", "pause", "seek", "phase", "controls"].map((id) => [
    id,
    document.getElementById("ev-" + id),
  ]),
);

export function createParking(group, deck, option, { box, mat, point, focus, clipPlane }) {
  const floor = deck.elevation_m;
  const lift = deck.car_lift;
  const drive = deck.ground_driveway;
  const active = Boolean(deck.vehicle);
  const labels = new THREE.Group();
  const context = new THREE.Group();
  group.add(labels, context);
  context.visible = false;
  ui.controls.hidden = !active;

  function block(parent, w, h, d, color, x, y, z, info) {
    const mesh = box(w, h, d, mat({ color, roughness: 0.68 }), info);
    mesh.position.copy(point(x, y, z));
    parent.add(mesh);
    return mesh;
  }
  function mark(text, x, y, z, w, h, color = "#ffffff", parent = labels) {
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil((128 * w) / h);
    canvas.height = 128;
    const ctx = canvas.getContext("2d");
    ctx.font = "bold 94px Arial";
    ctx.fillStyle = color;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, canvas.width / 2, 66, canvas.width - 4);
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    const label = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({
        map,
        transparent: true,
        depthWrite: false,
        clippingPlanes: [clipPlane],
      }),
    );
    label.rotation.x = -Math.PI / 2;
    label.position.copy(point(x, y, z));
    parent.add(label);
    return label;
  }

  const liftInfo = {
    title: "G ↕ B1 · Vehicle lift",
    detail: `${lift.w} × ${lift.d} m · Vertical travel only`,
    sheet_id: "A-308",
  };
  const platform = block(group, lift.w, 0.12, lift.d, "#116e87", lift.cx, lift.cy, -0.06, liftInfo);
  for (const r of deck.jambs || []) {
    block(
      group,
      r.w,
      deck.depth_m + 2.5,
      r.d,
      "#50768b",
      r.x + r.w / 2,
      r.y + r.d / 2,
      (2.5 + floor) / 2,
      liftInfo,
    );
  }
  for (const col of deck.columns || []) {
    block(group, col.w, deck.depth_m, col.d, "#374c59", col.cx, col.cy, floor / 2, {
      title: "Proposed perimeter support",
      detail: deck.status,
      sheet_id: "A-151",
    });
  }
  block(group, drive.w, 0.08, drive.d, "#536878", drive.x + drive.w / 2, drive.y + drive.d / 2, 0.025, {
    title: "G · EV handover",
    detail: "Level approach to vehicle lift",
    sheet_id: "A-100",
  });
  const laneX = drive.x + drive.w / 2;
  for (const x of [drive.x + 0.1, drive.x + drive.w - 0.1]) {
    const end = lift.y;
    block(group, 0.08, 0.02, end - drive.y, "#fafaf9", x, (end + drive.y) / 2, 0.078);
  }
  block(group, drive.w - 0.25, 0.02, 0.13, "#fbbf24", lift.cx, lift.y - 0.35, 0.08);
  const hold = mark("HOLD", laneX, 1.25, 0.13, 2.4, 0.92);
  const liftLabel = mark("LIFT", lift.cx, lift.cy - 1.8, 0.1, 2.55, 1);
  const groundLabels = new THREE.Group();
  labels.add(groundLabels);
  if (active) {
    const east = drive.side === "EAST";
    const W = 17.2;
    const mx = (x) => (east ? W - x : x);
    for (const [text, x, y, w] of [
      [east ? "60 UNION" : "66 UNION", mx(19.6), 3.1, 3.4],
      ["64 UNION", mx(6.4), 1.6, 3.5],
      ["LOBBY", mx(6.4), 8, 3.2],
      [drive.side_gaps_m.paving.toFixed(2) + " m", mx(16.12), 2.1, 1.92],
    ]) {
      const label = mark(text, x, y, 0.21, w, 0.9, "#173643", groundLabels);
      label.rotation.z = Math.PI;
    }
  }
  function setView(view) {
    context.visible = view === "b1";
    groundLabels.visible = view === "ground";
    liftLabel.rotation.z = hold.rotation.z = view === "ground" ? Math.PI : 0;
  }
  const roadY = drive.y;
  block(context, 24, 0.08, 7, "#364958", deck.excavation.x + deck.excavation.w / 2, roadY, -0.035);
  mark(active ? "UNION ROAD" : "FRONT STREET", lift.cx + (drive.side === "EAST" ? 7 : -7), roadY, 0.03, 6, 1.5, "#ffffff", context);
  for (const a of option.aisles || deck.aisles) {
    block(
      group,
      a.w,
      0.025,
      a.d,
      "#477c80",
      a.x + a.w / 2,
      a.y + a.d / 2,
      floor + (a.id === "spine" ? 0.03 : 0.02),
    );
    if (a.id !== "spine") {
      for (let x = a.x + 0.55; x < a.x + a.w - 0.3; x += 1.25) {
        block(group, 0.58, 0.02, 0.065, "#bcdbd7", x, a.center_y, floor + 0.06);
      }
    }
  }
  function vehicle(color, info) {
    const car = new THREE.Group();
    group.add(car);
    const { w, d, h } = deck.vehicle;
    function part(width, height, depth, paint, x, y, z) {
      const obj = box(width, height, depth, mat({ color: paint, roughness: 0.42, metalness: 0.2 }), info);
      obj.position.set(x, y, z);
      car.add(obj);
    }
    part(w, 0.68, d, color, 0, 0.59, 0);
    part(w * 0.91, 0.5, d * 0.66, "#193848", 0, 1.17, -0.16);
    part(w * 0.85, 0.14, d * 0.49, color, 0, h - 0.07, -0.16);
    for (const side of [-1, 1]) {
      part(0.42, 0.11, 0.05, "#fff5bb", side * 0.57, 0.65, d / 2 - 0.025);
      part(0.44, 0.1, 0.05, "#e24535", side * 0.57, 0.65, -d / 2 + 0.025);
      for (const z of [-1.45, 1.45]) {
        const wheel = new THREE.Mesh(
          new THREE.CylinderGeometry(0.33, 0.33, 0.2, 20),
          mat({ color: "#17242e" }),
        );
        wheel.rotation.z = Math.PI / 2;
        wheel.position.set(side * (w / 2 - 0.1), 0.33, z);
        car.add(wheel);
      }
    }
    return car;
  }
  const spaces = option.bays.map((b) => {
    const info = { bay: b.id, title: "B1 · " + b.id, detail: option.clearance, sheet_id: "A-151" };
    const tile = block(group, b.w, 0.045, b.d, "#dae5e8", b.cx, b.cy, floor + 0.035, info);
    const car = active ? vehicle("#8faabc", info) : null;
    car?.position.copy(point(b.cx, b.cy, floor + 0.065));
    const label = mark(b.id, b.cx, b.cy, floor + (active ? 1.65 : 0.08), 1.74, 1.05, "#061f2d");
    return { b, tile, car, label };
  });
  if (!active) return { labels, setView };
  const ev = vehicle("#ffad23", {
    title: "Omnidirectional EV",
    detail: "1.80 × 4.60 m · fixed heading",
    sheet_id: "A-152",
  });
  const route = new THREE.Group();
  group.add(route);
  let time = 0,
    length = 0,
    direction = 1,
    playing = false,
    segments = [];
  function draw() {
    const s = segments.find((s) => time <= s.end) || segments.at(-1);
    const t = Math.min(1, Math.max(0, (time - s.start) / (s.end - s.start)));
    ev.position.lerpVectors(s.from, s.to, t * t * (3 - 2 * t));
    platform.position.y = ev.position.y - 0.06;
    liftLabel.position.y = platform.position.y + 0.13;
    ui.seek.value = String((time / length) * 1000);
    ui.pause.textContent = playing ? "Pause" : "Resume";
    ui.pause.disabled = !playing && (time === 0 || time === length);
    const phase = time === 0 ? "G · Ready" : time === length ? "B1 · Parked" : s.name;
    ui.phase.textContent =
      ui.bay.value + "  /  " + phase + "  /  " + (ev.position.y - 0.075).toFixed(2) + " m";
  }
  function select(id) {
    const selected = spaces.find((s) => s.b.id === id) || spaces.find((s) => s.b.row === 3);
    ui.bay.value = selected.b.id;
    for (const s of spaces) {
      s.car.visible = s !== selected;
      s.label.position.y = floor + (s === selected ? 0.08 : 1.65);
      s.tile.material.color.set(s === selected ? "#ffbd48" : "#dae5e8");
    }
    for (const mesh of route.children) {
      mesh.geometry.dispose();
      mesh.material.dispose();
    }
    route.clear();
    playing = false;
    time = 0;
    length = 0;
    segments = [];
    direction = 1;
    const points = [
      ...drive.entry_path.map(([x, y]) => point(x, y, 0.075)),
      ...selected.b.path.map(([x, y]) => point(x, y, floor + 0.075)),
    ];
    for (let i = 1; i < points.length; i++) {
      const from = points[i - 1],
        to = points[i],
        vertical = from.y !== to.y;
      const lateral = from.x !== to.x;
      let name = lateral ? "B1 · Side shift" : "B1 · Straight";
      if (from.y > 0) name = i === 1 ? "G · Approach" : "G · Handover";
      if (vertical) name = "Car lift";
      const start = length;
      length += vertical ? 2.7 : Math.max(0.9, from.distanceTo(to) / 4);
      segments.push({ from, to, start, end: length, name });
      if (vertical) continue;
      const line = box(
        Math.abs(from.x - to.x) + 0.14,
        0.018,
        Math.abs(from.z - to.z) + 0.14,
        mat({ color: "#ffb52b", emissive: "#a54d00" }),
      );
      line.position.lerpVectors(from, to, 0.5);
      line.position.y += 0.015;
      route.add(line);
    }
    draw();
  }
  ui.bay.replaceChildren(...option.bays.map((b) => new Option(b.id + " · Row " + b.row, b.id)));
  select();
  ui.bay.onchange = () => {
    select(ui.bay.value);
    focus();
  };
  function run(sign) {
    focus();
    if (sign === 1 && time === length) time = 0;
    if (sign === -1 && time === 0) time = length;
    direction = sign;
    playing = true;
    draw();
  }
  ui.enter.onclick = () => run(1);
  ui.exit.onclick = () => run(-1);
  ui.pause.onclick = () => {
    focus();
    playing = !playing;
    draw();
  };
  ui.seek.oninput = () => {
    focus();
    playing = false;
    time = (length * Number(ui.seek.value)) / 1000;
    draw();
  };
  return {
    labels,
    setView,
    select,
    tick(dt) {
      if (!playing) return;
      time = Math.min(length, Math.max(0, time + dt * direction));
      if (time === 0 || time === length) playing = false;
      draw();
    },
  };
}
