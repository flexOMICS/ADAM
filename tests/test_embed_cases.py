"""The example records on the page come from the files in examples/."""

from embed_cases import embed

FILE = "study:\n  title: x\n\n# A copy of the facility profile, as it was.\nfacility:\n  id: f\n"


def test_a_marker_becomes_a_closed_block_without_the_profile_copies():
    out = embed("Before\n<!-- case: case-1.yaml -->\nAfter\n", {"case-1.yaml": FILE})
    assert out.startswith("Before\n??? example \"Show the full record of case 1\"")
    assert "    study:\n      title: x" in out and "facility:\n" not in out.replace("`facility`", "")
    assert "a copy of the facility profile and of the profile of each microscope used" in out and out.endswith("After\n")


def test_the_blocks_are_numbered_in_order():
    out = embed("<!-- case: a.yaml -->\n<!-- case: b.yaml -->\n", {"a.yaml": FILE, "b.yaml": FILE})
    assert "case 1\"" in out and "case 2\"" in out
