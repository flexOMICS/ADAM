"""Words for the system pages and spec sheets: labels of the schema's lists, filter and light source text.

Shared by system_pages.py and spec_sheets.py; the labels come from linkml/adam_schema.yaml, so a
value like WaterDipping prints as 'Water dipping'.
"""

import os
from pathlib import Path

import yaml

SCHEMA = Path(__file__).resolve().parent.parent / "linkml" / "adam_schema.yaml"
ENUMS = yaml.safe_load(SCHEMA.read_text())["enums"]


# How the booking system is named in the pages and sheets: set ADAM_BOOKING_LABEL for your own ("Calendar ID", "Booking number", ...)
BOOKING_LABEL = os.environ.get("ADAM_BOOKING_LABEL", "Booking system ID")


def label(enum, value):
    """A value of a schema enum → its title (the value with spaces when it has none)."""
    pv = (ENUMS.get(enum) or {}).get("permissible_values", {})
    return (pv.get(value) or {}).get("title") or str(value).replace("_", " ")


def method(value):
    return label("ImagingMethodEnum", value)


def immersion(value):
    """'oil immersion', 'water dipping immersion', 'multi-immersion'."""
    text = label("ImmersionEnum", value).lower()
    return text if "immersion" in text else f"{text} immersion"


def filter_text(f):
    """A structured filter → '479/33' (centre/width), 'LP 570', 'SP 600', a dichroic's edge '500'; else as written."""
    if not f:
        return ""
    kind, lo, hi = f.get("kind"), f.get("from_nm"), f.get("to_nm")
    if kind == "BandPass" and lo is not None and hi is not None:
        return f"{(lo + hi) / 2:g}/{hi - lo:g}"
    if kind == "LongPass" and lo is not None:
        return f"LP {lo:g}"
    if kind == "ShortPass" and hi is not None:
        return f"SP {hi:g}"
    if kind == "Dichroic" and lo is not None:
        return f"{lo:g}"
    return f.get("raw", "")


def wavelength(light):
    """'488', or '485-685' for a tunable source; '' when not given."""
    lo, hi = light.get("wavelength_nm"), light.get("wavelength_max_nm")
    if lo is None:
        return ""
    return f"{lo:g}-{hi:g}" if hi is not None else f"{lo:g}"


def light_row(light):
    """(name, type label, wavelength, power) of a light source for a table."""
    power = light.get("power_mw")
    return (light.get("name", ""), label("LightSourceTypeEnum", light["type"]) if light.get("type") else "",
            wavelength(light), f"{power:g}" if power is not None else "")


def out_of_service_text(profile):
    """The line for a system that is out of service, else ''."""
    return "Out of service: this system is not available to users." if profile.get("out_of_service") else ""


def environment_row(d):
    """(device, temperature, humidity, CO2, O2, perfusion, temperature range, details) of an environmental
    control device for a table. 'None' (no control) is printed; a control that is not known stays empty."""
    name = " ".join(v for v in (d.get("manufacturer"), d.get("model")) if v) or d.get("name", "")
    lo, hi = d.get("min_temperature_c"), d.get("max_temperature_c")
    span = f"{lo:g}-{hi:g} °C" if lo is not None and hi is not None else (f"{lo:g} °C and up" if lo is not None else
                                                                          f"up to {hi:g} °C" if hi is not None else "")
    yes = lambda v: "" if v is None else ("yes" if v else "no")                         # noqa: E731
    return (name, label("TemperatureControlEnum", d["temperature_control"]) if d.get("temperature_control") else "",
            label("HumidityControlEnum", d["humidity_control"]) if d.get("humidity_control") else "",
            label("Co2ControlEnum", d["co2_control"]) if d.get("co2_control") else "",
            yes(d.get("o2_control")), yes(d.get("perfusion")), span, d.get("details", ""))
