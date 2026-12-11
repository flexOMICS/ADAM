import copy
from pathlib import Path

import pytest
import yaml
from adam_record import (
    HISTORY,
    Conflict,
    add_step,
    component_of,
    load,
    main,
    next_id,
    parameters_text,
    record_problems,
    relaxed,
    save,
    schema_errors,
)

ROOT = Path(__file__).resolve().parent.parent
MINIMUM = yaml.safe_load((ROOT / "examples/minimum-reporting-record.yaml").read_text())
CASE = yaml.safe_load((ROOT / "examples/case-1-single-chain.yaml").read_text())     # has analysis steps n1, n2


def fresh(record=CASE):
    return copy.deepcopy(record)


def test_the_examples_are_fine_before_we_touch_them():
    assert record_problems(fresh()) == [] and record_problems(fresh(MINIMUM)) == []


def test_next_id_goes_on_after_the_highest_step():
    assert next_id(fresh()) == "n3" and next_id(fresh(MINIMUM)) == "n1"


def test_a_step_is_appended_to_the_component_of_its_parent():
    record = fresh()
    sid = add_step(record, ["n2"], "Tracks of the mitochondria", "trackmate", "7.1", {"gap": "2"}, "tracks.json", results={"tracks": "out/t.csv"})
    assert sid == "n3" and component_of(record, "n3") is not None
    step = record["study_components"][0]["image_analysis"][-1]
    assert step["derived_from"] == ["n2"] and step["method"] == {"software": "trackmate", "version": "7.1",
                                                                  "parameters": "gap=2; full configuration: tracks.json"}
    assert step["results"] == [{"type": "tracks", "path": "out/t.csv"}] and record_problems(record) == []


def test_a_parent_that_is_not_in_the_record_is_refused():
    with pytest.raises(ValueError, match="not in the record: d9"):
        add_step(fresh(), ["d9"], "x")
    with pytest.raises(ValueError):
        add_step(fresh(), [], "x")


def test_a_step_from_the_wrong_kind_of_part_is_found_by_the_check():
    record = fresh()
    add_step(record, ["s1"], "Analysis straight from a specimen")                         # a specimen is no input of an analysis
    assert any("should come from" in p for p in record_problems(record))


def test_a_draft_is_checked_less_strictly():
    record = fresh()
    del record["study"]["description"]
    assert schema_errors(record) and any("description" in e for e in schema_errors(record))
    record["status"] = "draft"
    assert schema_errors(record) == []
    assert "required" not in str(relaxed({"a": {"required": ["x"], "minItems": 1, "type": "object"}}))


def test_a_draft_may_have_no_biosample_a_complete_record_may_not():
    record = fresh()
    for sc in record["study_components"]:
        sc["biosamples"] = []
    assert any("no biosample" in p for p in record_problems(record))
    record["status"] = "draft"
    assert not any("no biosample" in p for p in record_problems(record))


def test_parameters_text():
    assert parameters_text({}) is None and parameters_text({"a": 1, "b": "x"}) == "a=1; b=x"


def write(tmp_path, record):
    path = tmp_path / "study.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False))
    return path


def test_the_command_adds_a_step_and_keeps_the_old_version(tmp_path, capsys):
    path = write(tmp_path, fresh())
    assert main(["add-step", str(path), "--from", "n2", "--overview", "Tracks", "--software", "trackmate", "--version", "7.1",
                 "--param", "gap=2", "--result", "tracks=out/t.csv"]) == 0
    assert "step n3 added" in capsys.readouterr().out
    saved = yaml.safe_load(path.read_text())
    assert saved["study_components"][0]["image_analysis"][-1]["id"] == "n3"
    assert len(list((tmp_path / HISTORY / "study").glob("*.yaml"))) == 1             # the version before
    assert main(["check", str(path)]) == 0


def test_a_record_with_problems_is_not_extended_and_not_written(tmp_path, capsys):
    record = fresh()
    del record["study"]["description"]
    path = write(tmp_path, record)
    before = path.read_text()
    assert main(["add-step", str(path), "--from", "n2", "--overview", "x"]) == 1
    assert path.read_text() == before and "set it to draft" in capsys.readouterr().out
    assert main(["status", str(path), "draft"]) == 0
    assert main(["add-step", str(path), "--from", "n2", "--overview", "x"]) == 0           # a draft takes the step
    assert main(["status", str(path), "complete"]) == 1                                  # but it is not complete


def test_a_file_that_changed_in_the_meantime_is_refused(tmp_path):
    path = write(tmp_path, fresh())
    record, read_at = load(path)
    path.write_text(path.read_text() + "\n# someone else\n")
    with pytest.raises(Conflict):
        save(path, record, read_at)
