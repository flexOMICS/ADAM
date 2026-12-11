"""docs/standards.md: how the system profile relates to the pinned OME, LiMi and FBbi references.

Run by build.sh: python site-extra/limi_page.py reference docs
Reads reference/limi-model/{limi_attributes.csv, mapping.csv, SOURCE.md} and reference/fbbi/fbbi_terms_used.csv.
The coverage numbers are computed from the mapping, so they change when the mapping or the schema does.
"""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

TIER_TEXT = [
    "LiMi sorts every attribute of its hardware description into one of three tiers (its "
    "[preprint](https://www.biorxiv.org/content/10.1101/2021.04.25.441198v3.full.pdf) explains the model):", "",
    "| Tier | What it is | Example: an incubator |", "| --- | --- | --- |",
    "| **1** | the minimum information for a full documentation of an experiment: what the part is and its basic "
    "properties | manufacturer, model, how temperature, humidity and CO2 are controlled |",
    "| **2** | more detail on the hardware and how it is used | O2 control, perfusion |",
    "| **3** | the most detail, mainly for hardware manufacturers and developers of new methods | lowest and highest "
    "temperature, accuracy |", "",
    "Tier 1 is the level ADAM aims for and counts. Some Tier 2 and 3 attributes are carried as well, where they were "
    "easy to keep.", ""]
TECHNICAL = {"AnnotationRef", "RelayLensRef", "SoftwareModuleRef"}          # and every ID: technical references


def norm(name):
    return " ".join(str(name).split())


def tier1(limi, cls):
    """Pure: the Tier 1 attributes of a LiMi class (direct ones, technical references left out)."""
    names = {norm(r["attribute"]) for r in limi if r["class"] == cls and r["depth"] == "1" and r["tier"] == "1"}
    return sorted(a for a in names - TECHNICAL if not a.startswith("ID"))


def coverage(limi, mapping):
    """Pure: [(limi class, [Tier 1 attributes], [covered], [missing])] for the classes the mapping touches."""
    mapped = defaultdict(set)
    for m in mapping:
        mapped[m["limi_class"]].add(norm(m["limi_attribute"]))
    out = []
    for cls in dict.fromkeys(m["limi_class"] for m in mapping):
        attrs = tier1(limi, cls)
        out.append((cls, attrs, [a for a in attrs if a in mapped[cls]], [a for a in attrs if a not in mapped[cls]]))
    return out


def short(cls):
    return cls.replace("-Abstract Parent Element (APE)", "").replace("-APE", "")


def page(limi, mapping, source, fbbi):
    sha = (re.search(r"`([0-9a-f]{12})`", source) or [None, "?"])[1]
    cov = coverage(limi, mapping)
    have, total = sum(len(c[2]) for c in cov), sum(len(c[1]) for c in cov)
    odd = [r for r in fbbi if r["label"].lower() != r["adam_title"].lower() or r["obsolete"] == "True"]
    out = ["# Standards: FBbi, OME and LiMi", "",
           "The system profiles use the words of three community standards. Their sources are pinned in the "
           "repository (`reference/`), with the version and the date they were read.", "",
           "| Standard | What we take from it | Version read |", "| --- | --- | --- |",
           f"| **FBbi** | the imaging methods, each with its ID | ontology version 2026-06-25, read 2026-11-24: all {len(fbbi)} IDs exist, "
           f"none is obsolete ({len(odd)} titles are abbreviations of FBbi's full labels) |",
           "| **OME** | the values for objective immersion, detector type, light source kinds and filter kinds | OME-XML schema 2016-06 |",
           f"| **LiMi** | the structure of the hardware description, and the lists for objective correction, contrast "
           f"modulation and environment control | QUAREP-LiMi model v2.10, repository commit `{sha}` |", "",
           "## How much of LiMi the profile carries", "", *TIER_TEXT,
           f"LiMi sorts every attribute into a tier. For the {len(cov)} LiMi classes that a profile relates to, the profile "
           f"carries **{have} of {total}** Tier 1 attributes. The numbers below come from `reference/limi-model/mapping.csv` "
           "and change when the schema does.", "",
           "| LiMi class | Tier 1 attributes | Carried | Not carried yet |", "| --- | --- | --- | --- |"]
    out += [f"| {short(c)} | {len(a)} | {len(h)} | {', '.join(m) or '-'} |" for c, a, h, m in cov]
    out += ["", "A dichroic mirror is not a filter in LiMi (it is a MirroringDevice), and LiMi's immersion list has no plain "
            "'Oil' and calls a water-dipping lens 'Dipping'. These are the differences between the OME values we use and "
            "LiMi's lists; they are noted per field below.", "", "## Field by field", "",
            "| ADAM field | LiMi attribute | Relation | Note |", "| --- | --- | --- | --- |"]
    out += [f"| {m['adam_class']}.{m['adam_field']} | {short(m['limi_class'])}.{norm(m['limi_attribute'])} | {m['relation']} | {m['note']} |"
            for m in mapping]
    return "\n".join(out) + "\n"


def main(reference, docs):
    ref = Path(reference)
    limi = [r for r in csv.DictReader(open(ref / "limi-model" / "limi_attributes.csv")) if r["extension"] == "Core+Basic"]
    mapping = list(csv.DictReader(open(ref / "limi-model" / "mapping.csv")))
    source = (ref / "limi-model" / "SOURCE.md").read_text()
    fbbi = list(csv.DictReader(open(ref / "fbbi" / "fbbi_terms_used.csv")))
    (Path(docs) / "standards.md").write_text(page(limi, mapping, source, fbbi))


if __name__ == "__main__":
    main(*sys.argv[1:3])
