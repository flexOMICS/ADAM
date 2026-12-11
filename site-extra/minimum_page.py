"""docs/minimum.md and docs/downloads/minimum-reporting.pdf: the minimum a record and a system description must report.

Run by build.sh: python site-extra/minimum_page.py linkml/schemasheets/adam_classes.tsv linkml/adam_schema.yaml reference/limi-model profiles docs
Everything comes from the schema table (required, upload level, REMBI columns), the LiMi mapping and the system
profiles, so the page changes when they do.
"""

import csv
import sys
from datetime import date
from pathlib import Path

import yaml
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "site-extra"))   # limi_page: the definition's generators
from limi_page import TIER_TEXT, norm, tier1
from make_nav import MODULES as NAV_MODULES
from make_nav import module_of
from spec_sheets import ACCENT, LOGO, Sheet, clean

ORDER = [name for name, _, _ in NAV_MODULES if name != "Microscope"] + ["Record", "Microscope", "Facility"]   # the record first, then the profiles
REQUIRED_BY = {"yes": "REMBI", "yes*": "REMBI, when the section is used"}


def required_by(f):
    """Pure: who requires the field: REMBI, or ADAM alone (its own additions)."""
    return REQUIRED_BY.get(f["rembi_required"].lower(), "ADAM")


def check_consistent(fields):
    """The schema must require everything REMBI requires: stop the build if a field is marked 'required by REMBI'
    and is not required in the schema."""
    loose = [f'{f["class"]}.{f["slot"]}' for f in fields
             if f["rembi_required"].lower().startswith("yes") and f["required"].lower() != "true"]
    if loose:
        raise SystemExit(f"minimum_page: required by REMBI but not required in the schema: {loose}")


def read_fields(tsv):
    """Pure-ish: [dict] of the slot rows of the schema table."""
    rows = list(csv.reader(open(tsv, encoding="utf-8"), delimiter="\t"))
    head = rows[0]
    return [{k: (r[i] if i < len(r) else "").strip() for i, k in enumerate(head)} for r in rows[3:] if len(r) > 1 and r[1]]


def wanted(fields, modules):
    """Pure: the fields that are required (by ADAM or by REMBI), grouped by module in order.
    modules: {class: module} from make_nav.module_of."""
    chosen = [f for f in fields if f["required"].lower() == "true" or f["rembi_required"].lower().startswith("yes")]
    left = sorted({f["class"] for f in chosen if modules.get(f["class"], "Other") not in ORDER})
    if left:
        raise SystemExit(f"minimum_page: classes without a module: {left}")
    return [(m, [f for f in chosen if modules[f["class"]] == m]) for m in ORDER if any(modules[f["class"]] == m for f in chosen)]


def row(f):
    """(field, example, required by, upload level) of a schema row."""
    return (f'{f["title"] or f["slot"]} (`{f["class"]}.{f["slot"]}`)', f["example"], required_by(f), f["upload_level"])


def profile_paths(classes):
    """Pure: {class: [path]} for every class below SystemProfile (two levels). A path is the keys from the profile down
    to the items of that class; a key ending in '[]' is a list. Derived from the ranges of the schema's fields, so a
    new part of the profile needs no entry here."""
    out = {}

    def walk(cls, prefix, depth):
        for slot, spec in (classes[cls].get("attributes") or {}).items():
            rng = spec.get("range")
            if rng in classes:
                path = prefix + [slot + ("[]" if spec.get("multivalued") else "")]
                out.setdefault(rng, []).append(path)
                if depth < 2:
                    walk(rng, path, depth + 1)

    walk("SystemProfile", [], 1)
    return out


def items_of(profile, cls, paths):
    """Pure: the dicts of an ADAM class in one profile."""
    found = []
    for path in paths.get(cls, []):
        nodes = [profile]
        for key in path:
            name, many = key.removesuffix("[]"), key.endswith("[]")
            nxt = []
            for node in nodes:
                value = node.get(name) if isinstance(node, dict) else None
                if value:
                    nxt += value if many else [value]
            nodes = nxt
        found += nodes
    return found


def described(profiles, cls, field, paths):
    """Pure: (systems where every item has the field, systems that have such items at all)."""
    have = full = 0
    for p in profiles:
        items = items_of(p, cls, paths)
        if items:
            have += 1
            full += all(i.get(field) not in (None, "", []) for i in items)
    return full, have


def system_rows(limi, mapping, profiles, paths):
    """Pure: [(limi class, [(adam field, limi attribute, full, have)])] for the carried Tier 1 attributes."""
    out = []
    for cls in dict.fromkeys(m["limi_class"] for m in mapping):
        t1 = set(tier1(limi, cls))
        rows = []
        for m in mapping:
            if m["limi_class"] == cls and norm(m["limi_attribute"]) in t1 and m["adam_class"] in paths:
                full, have = described(profiles, m["adam_class"], m["adam_field"], paths)
                rows.append((f'`{m["adam_class"]}.{m["adam_field"]}`', norm(m["limi_attribute"]), full, have))
        if rows:
            out.append((cls, rows))
    return out


def page(groups, sysrows, counts, n_systems, facility_dir=None):
    n_all, n_rembi, n_cond, levels = counts
    out = ["# Minimum reporting", "",
           "What a record and a system description must contain. The tables are made from the schema and from "
           "the system profiles, so they change when those do.", "",
           '[Checklist of the record (PDF)](downloads/minimum-reporting.pdf){ .md-button target=_blank }', "",
           "An example record with all of it: "
           "[minimum-reporting-record.yaml](downloads/examples/minimum-reporting-record.yaml). It names a system profile "
           "(`system_profile`) and ends with a copy of the [facility profile]"
           f"(downloads/profiles/{facility_dir}/facility.yaml) and of the profile of that system.", "",
           "## The record", "",
           f"**{n_all} fields are required.** {n_rembi} of them are required by REMBI, the BioImage Archive's model "
           f"({n_cond} only when their section is used). The other {n_all - n_rembi} are ADAM's own: the identifiers, "
           "objective and pixel size, the file list with format, checksums and summary, the crate information and the "
           "facility and system profiles: what is needed to interpret, verify and trace a dataset. The schema check enforces all of "
           "them, so **a record that passes the check is complete for REMBI**. The build stops if a field that REMBI "
           "requires is not required in the schema.", "",
           "A record is filled in step by step, and the upload tool asks for each field at a level:", "",
           f"- **block**: the upload stops without it ({levels.get('block', 0)} of the required fields)",
           f"- **warn**: the upload goes on and says it is missing ({levels.get('warn', 0)})",
           f"- **at deposit**: asked for when the dataset is deposited in an archive ({levels.get('at deposit', 0)})", "",
           "A finished record has all of them.", ""]
    for module, rows in groups:
        out += [f"### {module}", "", "| Field | Example | Required by | Upload level |", "| --- | --- | --- | --- |"]
        out += ["| " + " | ".join(c.replace("|", "/") for c in row(f)) + " |" for f in rows]
        out.append("")
    out += ["## The system description", "",
            "In the schema, a system profile requires only an id, a name, its facility and the instrument. What it "
            "should contain is set by the LiMi model, the community standard for describing a microscope.", "",
            *TIER_TEXT,
            f"The tables below show the Tier 1 attributes the profile carries and for how many of the {n_systems} systems every "
            "part has a value. A part that a system does not have (a system without a detector list, say) is not counted. "
            "Some attributes apply only to some parts (contrast modulation and DIC to lenses with a phase ring or DIC), "
            "so a low count for them is not a gap. "
            "The [Standards page](standards.md) lists the Tier 1 attributes the profile does not carry yet.", ""]
    for cls, rows in sysrows:
        out += [f"### {cls.replace('-Abstract Parent Element (APE)', '').replace('-APE', '')}", "",
                "| ADAM field | LiMi attribute | Described for |", "| --- | --- | --- |"]
        out += [f"| {a} | {b} | {full} of {have} systems |" for a, b, full, have in rows]
        out.append("")
    return "\n".join(out)


def pdf(groups, facility, out):
    sheet = Sheet("Minimum reporting", f'{facility["name"]}, {facility["affiliation"]["name"]} · {facility["contact_email"]} · '
                                       f"generated {date.today().isoformat()} from the ADAM schema")
    sheet.alias_nb_pages()
    sheet.add_page()
    if LOGO.exists():
        sheet.image(str(LOGO), x=sheet.w - sheet.r_margin - 32, y=12, w=32)
    sheet.set_font("Helvetica", "B", 18)
    sheet.set_text_color(24, 34, 43)
    sheet.cell(sheet.epw - 40, 10, "Minimum reporting: the record", new_x="LMARGIN", new_y="NEXT")
    sheet.ln(1)
    sheet.text("Every field below is required: a record that passes the schema check is complete for REMBI (the BioImage "
               "Archive's model). Required by: REMBI, or ADAM alone (its own additions); 'if used' = required by REMBI when "
               "its section is used. Level = when the upload tool asks for it while a record is filled in "
               "(block: stops the upload, warn: reports it, at deposit: needed for an archive).", 8.5)
    for module, rows in groups:
        sheet.section(module)
        sheet.table(("Field", "Required by", "Level"),
                    [(f'{f["title"] or f["slot"]} ({f["class"]})', {"REMBI, when the section is used": "REMBI, if used"}.get(
                        required_by(f), required_by(f)), f["upload_level"]) for f in rows], (100, 45, 30))
    sheet.output(str(out))


def main(tsv, schema, limi_dir, profiles_dir, docs):
    fields = read_fields(tsv)
    check_consistent(fields)
    classes = yaml.safe_load(open(schema, encoding="utf-8"))["classes"]
    groups = wanted(fields, module_of(classes))
    levels = {}
    for _, rows in groups:
        for f in rows:
            if f["upload_level"]:
                levels[f["upload_level"]] = levels.get(f["upload_level"], 0) + 1
    n_all = sum(len(rows) for _, rows in groups)
    n_rembi = sum(1 for _, rows in groups for f in rows if f["rembi_required"].lower().startswith("yes"))
    n_cond = sum(1 for _, rows in groups for f in rows if f["rembi_required"].lower() == "yes*")
    limi_dir = Path(limi_dir)
    limi = list(csv.DictReader(open(limi_dir / "limi_attributes.csv", encoding="utf-8")))
    mapping = list(csv.DictReader(open(limi_dir / "mapping.csv", encoding="utf-8")))
    profiles = [yaml.safe_load(p.read_text()) for p in sorted(Path(profiles_dir).glob("*/systems/*.yaml"))]
    docs = Path(docs)
    (docs / "minimum.md").write_text(page(groups, system_rows(limi, mapping, profiles, profile_paths(classes)), (n_all, n_rembi, n_cond, levels), len(profiles), next(Path(profiles_dir).glob('*/facility.yaml')).parent.name))
    (docs / "downloads").mkdir(exist_ok=True)
    facility = yaml.safe_load(next(Path(profiles_dir).glob("*/facility.yaml")).read_text())
    pdf(groups, facility, docs / "downloads" / "minimum-reporting.pdf")
    print(f"  minimum reporting: {n_all} required, {n_rembi} of them by REMBI, {len(profiles)} systems")


if __name__ == "__main__":
    main(*sys.argv[1:6])
