# Files and how to check a record

ADAM uses four kinds of file. All are YAML.

**1. The schema (`adam_schema.yaml`).** This is the template for everything that can be described, written in
LinkML. It lists every class and field, its type, its allowed values and whether it is required. You do not fill it
in. You check your files against it. A copy as JSON Schema (`adam_schema.json`) lets any tool check a file, not only
LinkML. Both are on the [Downloads](files.md) page.

**2. The system profile (`profiles/<facility>/systems/<id>.yaml`).** One file per microscope with the detailed
metadata: objectives, detectors, light sources, filter cubes. A facility can write it by hand or generate it from its own equipment database. An excerpt:

```yaml
id: example-confocal
instrument: {manufacturer: Example Optics, model: C-1}
objectives:
  - {name: Example 63x/1.40 Oil, magnification: 63x, numerical_aperture: "1.40", immersion: Oil}
```

**3. The facility profile (`profiles/<facility>/facility.yaml`).** One file per facility, filled in once: its name, institution, contact and the acknowledgement text. Every system profile names its facility. A record carries a copy of it.

**4. The record.** One file per study, next to the data. It holds the study, its study components (sample, acquisition, image
information, analysis) and, at the end, a copy of the profile of each microscope used, as it was at the acquisition. Each
acquisition names its microscope with `system_profile: example-confocal`. The copy is taken from the file
`profiles/example-facility/systems/example-confocal.yaml`, so nobody types it: `python site-extra/attach_profiles.py record.yaml --facility example-facility --profiles profiles` appends the facility and the systems to a record. A valid example with everything required:
[minimum-reporting-record.yaml](downloads/examples/minimum-reporting-record.yaml) (see [Minimum reporting](minimum.md)).

## Checking a record

`adam_schema.yaml` holds all the definitions. Each kind of file has its own definition in it, called a class:

| Class | What it describes |
| --- | --- |
| `AdamRecord` | A whole record |
| `Study`, `Biosample`, `ImageAcquisition`, `ImageData` | The parts of a record |
| `SystemProfile` | A microscope |
| `Objective`, `Detector`, `LightSource`, `FilterSet` | The parts of a microscope |

Your file does not say which class it follows, so you tell the checker:

```
linkml-validate -s adam_schema.yaml -C AdamRecord record.yaml
```

| Part | Meaning |
| --- | --- |
| `linkml-validate` | The checking program. It comes with LinkML (`pip install linkml`). |
| `-s adam_schema.yaml` | The schema: the file with all the definitions. |
| `-C AdamRecord` | The class your file should match. Use `-C SystemProfile` to check a microscope file instead. |
| `record.yaml` | Your file. |

The result is `No issues found`, or one line per problem with the field name and the reason, for example a missing
required field or a value that is not on the list.

No LinkML? Check the file against `adam_schema.json` with any JSON Schema validator.

Both checks report missing required fields, empty lists where a list is required, and values that are not on a
list. The required fields include everything the BioImage Archive's REMBI model requires, so **a record that passes
is complete for REMBI**. The schema also marks, for each field, when our upload tool asks for it while a record is being
filled in (block, warn, at deposit). The check does not use these marks.

## Project, study and experiment

The project data management guide organises everything as Project > Study > Experiment, and mirrors it in the lab notebook, on the data servers and in
the reports. In a record:

| In the guide | In the record |
| --- | --- |
| Project (its number in the booking system, or its register ID) | `study.project_id` |
| Study | `study` |
| Experiment | a study component (`study_components`) |

An experiment has a name that follows one strict rule: the ISO date, an underscore, and a short description with words
joined by hyphens, for example `2026-01-01_epoxyd-embedding`. The lab notebook entry and the data folder have the same name. In
the record it is `study_components[].experiment_id`. The schema checks the shape of the name (letters, digits and
hyphens only, no spaces or accents). Whether the date is a real day, and whether the folder is named like this, is
checked by the file-name validator.
