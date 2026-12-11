"""The menu: which part and module a class belongs to."""

from make_nav import enum_title, group_classes, module_of, spaced


def test_a_class_goes_to_the_first_part_that_reaches_it():
    classes = {"AdamRecord": {}, "Study": {"attributes": {"authors": {"range": "Author"}}}, "Author": {},
               "SystemProfile": {"attributes": {"objectives": {"range": "Objective"}}}, "Objective": {},
               "ImageAcquisition": {"attributes": {"objective": {"range": "Objective"}}}}
    parts = dict(group_classes(classes))
    assert parts["Study"] == ["Author", "Study"]
    assert parts["System profile"] == ["Objective", "SystemProfile"]      # the system profile claims the shared class first
    assert parts["Image acquisition"] == ["ImageAcquisition"]


def test_the_root_of_another_part_is_not_followed():
    classes = {"AdamRecord": {}, "Study": {}, "StudyComponent": {"attributes": {"biosamples": {"range": "Biosample"}}},
               "Biosample": {"attributes": {"organism": {"range": "Organism"}}}, "Organism": {}}
    parts = dict(group_classes(classes))
    assert parts["Study"] == ["Study", "StudyComponent"]
    assert parts["Biosample"] == ["Biosample", "Organism"]


def test_module_of():
    classes = {"AdamRecord": {}, "Study": {}, "SystemProfile": {}, "FacilityProfile": {}, "Lonely": {}}
    assert module_of(classes) == {"AdamRecord": "Record", "Study": "Study", "SystemProfile": "Microscope",
                                  "FacilityProfile": "Facility", "Lonely": "Other"}


def test_titles():
    assert spaced("ImageAcquisition") == "Image acquisition"
    assert enum_title("ImagingMethodEnum") == "Imaging method" and enum_title("Co2ControlEnum") == "CO2 control"
