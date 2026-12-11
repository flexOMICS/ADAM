"""Minimum reporting: who requires a field, the modules, the profile paths, and the guard that keeps REMBI and the schema together."""

from pathlib import Path

import pytest
import yaml
from minimum_page import (
    check_consistent,
    described,
    items_of,
    profile_paths,
    read_fields,
    required_by,
    system_rows,
    wanted,
)

ROOT = Path(__file__).resolve().parent.parent


def field(cls, slot, required="", rembi="", level=""):
    return {"class": cls, "slot": slot, "required": required, "rembi_required": rembi, "upload_level": level,
            "title": "", "example": ""}


def test_required_by():
    assert required_by(field("A", "x", rembi="yes")) == "REMBI"
    assert required_by(field("A", "x", rembi="yes*")) == "REMBI, when the section is used"
    assert required_by(field("A", "x", required="true", rembi="—")) == "ADAM"


def test_the_guard_stops_a_rembi_field_that_is_not_required():
    check_consistent([field("A", "x", required="true", rembi="yes"), field("A", "y", rembi="no")])
    with pytest.raises(SystemExit):
        check_consistent([field("A", "x", rembi="yes")])
    with pytest.raises(SystemExit):
        check_consistent([field("A", "x", rembi="yes*")])


def test_wanted_groups_by_module_in_order_and_refuses_a_class_without_one():
    fields = [field("Study", "title", "true", "yes"), field("Biosample", "organism", "true", "yes"),
              field("Study", "doi", "", "no")]
    out = wanted(fields, {"Study": "Study", "Biosample": "Sample"})
    assert [(m, [f["slot"] for f in rows]) for m, rows in out] == [("Study", ["title"]), ("Sample", ["organism"])]
    with pytest.raises(SystemExit):
        wanted([field("Mystery", "x", "true")], {"Mystery": "Other"})


CLASSES = {"SystemProfile": {"attributes": {"objectives": {"range": "Objective", "multivalued": True},
                                            "instrument": {"range": "Instrument"},
                                            "filter_sets": {"range": "FilterSet", "multivalued": True},
                                            "name": {"range": "string"}}},
           "FilterSet": {"attributes": {"excitation": {"range": "Filter"}, "emission": {"range": "Filter"}}},
           "Objective": {}, "Instrument": {}, "Filter": {}}
PROFILE = {"instrument": {"model": "M"},
           "objectives": [{"name": "10x", "model": "A"}, {"name": "20x"}],
           "filter_sets": [{"name": "GFP", "excitation": {"from_nm": 470}, "emission": {"from_nm": 500, "to_nm": 550}}]}


def test_profile_paths_come_from_the_schema():
    paths = profile_paths(CLASSES)
    assert paths["Objective"] == [["objectives[]"]] and paths["Instrument"] == [["instrument"]]
    assert paths["Filter"] == [["filter_sets[]", "excitation"], ["filter_sets[]", "emission"]]


def test_items_of_follows_the_paths():
    paths = profile_paths(CLASSES)
    assert [o["name"] for o in items_of(PROFILE, "Objective", paths)] == ["10x", "20x"]
    assert len(items_of(PROFILE, "Filter", paths)) == 2 and items_of({}, "Objective", paths) == []


def test_described_counts_systems_where_every_item_has_the_value():
    paths = profile_paths(CLASSES)
    other = {"objectives": [{"model": "B"}]}
    assert described([PROFILE, other], "Objective", "model", paths) == (1, 2)       # the first has a 20x without a model
    assert described([PROFILE, other], "Objective", "name", paths) == (1, 2)
    assert described([{}], "Objective", "model", paths) == (0, 0)                   # no objectives: not counted


def test_system_rows_only_tier_1_attributes_of_known_classes():
    limi = [{"class": "Objective", "attribute": "Model", "depth": "1", "tier": "1"},
            {"class": "Objective", "attribute": "Notes", "depth": "1", "tier": "3"}]
    mapping = [{"limi_class": "Objective", "limi_attribute": "Model", "adam_class": "Objective", "adam_field": "model"},
               {"limi_class": "Objective", "limi_attribute": "Notes", "adam_class": "Objective", "adam_field": "notes"}]
    rows = system_rows(limi, mapping, [PROFILE], profile_paths(CLASSES))
    assert rows == [("Objective", [("`Objective.model`", "Model", 0, 1)])]


def test_the_real_table_passes_the_guard():
    check_consistent(read_fields(ROOT / "linkml/schemasheets/adam_classes.tsv"))


def test_every_required_class_of_the_real_schema_has_a_module():
    from make_nav import module_of
    classes = yaml.safe_load((ROOT / "linkml/adam_schema.yaml").read_text())["classes"]
    modules = module_of(classes)
    wanted(read_fields(ROOT / "linkml/schemasheets/adam_classes.tsv"), modules)       # raises on a class without a module
    assert modules["AdamRecord"] == "Record" and modules["Study"] == "Study" and modules["Objective"] == "Microscope"
