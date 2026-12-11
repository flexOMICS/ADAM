"""Which version of a profile goes into a record."""

from attach_profiles import acquisitions, pick, plan

VERSIONS = ["2026-09-14", "2026-11-26"]


def test_the_latest_version_on_or_before_the_acquisition():
    assert pick(VERSIONS, "2026-10-01T10:00:00+02:00") == ("2026-09-14", "")
    assert pick(VERSIONS, "2026-11-26") == ("2026-11-26", "")
    assert pick(VERSIONS, "2027-01-05") == ("2026-11-26", "")


def test_an_acquisition_older_than_the_archive_gets_the_oldest_version_and_a_warning():
    version, warning = pick(VERSIONS, "2026-08-04T10:00:00+02:00")
    assert version == "2026-09-14" and "older than the oldest archived version" in warning


def record(*dates):
    return {"study_components": [{"image_acquisitions": [{"system_profile": "x", "acquisition_datetime": d} for d in dates]}]}


def test_the_first_acquisition_of_a_system_decides_and_a_later_change_is_reported():
    assert acquisitions(record("2026-11-30", "2026-10-01")) == {"x": ["2026-10-01", "2026-11-30"]}
    out = plan(record("2026-10-01", "2026-11-30"), lambda sid: VERSIONS)
    assert out[0][0:2] == ("x", "2026-09-14") and "newer version exists" in out[0][2][0]


def test_a_system_without_archive_is_reported():
    assert plan(record("2026-10-01"), lambda sid: []) == [("x", None, ["no archived profile of 'x'"])]
