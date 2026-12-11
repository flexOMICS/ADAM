"""One page per system profile → docs/systems/<id>.md, plus docs/systems/index.md.

Each page has the acknowledgement to copy, a draft Materials & Methods paragraph built from
the profile (placeholders in [brackets] for what only the user knows; structure after the
Harvard NIC guide, https://cite.hms.harvard.edu/resources/mm/), the instrument details and
the profile download. Run by build.sh: python site-extra/system_pages.py profiles docs
"""

import sys
from pathlib import Path

import yaml
from profile_text import (  # noqa: F401
    BOOKING_LABEL,
    environment_row,
    filter_text,
    immersion,
    light_row,
    out_of_service_text,
    wavelength,
)
from profile_text import method as label
from profile_text import label as enum_label


def linked(text, url):
    """Markdown link on a part's name when it has an address (a vendor page, datasheet or manual)."""
    return f"[{text}]({url})" if url and text else text


def mm(value):
    """A length in mm for a table: '0.14 mm', empty when there is none."""
    return f"{value:g} mm" if value is not None else ""


def part(number, url):
    """The Part number cell: the number as a link when the part has an address ('datasheet' when it has no number)."""
    return linked(number or "datasheet", url) if url else (number or "")


def objective(o, wd=False):
    """'63x 1.4 NA oil immersion', with ', WD 0.14 mm' for the instrument table (wd=True)."""
    words = [o.get("manufacturer"), o.get("correction"), o.get("magnification"),
             f'{o["numerical_aperture"]} NA' if o.get("numerical_aperture") else None,
             immersion(o["immersion"]) if o.get("immersion") else None, o.get("contrast_modulation")]
    out = " ".join(w for w in words if w)
    return out + (f', WD {o["working_distance_mm"]:g} mm' if wd and o.get("working_distance_mm") is not None else "")


def detector(d, missing_model=None):
    """make and model; missing_model takes the model's place when the profile has none."""
    if not d.get("manufacturer"):             # built-in cameras (Opera Phenix): the name says it all
        missing_model = None
    return " ".join(w for w in (d.get("manufacturer"), d.get("model") or missing_model) if w)


def choice(name, options, limit=6):
    """[NAME: a / b / c] when the list is short, else [NAME, see the table below]."""
    if not options:
        return f"[{name}]"
    if len(options) > limit:
        return f"[{name}, see the table below]"
    return f"[{name}: {' / '.join(options)}]"


def methods(s, facility):
    i = s["instrument"]
    objectives = [objective(o) for o in s.get("objectives", [])]
    detectors = [detector(d) for d in s.get("detectors", [])]
    lights = list(dict.fromkeys(light["name"] for light in s.get("light_sources", []) if light.get("name")))
    sw = s.get("software", {})
    software = " ".join(w for w in (sw.get("name"), sw.get("version")) if w) or "[ACQUISITION SOFTWARE AND VERSION]"
    if sw.get("name") and not sw.get("version"):
        software += " [VERSION]"
    filters = any(f.get("emission") for f in s.get("filter_sets", []))
    text = [
        f'Images were acquired on a {i["manufacturer"]} {i["model"]} ({i.get("technique", "")}) at the '
        f'{facility["name"]}, {facility["affiliation"]["name"]}, using a '
        f'{choice("OBJECTIVE: correction, magnification/NA, immersion", objectives) if objectives else "[OBJECTIVE: correction, magnification/NA, immersion, as written on the objective]"}.',
        f'[FLUOROPHORE, be specific: mEGFP, not GFP] fluorescence was excited with the '
        f'{choice("LIGHT SOURCE", lights)}'
        + (" through the [FILTER SET from the table below]" if filters else "")
        + ' and collected with '
        + (("a " + detector(s["detectors"][0], "[CAMERA MODEL]")) if len(detectors) == 1
           else choice("DETECTOR", detectors) if detectors else "a [CAMERA MODEL]")
        + f', controlled with {software}.',
    ]
    if s.get("environmental_control_devices"):
        text.append("[For live samples: they were kept at [X] °C and [X] % CO2 during imaging.]")
    text.append("[For time-lapse: images were collected every [X] min with an exposure time of [X] ms.] "
                "[For z-stacks: [X] optical sections with a step size of [X] µm.]")
    text.append("Images were processed with [SOFTWARE AND VERSION, with its citation for open-source tools]: "
                "[OPERATIONS, e.g. deconvolution, maximum projection; brightness and contrast adjusted identically for compared images].")
    return " ".join(text)


def page(s, facility, yaml_link):
    i = s["instrument"]
    ack = " ".join(t for t in (s.get("acknowledgement"), facility.get("acknowledgement")) if t)
    out = [f'# {s["name"]}', "",
           *([f"> **{out_of_service_text(s)}**", ""] if s.get("out_of_service") else []),
           *([s["description"], ""] if s.get("description") else []),
           f'{i["manufacturer"]} {i["model"]}, {i.get("technique", "")}. '
           f'{facility["name"]}, {facility["affiliation"]["name"]}.', "",
           f'[Open spec sheet (PDF)](../downloads/specs/{s["id"]}.pdf){{ .md-button target=_blank }} '
           f'[Open system profile (YAML)]({yaml_link}){{ .md-button target=_blank }}', "",
           "## How to acknowledge", "",
           "Put this in the acknowledgements of every publication with data from this system:", "",
           "```text", ack, "```", ""]
    for f in s.get("funding", []):
        out += [f'Funding of the system: {f["funding_statement"]}', ""]
    if s.get("imaging_methods"):          # light microscopy: the draft; else (IVIS, bioluminescence) none
        draft = ["Filled in from the system profile. Replace each [bracket] with what you used, and delete "
                 f'what does not apply. The facility staff are happy to check your text: {facility["contact_email"]}.',
                 "", "```text", methods(s, facility), "```"]
    else:
        draft = ["No draft for this kind of system yet. The facility staff help you write it: "
                 f'{facility["contact_email"]}.']
    out += ["## Materials & Methods (draft)", "", *draft, "",
            "## Instrument", "", "| Field | Value |", "| --- | --- |",
            f'| Manufacturer, model | {i["manufacturer"]} {i["model"]} |']
    if i.get("technique"):
        out.append(f'| Technique | {i["technique"]} |')
    out.append(f'| Imaging methods | {", ".join(label(m) for m in s.get("imaging_methods", []))} |')
    ids = i.get("identifiers", {})
    if ids.get("booking_system_id"):
        out.append(f'| {BOOKING_LABEL} | {ids["booking_system_id"]} |')
    if ids.get("internal_id"):
        out.append(f'| Facility ID | {ids["internal_id"]} |')
    sw = s.get("software", {})
    if sw:
        out.append(f'| Acquisition software | {" ".join(w for w in (sw.get("name"), sw.get("version")) if w)} |')
    if s.get("installation_year"):
        out.append(f'| Installed | {s["installation_year"]} |')
    out += ["", "## Objectives", "", "| Objective | Working distance | Part number |", "| --- | --- | --- |"]
    out += [f'| {objective(o)} | {mm(o.get("working_distance_mm"))} | '
            f'{part(o.get("catalog_number"), o.get("url"))} |' for o in s.get("objectives", [])] or ["| to be completed | | |"]
    if s.get("detectors"):
        out += ["", "## Detectors", "", "| Detector | Details | Part number |", "| --- | --- | --- |"]
        out += [f'| {detector(d)} | {d.get("details", "")} | {part(d.get("catalog_number"), d.get("url"))} |'
                for d in s["detectors"]]
    if s.get("light_sources"):
        out += ["", "## Light sources", "", "| Light source | Type | Wavelength (nm) | Power (mW) | Part number |",
                "| --- | --- | --- | --- | --- |"]
        out += ["| " + " | ".join([*light_row(light), part(light.get("catalog_number"), light.get("url"))]) + " |"
                for light in s["light_sources"]]
    if s.get("environmental_control_devices"):
        out += ["", "## Environmental control", "",
                "| Device | Temperature | Humidity | CO2 | O2 | Perfusion | Range | Details | Part number |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        out += ["| " + " | ".join([*environment_row(d), part(d.get("catalog_number"), d.get("url"))]) + " |"
                for d in s["environmental_control_devices"]]
    if s.get("other_equipment"):
        out += ["", "## Other equipment", "", "| Type | Name | Details | Part number |", "| --- | --- | --- | --- |"]
        out += [f'| {enum_label("ComponentTypeEnum", c["type"]) if c.get("type") else ""} | {c.get("name", "")}'
                + (f' (×{c["quantity"]})' if c.get("quantity") else "")
                + f' | {c.get("details", "")} | {part(c.get("catalog_number"), c.get("url"))} |' for c in s["other_equipment"]]
    sets = s.get("filter_sets", [])
    if sets:
        out += ["", "## Filter sets", "", "| Name | Light source | Excitation | Dichroic | Emission | Part number |",
                "| --- | --- | --- | --- | --- | --- |"]
        out += [f'| {f.get("name", "")} | {f.get("light_source", "")} | '
                f'{filter_text(f.get("excitation"))} | {filter_text(f.get("dichroic"))} | {filter_text(f.get("emission"))} | '
                f'{part(f.get("filter_cube"), f.get("url"))} |'
                for f in sets]
    return "\n".join(out) + "\n"


def main(profiles, docs):
    profiles, out = Path(profiles), Path(docs) / "systems"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for fac_file in sorted(profiles.glob("*/facility.yaml")):
        facility = yaml.safe_load(fac_file.read_text())
        for f in sorted((fac_file.parent / "systems").glob("*.yaml")):
            s = yaml.safe_load(f.read_text())
            link = f"../downloads/profiles/{fac_file.parent.name}/systems/{f.name}"
            (out / f'{s["id"]}.md').write_text(page(s, facility, link))
            rows.append(f'| [{s["name"]}]({s["id"]}.md) | {facility["name"]} | [YAML]({link}) |')
    (out / "index.md").write_text("# Systems\n\nOne page per system: how to acknowledge it, a draft "
                                  "Materials & Methods paragraph, and its profile for download.\n\n"
                                  "| System | Facility | Profile |\n| --- | --- | --- |\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
