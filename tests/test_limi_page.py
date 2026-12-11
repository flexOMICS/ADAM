"""The Standards page: Tier 1 attributes and what the profile carries."""

from limi_page import coverage, tier1

LIMI = [{"class": "Objective", "attribute": "Model", "depth": "1", "tier": "1"},
        {"class": "Objective", "attribute": "LensNA", "depth": "1", "tier": "1"},
        {"class": "Objective", "attribute": "AnnotationRef", "depth": "1", "tier": "1"},
        {"class": "Objective", "attribute": "ID", "depth": "1", "tier": "1"},
        {"class": "Objective", "attribute": "WorkingDistance", "depth": "1", "tier": "2"},
        {"class": "Objective", "attribute": "Deep", "depth": "2", "tier": "1"}]


def test_tier1_is_direct_attributes_without_references_and_ids():
    assert tier1(LIMI, "Objective") == ["LensNA", "Model"]


def test_coverage_splits_carried_and_missing():
    mapping = [{"limi_class": "Objective", "limi_attribute": "Model", "adam_class": "Objective", "adam_field": "model"}]
    assert coverage(LIMI, mapping) == [("Objective", ["LensNA", "Model"], ["Model"], ["LensNA"])]
