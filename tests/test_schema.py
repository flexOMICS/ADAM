"""The schema and what is built from it: finishing step, name pattern, examples and profiles."""

import json
import re
from pathlib import Path

import yaml
from check_names import BAD, GOOD, find_pattern
from finish_schema import require_one
from jsonschema import Draft201909Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.load(open(ROOT / "linkml/adam_schema.json"))


def check(instance, cls):
    return [e.message for e in Draft201909Validator({"$ref": f"#/$defs/{cls}", "$defs": SCHEMA["$defs"]}).iter_errors(instance)]


def test_a_required_list_needs_one_entry():
    schema = {"classes": {"A": {"attributes": {"authors": {"required": True, "multivalued": True},
                                                "tags": {"multivalued": True}, "title": {"required": True}}}}}
    require_one(schema)
    attributes = schema["classes"]["A"]["attributes"]
    assert attributes["authors"]["minimum_cardinality"] == 1
    assert "minimum_cardinality" not in attributes["tags"] and "minimum_cardinality" not in attributes["title"]


def test_the_experiment_name_pattern():
    pattern = find_pattern(SCHEMA)
    assert all(re.match(pattern, name) for name in GOOD) and not any(re.match(pattern, name) for name in BAD)


def test_every_required_list_of_the_schema_has_a_minimum():
    schema = yaml.safe_load((ROOT / "linkml/adam_schema.yaml").read_text())
    for cls in schema["classes"].values():
        for slot in (cls.get("attributes") or {}).values():
            if slot.get("required") and slot.get("multivalued"):
                assert slot.get("minimum_cardinality") == 1


def test_the_examples_are_valid_records():
    for path in (ROOT / "examples").glob("*.yaml"):
        assert check(yaml.safe_load(path.read_text()), "AdamRecord") == [], path.name


def test_an_incomplete_record_is_rejected():
    record = yaml.safe_load((ROOT / "examples/minimum-reporting-record.yaml").read_text())
    del record["study"]["description"]
    assert any("description" in message for message in check(record, "AdamRecord"))
    record = yaml.safe_load((ROOT / "examples/minimum-reporting-record.yaml").read_text())
    record["study"]["authors"] = []
    assert check(record, "AdamRecord")


def test_the_profiles_are_valid():
    for path in list((ROOT / "examples/profiles").glob("*/systems/*.yaml")):
        assert check(yaml.safe_load(path.read_text()), "SystemProfile") == [], path.name
    for path in list((ROOT / "examples/profiles").glob("*/facility.yaml")):
        assert check(yaml.safe_load(path.read_text()), "FacilityProfile") == [], path.name
