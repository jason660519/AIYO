import * as THREE from "three";

const ROOM = { retail: "#d8a35d", lobby: "#7fb3a8", core: "#7a8a94", services: "#a7a08f" };

// At-grade EV court and ground floor rooms for options without a basement.
export function buildGroundCourt(court, floorHeight, { park, slabs, facade, structure }, { box, mat, point, label }) {
  function add(group, r, h, z, color, info, extra = {}) {
    const mesh = box(r.w, h, r.d, mat({ color, roughness: 0.75, ...extra }), info);
    mesh.position.copy(point(r.x + r.w / 2, r.y + r.d / 2, z));
    group.add(mesh);
    return mesh;
  }
  const paving = { title: "EV lane and aisle", detail: `Lane ${court.lane.w} m · Aisle ${court.aisle.d} m` };
  add(park, court.lane, 0.06, 0.1, "#536878", paving);
  add(park, court.aisle, 0.06, 0.1, "#5d7484", paving);
  if (court.shared_zone) add(park, court.shared_zone, 0.06, 0.1, "#e2b93b", { title: "Shared zone", detail: "Keep clear beside the accessible bay" });
  for (const b of court.bays) {
    const info = { title: `${b.id}${b.accessible ? " · accessible" : ""}`, detail: `${b.w.toFixed(2)} × ${b.d.toFixed(2)} m · nose in` };
    add(park, b, 0.06, 0.11, b.accessible ? "#3f7fbf" : "#dae5e8", info);
    const { w, d, h } = court.vehicle;
    const at = (cw, cd) => ({ x: b.cx - cw / 2, y: b.cy - cd / 2, w: cw, d: cd });
    add(park, at(w, d), 0.7, 0.55, "#8faabc", info, { metalness: 0.2 });
    add(park, at(w * 0.9, d * 0.6), h - 0.9, 0.9 + (h - 0.9) / 2, "#193848", info);
    label(b.id, point(b.cx, b.cy, 2.2));
  }
  for (const m of court.rooms) {
    const info = { title: `G · ${m.label}`, detail: `${(m.w * m.d).toFixed(1)} m² gross` };
    add(slabs, m, 0.16, 0.12, ROOM[m.use] || "#cbd5dc", info);
    if (m.use === "core") continue;
    const glazed = m.use === "retail" || m.use === "lobby";
    add(facade, m, floorHeight - 0.3, floorHeight / 2, glazed ? "#8fd0de" : "#b8b2a4", info, { transparent: true, opacity: glazed ? 0.35 : 0.8 });
    label(m.label, point(m.x + m.w / 2, m.y + m.d / 2, 1.6));
  }
  for (const c of court.columns) add(structure, c, floorHeight, floorHeight / 2, "#475569", { title: "Column", detail: "Clear of bays, lane and aisle · engineer to confirm" });
}
