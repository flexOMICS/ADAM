"""The references inside an ADAM record that the schema cannot check.

    python site-extra/check_refs.py record.yaml [more.yaml ...]

- Every part and every study component has an id, unique in the record.
- Every `derived_from` points to an id that exists, in the same component or in another, and to the right kind of
  part: a specimen comes from a biosample, an acquisition from a specimen, image data from an acquisition,
  a correlation from image data, an analysis step from image data or from an earlier analysis step.
- The record has at least one biosample (REMBI requires one; a component may point to the biosample of another).
- Every `system_profile` of an acquisition is the id of an entry in `systems`; every system names the facility of
  the record; the ids of the systems are unique.

Exits with 1 and says what is wrong.
"""

import sys

import yaml

KIND = {"biosamples": "biosample", "specimens": "specimen", "image_acquisitions": "image acquisition",
        "image_data": "image data", "image_correlation": "image correlation", "image_analysis": "analysis step"}
FROM = {"specimen": {"biosample"}, "image acquisition": {"specimen"}, "image data": {"image acquisition"},
        "image correlation": {"image data"}, "analysis step": {"image data", "analysis step"}}


def parts(record):
    """Pure: [(field, kind, item)] of every part in every study component, in order."""
    return [(field, KIND[field], item) for sc in record.get("study_components") or []
            for field in KIND for item in sc.get(field) or []]


def problems(record):
    """Pure: the broken references of a record (a dict) as sentences; [] when it is fine."""
    out, found = [], parts(record)
    ids = [sc.get("id") for sc in record.get("study_components") or []] + [item.get("id") for _, _, item in found]
    out += [f"the id '{i}' is used twice" for i in sorted({i for i in ids if i and ids.count(i) > 1})]
    kind_of = {item.get("id"): kind for _, kind, item in found}
    if not any(kind == "biosample" for _, kind, _ in found):
        out.append("the record has no biosample")
    for _, kind, item in found:
        for parent in item.get("derived_from") or []:
            if parent not in kind_of:
                out.append(f"{kind} '{item.get('id')}' comes from '{parent}', which is not in the record")
            elif kind_of[parent] not in FROM.get(kind, set()):
                out.append(f"{kind} '{item.get('id')}' comes from {kind_of[parent]} '{parent}': "
                           f"it should come from {' or '.join(sorted(FROM.get(kind, {'nothing'})))}")
    systems = record.get("systems") or []
    sids = [s.get("id") for s in systems]
    out += [f"systems: the id '{i}' is used twice" for i in sorted({i for i in sids if sids.count(i) > 1})]
    facility = (record.get("facility") or {}).get("id")
    out += [f"systems: '{s.get('id')}' names the facility '{s.get('facility')}', the record's facility is '{facility}'"
            for s in systems if s.get("facility") != facility]
    for _, _, acquisition in (p for p in found if p[1] == "image acquisition"):
        sid = acquisition.get("system_profile")
        if sid and sid not in sids:
            out.append(f"image acquisition '{acquisition.get('id')}': system_profile '{sid}' is not in systems")
    return out


def main(files):
    bad = 0
    for f in files:
        for p in problems(yaml.safe_load(open(f)) or {}):
            print(f"✗ {f}: {p}")
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
