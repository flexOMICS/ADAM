"""The figures of the worked cases on How a record is built: study components and the chain inside them.
Run: python site-extra/make_case_figures.py pages/img   (the figures are committed; the build does not run this)"""
import sys
NAVY, ORANGE, GREY = "#1D3D6E", "#C8641E", "#4A5965"
BW, BH, COLW, ROWH = 190, 56, 235, 86
X0 = 40
COLS = {"biosample": 0, "specimen": 1, "acquisition": 2, "data": 3, "analysis": 4}
LABEL = {"biosample": "Biosample", "specimen": "Specimen", "acquisition": "Image acquisition",
         "data": "Image data", "analysis": "Analysis"}
HEAD = ["Biosample", "Specimen", "Image acquisition", "Image data", "Analysis"]

def figure(containers, edges, width=None, title_row=True):
    """containers: [(label, [(id, type, row)])]; row may be fractional. edges: [(from, to, dashed)]"""
    pos, out, y = {}, [], 34
    W = X0 * 2 + COLW * 4 + BW
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} @H@" width="{W}" height="@H@" font-family="Helvetica, Arial, sans-serif">')
    out.append('<defs><marker id="m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
               '<marker id="md" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % (NAVY, GREY))
    out.append(f'<rect width="{W}" height="@H@" fill="#FFFFFF"/>')
    # column headings
    for i, h in enumerate(HEAD):
        out.append(f'<text x="{X0 + i * COLW + BW / 2}" y="24" font-size="17" font-weight="700" fill="{GREY}" text-anchor="middle">{h.upper()}</text>')
    shapes = []
    for label, items in containers:
        rows = [r for _, _, r in items]
        top = y + 8
        h = 40 + (max(rows) - min(rows)) * ROWH + BH + 22
        shapes.append(f'<rect x="{X0 - 22}" y="{top}" width="{W - 2 * X0 + 44}" height="{h}" rx="18" fill="#EEF2F9" stroke="{NAVY}" stroke-width="2.5"/>')
        shapes.append(f'<text x="{X0 - 6}" y="{top + 26}" font-size="19" font-weight="700" fill="{NAVY}">{label}</text>')
        for id_, typ, r in items:
            bx = X0 + COLS[typ] * COLW
            by = top + 40 + (r - min(rows)) * ROWH
            pos[id_] = (bx, by)
            data = typ in ("data", "analysis")
            fill, stroke = ("#FBE9DC", ORANGE) if data else ("#FFFFFF", NAVY)
            shapes.append(f'<rect x="{bx}" y="{by}" width="{BW}" height="{BH}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
            shapes.append(f'<text x="{bx + BW / 2}" y="{by + 34}" font-size="21" font-weight="700" fill="#111111" text-anchor="middle">{id_}</text>')
        y = top + h
    for a, b, dashed in edges:
        (ax, ay), (bx, by) = pos[a], pos[b]
        x1, y1 = (ax + BW, ay + BH / 2) if bx > ax else (ax + BW / 2, ay + BH)
        x2, y2 = (bx - 2, by + BH / 2) if bx > ax else (bx + BW / 2, by - 2)
        col, mk = (GREY, "md") if dashed else (NAVY, "m")
        extra = ' stroke-dasharray="7 6"' if dashed else ""
        shapes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2.5"{extra} marker-end="url(#{mk})"/>')
    H = y + 62
    legend = (f'<rect x="{X0 - 22}" y="{H - 40}" width="26" height="18" rx="5" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>'
              f'<text x="{X0 + 14}" y="{H - 25}" font-size="16" fill="{GREY}">metadata of the sample and the acquisition</text>'
              f'<rect x="{X0 + 360}" y="{H - 40}" width="26" height="18" rx="5" fill="#FBE9DC" stroke="{ORANGE}" stroke-width="2.5"/>'
              f'<text x="{X0 + 396}" y="{H - 25}" font-size="16" fill="{GREY}">data and results</text>'
              f'<line x1="{X0 + 560}" y1="{H - 31}" x2="{X0 + 600}" y2="{H - 31}" stroke="{NAVY}" stroke-width="2.5" marker-end="url(#m)"/>'
              f'<text x="{X0 + 612}" y="{H - 25}" font-size="16" fill="{GREY}">comes from (derived_from)</text>')
    svg = "\n".join(out + shapes + [legend, "</svg>"]).replace("@H@", str(int(H)))
    return svg

CASES = {
 "1-single-chain": figure([("Study component", [("b1", "biosample", 0), ("s1", "specimen", 0), ("a1", "acquisition", 0), ("d1", "data", 0), ("n1", "analysis", 0)])],
    [("b1", "s1", 0), ("s1", "a1", 0), ("a1", "d1", 0), ("d1", "n1", 0)]),
 "2-several-specimens": figure([("Study component", [("b1", "biosample", 0.5), ("s1", "specimen", 0), ("s2", "specimen", 1), ("a1", "acquisition", 0), ("a2", "acquisition", 1), ("d1", "data", 0), ("d2", "data", 1), ("n1", "analysis", 0.5)])],
    [("b1", "s1", 0), ("b1", "s2", 0), ("s1", "a1", 0), ("s2", "a2", 0), ("a1", "d1", 0), ("a2", "d2", 0), ("d1", "n1", 0), ("d2", "n1", 0)]),
 "3-two-components": figure([("Study component 1", [("b1", "biosample", 0), ("s1", "specimen", 0), ("a1", "acquisition", 0), ("d1", "data", 0), ("n1", "analysis", 0)]),
                              ("Study component 2", [("s2", "specimen", 0), ("a2", "acquisition", 0), ("d2", "data", 0), ("n2", "analysis", 0)])],
    [("b1", "s1", 0), ("s1", "a1", 0), ("a1", "d1", 0), ("d1", "n1", 0), ("b1", "s2", 1), ("s2", "a2", 0), ("a2", "d2", 0), ("d2", "n2", 0)]),
 "4-shared-acquisition": figure([("Study component", [("b1", "biosample", 0), ("b2", "biosample", 1), ("s1", "specimen", 0), ("s2", "specimen", 1), ("a1", "acquisition", 0.5), ("d1", "data", 0.5), ("n1", "analysis", 0.5)])],
    [("b1", "s1", 0), ("b2", "s2", 0), ("s1", "a1", 0), ("s2", "a1", 0), ("a1", "d1", 0), ("d1", "n1", 0)]),
 "5-two-methods-one-analysis": figure([("Study component", [("b1", "biosample", 0.5), ("s1", "specimen", 0.5), ("a1", "acquisition", 0), ("a2", "acquisition", 1), ("d1", "data", 0), ("d2", "data", 1), ("n1", "analysis", 0.5)])],
    [("b1", "s1", 0), ("s1", "a1", 0), ("s1", "a2", 0), ("a1", "d1", 0), ("a2", "d2", 0), ("d1", "n1", 0), ("d2", "n1", 0)]),

 "6-replicates-one-analysis": figure([("Study component", [(f"b{i}", "biosample", i - 1) for i in range(1, 6)] + [(f"s{i}", "specimen", i - 1) for i in range(1, 6)] + [(f"a{i}", "acquisition", i - 1) for i in range(1, 6)] + [(f"d{i}", "data", i - 1) for i in range(1, 6)] + [("n1", "analysis", 2)])],
    [(f"{p}{i}", f"{q}{i}", 0) for i in range(1, 6) for p, q in (("b", "s"), ("s", "a"), ("a", "d"))] + [(f"d{i}", "n1", 0) for i in range(1, 6)]),
}
out = sys.argv[1]
for name, svg in CASES.items():
    open(f"{out}/record-case-{name}.svg", "w").write(svg)
print(list(CASES))
