"""LiMi model → limi_attributes.csv (one row per attribute, with its tier, M&M flag, type and allowed values).

    python reference/limi-model/extract.py <NBO_MicroscopyMetadataSpecifications_ALL.xlsx> <out.csv>

Reads the workbook's XML directly (openpyxl rejects one of its style entries). Sheets read: the
three hardware specification sheets. Class = the top level of a sheet, attribute = the levels below.
"""

import csv
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
SHEETS = {"NBO-Core+Basic Specs_v2.10": "Core+Basic", "NBO-Adv-Confoc Specs+Sett_v2.10": "Advanced+Confocal",
          "NBO-Calib-Perf Specs+Sett_v2.10": "Calibration+Performance"}


def column(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def sheets(path):
    z = zipfile.ZipFile(path)
    strings = ["".join(t.text or "" for t in si.iter("{%s}t" % NS["m"]))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        target = rels[s.get("{%s}id" % NS["r"])].lstrip("/")
        rows = []
        for row in ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target)).iter("{%s}row" % NS["m"]):
            cells = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                if c.get("t") == "inlineStr":
                    cells[column(c.get("r"))] = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                elif v is not None:
                    cells[column(c.get("r"))] = strings[int(v.text)] if c.get("t") == "s" else v.text
            if cells:
                rows.append([cells.get(i) for i in range(max(cells) + 1)])
        out[s.get("name")] = rows
    return out


def flat(rows, extension):
    """Pure: one sheet → [dict]. The header row is the first with 'Tier'; the columns between 'M&M' and
    'Description' are the levels of the hierarchy; path = the names above a row and its own."""
    start = next(i for i, r in enumerate(rows) if "Tier" in [str(c).strip() for c in r])
    head = [str(h or "").strip() for h in rows[start]]
    idx = {k: head.index(k) for k in ("Tier", "M&M", "Description", "Data type", "Allowed values")}
    ome = next((i for i, h in enumerate(head) if h.startswith("OME 6")), None)
    first, last = idx["M&M"] + 1, idx["Description"]
    out, stack = [], {}
    for r in rows[start + 1:]:
        r = r + [None] * (len(head) + 2 - len(r))
        level = next((i for i in range(first, last) if r[i]), None)
        if level is None:
            continue
        stack = {k: v for k, v in stack.items() if k < level}
        stack[level] = str(r[level]).strip()
        path = [stack[k] for k in sorted(stack)]
        top = 1 if path[0] == "Instrument" and len(path) > 1 else 0          # "Instrument" only wraps the classes
        out.append({"extension": extension, "class": path[top], "attribute": path[-1], "depth": len(path) - 1 - top,
                    "path": " > ".join(path[top:]), "tier": r[idx["Tier"]] or "", "mm": "Y" if r[idx["M&M"]] == "Y" else "",
                    "datatype": r[idx["Data type"]] or "", "allowed": (r[idx["Allowed values"]] or "").replace("\n", " "),
                    "description": (r[idx["Description"]] or "").replace("\n", " ")[:300],
                    "ome": (r[ome] or "").replace("\n", " ") if ome is not None else ""})
    return out


def main(xlsx, out):
    found = sheets(xlsx)
    rows = [r for name, ext in SHEETS.items() for r in flat(found[name], ext)]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} attributes → {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
