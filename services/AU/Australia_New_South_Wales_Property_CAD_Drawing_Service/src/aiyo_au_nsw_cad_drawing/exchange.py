"""Model-space millimetres. Local study coordinates, no survey transform."""


def dxf(m, path, rev: str | None = None, include_b1: bool = False):
    records = []

    def emit(*pairs):
        records.extend(map(str, pairs))

    def ring(layer, points, z):
        for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
            emit(
                0,
                "LINE",
                8,
                layer,
                10,
                round(x * 1000),
                20,
                round(y * 1000),
                30,
                round(z * 1000),
                11,
                round(u * 1000),
                21,
                round(v * 1000),
                31,
                round(z * 1000),
            )

    def rect(layer, x, y, w, h, z):
        ring(layer, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], z)

    emit(
        0,
        "SECTION",
        2,
        "HEADER",
        9,
        "$ACADVER",
        1,
        "AC1009",
        0,
        "ENDSEC",
        0,
        "SECTION",
        2,
        "ENTITIES",
    )
    ring("LOT", m.vertices, 0)
    a, b, w, h = m.core
    for l in m.levels:
        z = l["elevation_m"]
        rec = 1.45 if l["id"] == "L8" else (2.60 if l["id"] == "L9" else 0.0)
        rect("PLATE_" + l["id"], m.x, m.y + rec, m.w, m.depth - rec, z)
        rect("CORE_" + l["id"], m.x + a, m.y + b, w, h, z)
    rect("ROOF", m.x, m.y + 2.60, m.w, m.depth - 2.60, m.top)
    if include_b1:
        tag = f"B1_EXCAVATION_{rev}" if rev else "B1_EXCAVATION"
        rect("PROPOSED_G9", m.x, m.y, m.w, m.depth, 0.0)
        rect(tag, 0.70, 5.50, 15.80, 28.20, -3.20)
        rect("CORE_TRANSFER_B1", m.x + a, m.y + b, w, h, -1.20)
        rect("CAR_LIFT_SHAFT", 9.675, 5.77, 3.45, 6.26, -3.20)
    emit(0, "ENDSEC", 0, "EOF")
    path.write_text("\n".join(records) + "\n")
