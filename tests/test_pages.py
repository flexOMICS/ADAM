"""The words on the system pages and spec sheets."""

from profile_text import environment_row, label, out_of_service_text
from spec_sheets import part as pdf_part
from system_pages import linked, mm
from system_pages import part as page_part


def test_lengths_and_links():
    assert mm(0.14) == "0.14 mm" and mm(2.56) == "2.56 mm" and mm(None) == "" and mm(10) == "10 mm"
    assert linked("63x", "https://v") == "[63x](https://v)" and linked("63x", "") == "63x" and linked("", "https://v") == ""


def test_part_number_is_the_link():
    assert page_part("1550", "https://v") == "[1550](https://v)"
    assert page_part("", "https://v") == "[datasheet](https://v)" and page_part("1550", "") == "1550" and page_part("", "") == ""
    assert pdf_part("1550", "https://v") == ("1550  datasheet", "https://v")
    assert pdf_part("1550", "") == "1550" and pdf_part(None, "") == ""


def test_labels_come_from_the_schema():
    assert label("ImmersionEnum", "Oil") == "Oil" and label("ImmersionEnum", "WaterDipping") == "Water dipping"


def test_an_environmental_control_device_row():
    device = {"manufacturer": "Tokai Hit", "model": "STX", "temperature_control": "Stage-top chamber", "o2_control": True,
              "perfusion": False, "min_temperature_c": 25, "max_temperature_c": 40, "details": "top stage"}
    assert environment_row(device) == ("Tokai Hit STX", "Stage-top chamber", "", "", "yes", "no", "25-40 °C", "top stage")
    assert environment_row({"name": "Chamber", "max_temperature_c": 40})[0] == "Chamber"
    assert environment_row({"max_temperature_c": 40})[6] == "up to 40 °C"


def test_a_system_out_of_service_says_so():
    assert out_of_service_text({"out_of_service": True}).startswith("Out of service")
    assert out_of_service_text({"out_of_service": False}) == "" and out_of_service_text({}) == ""
