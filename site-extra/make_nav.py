"""The left-hand navigation: zensical.toml + a generated `nav` → zensical.build.toml.

Run by build.sh after every page exists: python site-extra/make_nav.py zensical.toml docs zensical.build.toml
By what a visitor wants to do: understand the record, use it, follow the ongoing work, find a microscope, and look
things up in the reference (classes and diagrams, standards, value lists), which stays closed until opened. A module lists its diagrams and its
classes, grouped by part. A class goes to the first part whose root classes reach it through their fields, so a
new class needs no entry here.
"""

import json
import re
import sys
from pathlib import Path

import yaml

PARTS = [("Study", ["Study", "StudyComponent"]), ("Biosample", ["Biosample"]), ("Specimen", ["Specimen"]),
         ("Image acquisition", ["ImageAcquisition"]), ("Image data", ["ImageData"]),
         ("Correlation", ["ImageCorrelation"]), ("Analysis", ["ImageAnalysis"]), ("Annotations", ["Annotations"]),
         ("Crate", ["Crate"]), ("System profile", ["SystemProfile"]), ("Facility profile", ["FacilityProfile"])]
FIRST = ("System profile", "Facility profile")        # claim the hardware classes the acquisition also uses
RECORD = "AdamRecord"
# module → (parts, diagrams); the Microscope module also has the systems and the standards
MODULES = [("Microscope", ["System profile"], []),
           ("Study", ["Study"], ["Study", "StudyComponent"]),
           ("Sample", ["Biosample", "Specimen"], ["Biosample", "Specimen"]),
           ("Acquisition", ["Image acquisition", "Image data"], ["ImageAcquisition", "ImageData"]),
           ("Analysis", ["Correlation", "Analysis", "Annotations"], ["ImageCorrelation", "ImageAnalysis", "Annotations"]),
           ("Packaging", ["Crate"], ["Crate"])]


def group_classes(classes):
    """Pure: {class: definition} → [(part, [class])] in PARTS order, then 'Other'. A class is reached from the roots of
    its part through the fields; the root of another part is not followed (a study component holds the whole chain)."""
    seen, found = {RECORD}, {}
    all_roots = {r for _, roots in PARTS for r in roots}
    for part, roots in sorted(PARTS, key=lambda x: x[0] not in FIRST):
        order, todo = [], list(roots)
        while todo:
            name = todo.pop(0)
            if name in seen or name not in classes:
                continue
            if name in all_roots and name not in roots:
                continue                                   # the root of another part: not reached through this one
            seen.add(name)
            order.append(name)
            todo += [v.get("range") for v in (classes[name].get("attributes") or {}).values()
                     if v.get("range") in classes]
        found[part] = sorted(order)
    out = [(part, found[part]) for part, _ in PARTS if found[part]]
    rest = sorted(set(classes) - seen)
    return out + ([("Other", rest)] if rest else [])


def module_of(classes):
    """Pure: {class: module}, from the parts above (a class goes to the first part that reaches it) and the modules
    they belong to. The facility profile is its own module; AdamRecord is the Record; anything not reached is 'Other'."""
    module = {part: name for name, parts, _ in MODULES for part in parts}
    module["Facility profile"] = "Facility"
    out = {cls: module.get(part, part) for part, members in group_classes(classes) for cls in members}
    out[RECORD] = "Record"
    return out


def title_of(path):
    """The first '# heading' of a page (pages may start with front matter)."""
    if path.exists():
        for line in path.read_text().splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return path.stem


def spaced(name):
    """ImageAcquisition → 'Image acquisition'."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name).capitalize()


def enum_title(stem):
    """ImagingMethodEnum → 'Imaging method'."""
    stem = stem.removesuffix("Enum").replace("Co2Control", "CO2 control")
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", stem).capitalize().replace("Co2", "CO2")


def nav(schema, docs):
    docs = Path(docs)
    parts = dict(group_classes(schema["classes"]))
    page = lambda cls: f"classes/{cls}.md"                                       # noqa: E731
    have = lambda cls: (docs / "classes" / f"{cls}.md").exists()                 # noqa: E731
    systems = sorted((p for p in (docs / "systems").glob("*.md") if p.stem != "index"), key=lambda p: title_of(p).lower())
    has = lambda rel: (docs / rel).exists()                                      # noqa: E731

    def block(title, names, diagrams, skip=()):
        """One group of the menu: its diagrams, then its classes (grouped by part when there are several parts)."""
        items = [{spaced(d) + " diagram": f"diagrams/{d}.md"} for d in diagrams if (docs / "diagrams" / f"{d}.md").exists()]
        groups = [(n, [c for c in parts.get(n, []) if have(c) and c not in skip]) for n in names]
        groups = [(n, cs) for n, cs in groups if cs]
        if len(groups) == 1:
            items.append({"Classes": [{c: page(c)} for c in groups[0][1]]})
        elif groups:
            items.append({"Classes": [{n: [{c: page(c)} for c in cs]} for n, cs in groups]})
        return {title: items}

    component = [{"StudyComponent diagram": "diagrams/StudyComponent.md"}, {"StudyComponent": page("StudyComponent")}]
    # By what a visitor wants to do: understand the record, use it, find a microscope, look things up.
    # The classes and diagrams are reference, in groups that stay closed until opened; the study component is the
    # container of the chain and has its own group.
    classes = [{"AdamRecord": page(RECORD)},
               block("Study", ["Study"], ["Study"], skip=("StudyComponent",)),
               {"Study component": component},
               block("Sample", ["Biosample", "Specimen"], ["Biosample", "Specimen"]),
               block("Acquisition", ["Image acquisition", "Image data"], ["ImageAcquisition", "ImageData"]),
               block("Analysis", ["Correlation", "Analysis"], ["ImageCorrelation", "ImageAnalysis"]),
               block("Annotations and packaging", ["Annotations", "Crate"], ["Annotations", "Crate"]),
               block("System profile", ["System profile"], []),
               {"FacilityProfile": page("FacilityProfile")}]
    return [
        {"ADAM": "index.md"},
        {"The record": [{"How a record is built": "how-a-record-is-built.md"}, {"Minimum reporting": "minimum.md"}]
                       + [{"Overview diagram": "diagrams/index.md"}]},
        {"Use it": [{"Files and how to check a record": "format.md"}, {"Naming and conventions": "conventions.md"},
                    {"Downloads": "files.md"}]
                   + ([{"Use ADAM at your facility": "use-at-your-facility.md"}] if has("use-at-your-facility.md") else [])},
        {"Microscopes": ["systems/index.md"] + [{title_of(p): f"systems/{p.name}"} for p in systems]},
        {"Reference": [{"Schema reference": "reference.md"}, {"Parts of the record": "parts.md"},
                       {"Classes and diagrams": classes},
                       {"Standards and resources": "standards-and-resources.md"},
                       {"Standards in the system profile": "standards.md"},
                       {"Value lists": [{enum_title(p.stem): f"enums/{p.name}"} for p in sorted((docs / "enums").glob("*.md"))]},
                       {"Change log": "changelog.md"}]}]


def toml(v):
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ", ".join(toml(x) for x in v) + "]"
    return "{ " + ", ".join(f"{json.dumps(k, ensure_ascii=False)} = {toml(x)}" for k, x in v.items()) + " }"


def main(config, docs, out):
    root = Path(__file__).resolve().parent.parent
    schema = yaml.safe_load((root / "linkml" / "adam_schema.yaml").read_text())
    text = Path(config).read_text()
    marker = re.search(r"^extra_css = .*\n", text, re.M)
    Path(out).write_text(text[:marker.end()] + f"nav = {toml(nav(schema, docs))}\n" + text[marker.end():])


if __name__ == "__main__":
    main(*sys.argv[1:4])
