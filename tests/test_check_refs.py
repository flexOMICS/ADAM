"""The references inside a record: ids, derived_from, systems and the facility."""

from check_refs import problems


def record(**over):
    r = {"facility": {"id": "f"}, "systems": [{"id": "x1", "facility": "f"}],
         "study_components": [{
             "id": "c1", "biosamples": [{"id": "b1"}], "specimens": [{"id": "s1", "derived_from": ["b1"]}],
             "image_acquisitions": [{"id": "a1", "derived_from": ["s1"], "system_profile": "x1"}],
             "image_data": [{"id": "d1", "derived_from": ["a1"]}],
             "image_analysis": [{"id": "n1", "derived_from": ["d1"]}, {"id": "n2", "derived_from": ["d1", "n1"]}]}]}
    r.update(over)
    return r


def test_a_complete_record_is_fine():
    assert problems(record()) == []


def test_a_component_can_point_to_a_biosample_of_another():
    second = {"specimens": [{"id": "s2", "derived_from": ["b1"]}]}
    r = record()
    r["study_components"].append(second)
    assert problems(r) == []


def test_ids_are_unique_and_references_exist():
    r = record()
    r["study_components"][0]["specimens"].append({"id": "b1", "derived_from": ["b9"]})
    out = problems(r)
    assert "the id 'b1' is used twice" in out
    assert "specimen 'b1' comes from 'b9', which is not in the record" in out


def test_a_part_comes_from_the_right_kind():
    r = record()
    r["study_components"][0]["image_data"] = [{"id": "d1", "derived_from": ["s1"]}]
    assert any("image data 'd1' comes from specimen 's1'" in p for p in problems(r))


def test_a_record_needs_a_biosample():
    r = record()
    r["study_components"][0]["biosamples"] = []
    r["study_components"][0]["specimens"] = []
    assert "the record has no biosample" in problems(r)


def test_systems_and_facility():
    r = record(systems=[{"id": "x1", "facility": "other"}, {"id": "x1", "facility": "f"}])
    out = problems(r)
    assert "systems: the id 'x1' is used twice" in out and any("names the facility 'other'" in p for p in out)
    r = record()
    r["study_components"][0]["image_acquisitions"][0]["system_profile"] = "x2"
    assert any("system_profile 'x2' is not in systems" in p for p in problems(r))


def test_a_component_id_is_in_the_same_namespace_as_the_parts():
    r = record()
    r["study_components"][0]["id"] = "b1"
    assert "the id 'b1' is used twice" in problems(r)
