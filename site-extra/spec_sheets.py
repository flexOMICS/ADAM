"""One spec sheet (PDF) per system profile → docs/downloads/specs/<id>.pdf.

The same data as the system page, laid out as an instrument specification sheet: description,
instrument, light sources, filter sets, objectives, detectors, software and environment, and
the acknowledgement. Run by build.sh: python site-extra/spec_sheets.py profiles docs <site>
"""

import os
import sys
from datetime import date
from pathlib import Path

import yaml
from fpdf import FPDF
from fpdf.fonts import FontFace
from profile_text import BOOKING_LABEL, environment_row, filter_text, light_row, out_of_service_text
from profile_text import label as enum_label
from profile_text import method as label

# The logo and the accent colour of the sheets. A facility sets its own with two environment variables:
#   ADAM_LOGO=path/to/logo.png   (PNG or JPG, drawn 32 mm wide, top right)
#   ADAM_ACCENT=1f3a6e           (hex colour of the headings and rules)
# Without them the sheets carry the ADAM logo and the ADAM blue.
LOGO = Path(os.environ.get("ADAM_LOGO") or Path(__file__).with_name("adam-logo.png"))


def _accent(text):
    try:
        text = text.strip().lstrip("#")
        return tuple(int(text[i : i + 2], 16) for i in (0, 2, 4)) if len(text) == 6 else None
    except ValueError:
        return None


INK, SOFT, LINE = (24, 34, 43), (74, 89, 101), (214, 222, 227)
ACCENT = _accent(os.environ.get("ADAM_ACCENT", "")) or (31, 58, 110)
LINKBLUE = (0, 90, 170)
# the core PDF fonts are Latin-1: replace what they cannot draw
PLAIN = str.maketrans({"–": "-", "—": "-", "’": "'", "“": '"', "”": '"', "→": "->", "≤": "<=", "≥": ">="})


def clean(value):
    return str(value or "").translate(PLAIN).encode("latin-1", "replace").decode("latin-1")


class Sheet(FPDF):
    def __init__(self, title, footer):
        super().__init__(format="A4")
        self.title_text, self.footer_text = title, footer
        self.set_margins(16, 16, 16)
        self.set_auto_page_break(True, 18)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*SOFT)
        self.cell(0, 4, clean(self.footer_text), align="L")
        self.cell(0, 4, f"{self.page_no()}/{{nb}}", align="R")

    def section(self, name):
        if self.get_y() > self.h - 40:
            self.add_page()
        self.ln(3)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*ACCENT)
        self.cell(0, 6, clean(name), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*ACCENT)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(1.5)

    def text(self, value, size=9, style=""):
        self.set_font("Helvetica", style, size)
        self.set_text_color(*INK)
        self.multi_cell(0, 4.6, clean(value), new_x="LMARGIN", new_y="NEXT")

    def table(self, head, rows, widths):
        if not rows:
            return
        shown = lambda v: (v[0] if isinstance(v, tuple) else v)                  # noqa: E731  (text, address) = a link
        keep = [n for n in range(len(widths)) if any(str(shown(r[n]) or "").strip() for r in rows)]   # no empty columns
        scale = sum(widths) / sum(widths[n] for n in keep)
        head = [head[n] for n in keep] if head else head
        rows = [[r[n] for n in keep] for r in rows]
        widths = [widths[n] * scale for n in keep]
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(*INK)
        self.set_draw_color(*LINE)
        with super().table(col_widths=widths, text_align="LEFT", line_height=4.6, first_row_as_headings=bool(head),
                           borders_layout="HORIZONTAL_LINES") as t:
            if head:
                r = t.row()
                for h in head:
                    r.cell(clean(h))
            for row in rows:
                r = t.row()
                for v in row:
                    if isinstance(v, tuple):                                       # a clickable word, not the address
                        r.cell(clean(v[0]), link=v[1], style=FontFace(color=LINKBLUE))
                    else:
                        r.cell(clean(v))




def part(number, url):
    """The Part number cell: the number, and 'datasheet' as a link when the part has an address."""
    if not url:
        return number or ""
    return (f"{number}  datasheet".strip(), url)


def sheet(s, facility, page_url, out):
    i = s["instrument"]
    pdf = Sheet(s["name"], f'{facility["name"]}, {facility["affiliation"]["name"]} · {facility["contact_email"]} · '
                           f"generated {date.today().isoformat()} from the system profile")
    pdf.alias_nb_pages()
    pdf.add_page()
    if LOGO.exists():                                     # top right, 32 mm wide
        pdf.image(str(LOGO), x=pdf.w - pdf.r_margin - 32, y=12, w=32)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*SOFT)
    pdf.cell(pdf.epw - 40, 4, clean(f'{facility["name"].upper()} · INSTRUMENT SPECIFICATION SHEET'), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*INK)
    pdf.cell(pdf.epw - 40, 10, clean(s["name"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    if s.get("out_of_service"):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(179, 38, 30)
        pdf.cell(0, 6, clean(out_of_service_text(s)), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    if s.get("description"):
        pdf.text(s["description"], 9.5)

    pdf.section("Instrument")
    ids = i.get("identifiers", {})
    made = f'{i.get("manufacturer", "")} {i.get("model", "")}'.strip()
    rows = [("Manufacturer, model", "" if made == s.get("name") else made),      # not when it only repeats the title
            ("Technique", i.get("technique")),
            ("Imaging methods", ", ".join(label(m) for m in s.get("imaging_methods", []))),
            (BOOKING_LABEL, ids.get("booking_system_id")), ("Serial number", ids.get("serial_number")),
            ("Facility ID", ids.get("internal_id")), ("Installed", s.get("installation_year")),
            ("Acquisition software", " ".join(str(v) for v in (s.get("software") or {}).values()))]
    pdf.table(None, [(k, v) for k, v in rows if v], (45, 135))

    if s.get("light_sources"):
        pdf.section("Light sources")
        pdf.table(("Light source", "Type", "Wavelength (nm)", "Power (mW)", "Part number"),
                  [(*light_row(light), part(light.get("catalog_number"), light.get("url"))) for light in s["light_sources"]],
                  (66, 24, 32, 24, 34))
    cubes = s.get("filter_sets", [])
    if cubes:
        pdf.section("Filter sets")
        pdf.table(("Name", "Light source", "Excitation", "Dichroic", "Emission", "Part number"),
                  [(f.get("name", ""), f.get("light_source", ""), filter_text(f.get("excitation")),
                    filter_text(f.get("dichroic")), filter_text(f.get("emission")), part(f.get("filter_cube"), f.get("url")))
                   for f in cubes], (40, 24, 24, 22, 24, 42))
    if s.get("objectives"):
        pdf.section("Objectives")
        pdf.table(("Magnification", "NA", "Immersion", "Correction", "Working distance", "Part number"),
                  [(o.get("magnification", ""), o.get("numerical_aperture", ""),
                    enum_label("ImmersionEnum", o["immersion"]) if o.get("immersion") else "",
                    (o.get("correction", "") + (f' {o["contrast_modulation"]}' if o.get("contrast_modulation") else "")).strip(),
                    f'{o["working_distance_mm"]:g} mm' if o.get("working_distance_mm") is not None else "", part(o.get("catalog_number"), o.get("url")))
                   for o in s["objectives"]], (24, 14, 30, 34, 32, 46))
    if s.get("detectors"):
        pdf.section("Detectors")
        pdf.table(("Detector", "Type", "Details", "Part number"),
                  [(" ".join(v for v in (d.get("manufacturer"), d.get("model")) if v),
                    enum_label("DetectorTypeEnum", d["type"]) if d.get("type") not in (None, "Other") else "",   # "Other" says nothing
                    d.get("details", ""), part(d.get("catalog_number"), d.get("url")))
                   for d in s["detectors"]], (50, 20, 78, 32))

    if s.get("environmental_control_devices"):
        pdf.section("Environmental control")
        pdf.table(("Device", "Temperature", "Humidity", "CO2", "O2", "Perfusion", "Range", "Details", "Part number"),
                  [(*environment_row(d)[:7], environment_row(d)[7], part(d.get("catalog_number"), d.get("url")))
                   for d in s["environmental_control_devices"]], (34, 24, 16, 16, 9, 14, 20, 28, 24))
    if s.get("other_equipment"):
        pdf.section("Other equipment")
        pdf.table(("Type", "Name", "Details", "Part number"),
                  [(enum_label("ComponentTypeEnum", c["type"]) if c.get("type") else "",
                    c.get("name", "") + (f' (x{c["quantity"]})' if c.get("quantity") else ""), c.get("details", ""),
                    part(c.get("catalog_number"), c.get("url")))
                   for c in s["other_equipment"]], (34, 62, 52, 32))

    pdf.section("How to acknowledge")
    pdf.text(" ".join(t for t in (s.get("acknowledgement"), facility.get("acknowledgement")) if t))
    for f in s.get("funding", []):
        pdf.text(f'Funding of the system: {f["funding_statement"]}', 8.5)
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(0, 4.6, clean(f"A draft Materials & Methods and the profile (YAML): {page_url}"),
                   link=page_url, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(out))


def main(profiles, docs, site):
    profiles, out = Path(profiles), Path(docs) / "downloads" / "specs"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for fac_file in sorted(profiles.glob("*/facility.yaml")):
        facility = yaml.safe_load(fac_file.read_text())
        for f in sorted((fac_file.parent / "systems").glob("*.yaml")):
            s = yaml.safe_load(f.read_text())
            sheet(s, facility, f'{site.rstrip("/")}/systems/{s["id"]}/', out / f'{s["id"]}.pdf')
            n += 1
    print(f"  {n} spec sheets")


if __name__ == "__main__":
    main(*sys.argv[1:4])
