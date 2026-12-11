# Naming and conventions

How ADAM names fields and writes values, and who looks after the terms. This is a working page: it changes with the schema.

- The **ontology term for each field** is in the schema, in the field's `_term_accession` companion (for example `imaging_method_term_accession`), and the lists of allowed values are on the [value list pages](enums/ImagingMethodEnum.md).
- The **standards that the schema follows**, the resources for analysis and quality control, and the lookup tools are on [Standards and resources](standards-and-resources.md).
- What a record must contain is on [Minimum reporting](minimum.md).

## Naming of fields

| Rule | Example |
| --- | --- |
| The level is never part of the key: module plus key | `study` / `private_until_date` |
| Keys are in snake_case, with the REMBI name where REMBI has one | `biological_entity`, `imaging_method` |
| An ontology value is a readable value plus a `<key>_term_accession` | `imaging_method: confocal_microscopy`, `imaging_method_term_accession: FBbi:00000251` |
| In JSON and YAML the modules are nested | `{"study": {"private_until_date": "2027-06-30"}}` |
| In OMERO there is one key-value namespace per module, and no dots in keys | namespace `study`, key `private_until_date` |
| Where one flat name is needed (SQL, Python) | `study__private_until_date` |

This follows the BioImage Archive (nested objects), MIHCSME (the `Annotation_groups` column) and the UMass templates (the `Module` column).

## Units

Values are stored in fixed units: µm, nm, mm, ms, s, °C, %, mW. The unit is part of the key, and is not typed in the value:

| Not this | This |
| --- | --- |
| `0.1 micrometer` | `x_um: 0.1` |
| `2.56 mm` | `working_distance_mm: 2.56` |
| `488 nm` | `wavelength_nm: 488` |
| `37 °C` | `temperature_c: 37` |

The ADAM keys that carry a unit are `x_um`, `y_um`, `z_um`, `working_distance_mm`, `wavelength_nm`, `wavelength_max_nm`, `excitation_wavelength_nm`, `from_nm`, `to_nm`, `exposure_time_ms`, `laser_power_percent`, `power_mw`, `interval_s`, `duration_s`, `temperature_c`, `min_temperature_c`, `max_temperature_c`, `co2_percent` and `total_size_bytes`. A quantity without a unit, such as magnification or numerical aperture, has none. Where a term for a unit is needed, it comes from the Units of Measurement Ontology (UO).

## The facility data dictionary

All agreed terms are LinkML enumerations in the schema (`adam_enums.tsv`): static lists for the short facility lists, such as the imaging methods, the immersion or the detector type. The system profiles are checked against these lists before they are published, and a facility can build the options of its own equipment database from them, so the schema decides.

- One person looks after the lists. Users ask for a new term through a ticket.
- `linkml-term-validator` can check terms against an ontology, can cache the ontologies and can run offline. It is not used yet.
- Dynamic enumerations (`reachable_from`), for open sets of terms, are an option for later.

## Open choices

- [ ] Tag the analysis steps with EDAM-Bioimaging now, or wait for a stable release.
- [ ] Who looks after the data dictionary, formally.
- [ ] Whether to use `linkml-term-validator` in the build.
- [x] The LiMi tier: Tier 1.
- [x] Units: in the key names.

The rules for naming folders and files are for each facility to decide. ADAM fixes only the experiment name pattern (see [Files and how to check a record](format.md)).
