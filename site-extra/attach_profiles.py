"""Copies the facility profile and the system profiles into a record, as they were at the acquisition.

    python site-extra/attach_profiles.py record.yaml --facility <facility> --profiles <profiles folder>

The record names its microscopes with `system_profile` on each image acquisition. For each of them the tool takes the
version in `<profiles>/<facility>/archive/<system>/<valid_from>.yaml` that is valid on the acquisition date (the latest
`valid_from` on or before it) and appends the `facility` and `systems` blocks to the record file. If the acquisition is
older than the oldest archived version, the oldest version is used and the tool says so. If a system has several
acquisitions on different dates, the first one decides, and the tool says when a newer version exists before the last.
The file is not rewritten, only appended to, so its comments stay. A record that has these blocks already is refused.
"""

import argparse
import sys
from pathlib import Path

import yaml


def pick(versions, when):
    """Pure: versions is a sorted list of 'YYYY-MM-DD' valid_from dates; when is 'YYYY-MM-DD…' (an acquisition date).
    → (the version to use, a warning or ''). The latest on or before `when`; the oldest if there is none."""
    day = str(when)[:10]
    before = [v for v in versions if v <= day]
    if before:
        return before[-1], ""
    return versions[0], f"the acquisition ({day}) is older than the oldest archived version ({versions[0]}): used that one"


def acquisitions(record):
    """Pure: {system id: [acquisition dates, sorted]} from the study components."""
    out = {}
    for sc in record.get("study_components") or []:
        for a in sc.get("image_acquisitions") or []:
            if a.get("system_profile"):
                out.setdefault(a["system_profile"], []).append(str(a.get("acquisition_datetime") or "")[:10])
    return {k: sorted(v) for k, v in out.items()}


def plan(record, versions_of):
    """Pure: [(system id, valid_from or None, [warnings])]. versions_of(system id) → sorted valid_from dates."""
    out = []
    for sid, dates in sorted(acquisitions(record).items()):
        versions = versions_of(sid)
        if not versions:
            out.append((sid, None, [f"no archived profile of '{sid}'"]))
            continue
        first = dates[0] or "9999-12-31"
        use, warn = pick(versions, first)
        warns = [warn] if warn else []
        if dates[-1] and pick(versions, dates[-1])[0] != use:
            warns.append(f"a newer version exists before the last acquisition ({dates[-1]}): the first one decides")
        out.append((sid, use, warns))
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("record")
    ap.add_argument("--facility", required=True, help="the folder of the facility under the profiles folder")
    ap.add_argument("--profiles", default="profiles", help="the profiles folder (default: profiles)")
    a = ap.parse_args(argv)
    path, base = Path(a.record), Path(a.profiles) / a.facility
    text = path.read_text()
    record = yaml.safe_load(text) or {}
    if record.get("systems") or record.get("facility"):
        print("✗ the record has facility or systems already")
        return 1

    def versions_of(sid):
        return sorted(p.stem for p in (base / "archive" / sid).glob("*.yaml"))

    steps, blocks, bad = plan(record, versions_of), [], 0
    for sid, version, warns in steps:
        for w in warns:
            print(f"  {'✗' if version is None else '⚠'} {sid}: {w}")
        if version is None:
            bad += 1
            continue
        blocks.append(yaml.safe_load((base / "archive" / sid / f"{version}.yaml").read_text()))
    if bad:
        return 1
    facility = yaml.safe_load((base / "facility.yaml").read_text())
    out = "\n# A copy of the facility profile, as it was at the acquisition.\n"
    out += yaml.safe_dump({"facility": facility}, sort_keys=False, allow_unicode=True, width=100)
    out += "# A copy of the profile of each microscope used: the version valid on the acquisition date.\n"
    out += yaml.safe_dump({"systems": blocks}, sort_keys=False, allow_unicode=True, width=100)
    path.write_text(text.rstrip("\n") + "\n" + out)
    print(f"✓ {path}: facility and {len(blocks)} system(s) added: " + ", ".join(f"{s} {v}" for s, v, _ in steps))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
