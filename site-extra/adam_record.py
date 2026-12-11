"""Writes into an ADAM record: adds an analysis step, sets the status, checks the record (2026-12-01).

    python site-extra/adam_record.py check record.yaml
    python site-extra/adam_record.py add-step record.yaml --from d1 --software cellpose --version 3.0 \\
        --overview "Nuclei segmented in 3D" [--param diameter=30] [--params-file cellpose.json] [--result labels=out/nuclei.zarr]
    python site-extra/adam_record.py status record.yaml draft|complete

A thin wrapper to run after an analysis. It only appends its own step; it never changes what a person entered.
A record has a `status`: **draft** (still being written: the schema's required fields and minimum lengths are not enforced,
the references between the parts still are) or **complete** (the schema is enforced; a record without a status counts as
complete). After a change the whole record is checked; if the check fails nothing is written. The file is replaced
atomically, a record that changed since it was read is refused, and the previous version is kept in
`.adam-history/<name>/<date-time>.yaml` next to the record.

Comments in the YAML file are not kept (the file is read and written as data).
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import yaml
from check_refs import KIND, parts, problems
from jsonschema import Draft201909Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "linkml" / "adam_schema.json"
HISTORY = ".adam-history"
STATUSES = ("draft", "complete")
NO_BIOSAMPLE = "the record has no biosample"


class Conflict(Exception):
    """The record changed on disk since it was read."""


# ---------------------------------------------------------------------------
# Pure
# ---------------------------------------------------------------------------
def relaxed(node):
    """Pure: the JSON Schema without `required` and `minItems`: what a draft record has to satisfy."""
    if isinstance(node, dict):
        return {k: relaxed(v) for k, v in node.items() if k not in ("required", "minItems")}
    if isinstance(node, list):
        return [relaxed(v) for v in node]
    return node


def status_of(record):
    return record.get("status") or "complete"


def schema_errors(record, schema=None):
    """Pure: the schema's complaints about a record, as sentences; the schema is relaxed for a draft."""
    schema = schema or json.loads(SCHEMA.read_text())
    defs = relaxed(schema["$defs"]) if status_of(record) == "draft" else schema["$defs"]
    validator = Draft201909Validator({"$ref": "#/$defs/AdamRecord", "$defs": defs})
    return [f"{'/'.join(str(p) for p in e.absolute_path) or 'record'}: {e.message}" for e in validator.iter_errors(record)]


def record_problems(record, schema=None):
    """Pure: everything wrong with a record: the schema and the references between its parts."""
    found = problems(record)
    if status_of(record) == "draft":
        found = [f for f in found if f != NO_BIOSAMPLE]
    return schema_errors(record, schema) + found


def next_id(record, prefix="n"):
    """Pure: the next free id of the form n1, n2, ... over every id in the record."""
    ids = [sc.get("id") for sc in record.get("study_components") or []] + [item.get("id") for _, _, item in parts(record)]
    numbers = [int(m[1]) for i in ids if i and (m := re.fullmatch(rf"{prefix}(\d+)", str(i)))]
    return f"{prefix}{max(numbers, default=0) + 1}"


def component_of(record, part_id):
    """Pure: the study component that holds the part with this id; None when there is none."""
    for sc in record.get("study_components") or []:
        if any(item.get("id") == part_id for field in KIND for item in sc.get(field) or []):
            return sc
    return None


def parameters_text(params, params_file=None):
    """Pure: {name: value} and an optional file of the full configuration → the text of method.parameters."""
    text = "; ".join(f"{k}={v}" for k, v in params.items())
    if params_file:
        text = (text + "; " if text else "") + f"full configuration: {params_file}"
    return text or None


def add_step(record, derived_from, overview, software=None, version=None, params=None, params_file=None,
             description=None, results=None):
    """Adds an image_analysis step to the study component of its first parent → the id of the new step.
    `results` is {type: path}. Raises ValueError when a parent is not in the record."""
    parents = list(derived_from)
    if not parents:
        raise ValueError("a step needs at least one --from (the image data or the step it comes from)")
    component = component_of(record, parents[0])
    missing = [p for p in parents if component_of(record, p) is None]
    if missing:
        raise ValueError(f"not in the record: {', '.join(missing)}")
    step = {"id": next_id(record), "derived_from": parents, "analysis_overview": overview}
    if description:
        step["description"] = description
    method = {k: v for k, v in (("software", software), ("version", version),
                                ("parameters", parameters_text(params or {}, params_file))) if v}
    if method:
        step["method"] = method
    if results:
        step["results"] = [{"type": t, "path": p} for t, p in results.items()]
    component.setdefault("image_analysis", []).append(step)
    return step["id"]


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------
def load(path):
    """→ (record, the file's modification time, to detect a change before writing)."""
    path = Path(path)
    return yaml.safe_load(path.read_text()), path.stat().st_mtime_ns


def save(path, record, read_at):
    """Writes the record: refuses a file that changed since it was read, keeps the old version, replaces the file atomically."""
    path = Path(path)
    if path.stat().st_mtime_ns != read_at:
        raise Conflict(f"{path.name} changed since it was read: nothing written, run the command again")
    archive = path.parent / HISTORY / path.stem
    archive.mkdir(parents=True, exist_ok=True)
    (archive / f"{datetime.now():%Y%m%d-%H%M%S-%f}.yaml").write_bytes(path.read_bytes())
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=110))
    os.replace(tmp, path)


def write_checked(path, record, read_at, before):
    """Checks the record and writes it only when it has no more problems than before → the problems (empty: written)."""
    found = record_problems(record)
    new = [f for f in found if f not in before]
    if new:
        return new
    save(path, record, read_at)
    return []


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
def pairs(items, what):
    out = {}
    for item in items or []:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise SystemExit(f"✗ {what} must look like name=value, not '{item}'")
        out[key] = value
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check a record (the schema and the references)")
    c.add_argument("record")
    a = sub.add_parser("add-step", help="append an analysis step to the record")
    a.add_argument("record")
    a.add_argument("--from", dest="parents", action="append", required=True, help="id of the image data or step it comes from (repeat)")
    a.add_argument("--overview", required=True)
    a.add_argument("--description")
    a.add_argument("--software")
    a.add_argument("--version")
    a.add_argument("--param", action="append", help="name=value (repeat)")
    a.add_argument("--params-file", help="the full configuration, a file kept with the data")
    a.add_argument("--result", action="append", help="type=path of an output (repeat)")
    s = sub.add_parser("status", help="set the status of the record")
    s.add_argument("record")
    s.add_argument("status", choices=STATUSES)
    args = ap.parse_args(argv)

    record, read_at = load(args.record)
    before = record_problems(record)
    if args.cmd == "check":
        for line in before:
            print(f"✗ {line}")
        print(f"{status_of(record)} record: " + (f"{len(before)} problem(s)" if before else "✓ no problem"))
        return 1 if before else 0
    if args.cmd == "add-step":
        if before:
            print(f"✗ the record has problems already; fix them or set it to draft first ({len(before)}):")
            for line in before[:10]:
                print(f"  {line}")
            return 1
        try:
            sid = add_step(record, [p for x in args.parents for p in x.split(",")], args.overview, args.software, args.version,
                           pairs(args.param, "--param"), args.params_file, args.description, pairs(args.result, "--result"))
        except ValueError as e:
            print(f"✗ {e}")
            return 1
        message = f"✓ step {sid} added"
    else:
        if args.status == "complete" and before:
            print("✗ not complete yet:")
            for line in before[:10]:
                print(f"  {line}")
            return 1
        record["status"] = args.status
        before = []                                              # the status changes what is checked
        message = f"✓ status: {args.status}"
    try:
        new = write_checked(args.record, record, read_at, before)
    except Conflict as e:
        print(f"✗ {e}")
        return 1
    if new:
        print("✗ nothing written; the record would have:")
        for line in new[:10]:
            print(f"  {line}")
        return 1
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
