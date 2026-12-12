# Change log

What changed in the schema, newest first. Other programs read the schema (validators, upload tools, profile generators), so a
change that can break them is marked **breaking**.

**Version numbers.** Before 1.0, a change of the minor number (0.1, 0.2, ...) may be breaking. From 1.0 on, a breaking
change raises the major number, a new optional field raises the minor number, and a fix raises the last number. The
version is in `linkml/schemasheets/adam_header.yaml`; a release is a git tag `vX.Y.Z`.

## 0.13.0 (draft, not released)

Work in progress on the branch `0.13.0`; see the draft pull request. Not for pinning.

**Added (optional; existing records stay valid)**

- `AcquisitionChannel.scan_settings`: the same block `ScanSettings`, for the values that differ in one channel (for example line
  averaging 1 in one channel and 2 in the others, as in a Leica sequential acquisition). Values given there win for the channel.
- `ScanSettings.disk_speed_rpm`: rotation speed of the disk of a spinning-disk scanner, where the software logs it.
- `examples/case-3-two-components.yaml` shows a channel with its own line averaging.

## 0.12.0 (2026-12-12)

**Added (optional; existing records stay valid)**

- `ImageAcquisition.scan_settings`: a new optional block `ScanSettings` for confocal and other scanning systems (leave it out
  for widefield): `pinhole_size_um`, `pinhole_airy_units`, `pinhole_spacing_um`, `zoom`, `scan_direction` (new value list
  `ScanDirectionEnum`), `scan_speed_hz`, `pixel_dwell_time_us`, `frame_time_s`, `line_averaging`, `frame_averaging` and
  `scan_rotation_deg`. Mapped to the LiMi `ConfocalScannerSettings` where LiMi has the attribute (`reference/limi-model/mapping.csv`).
- `examples/case-3-two-components.yaml` shows scan settings for its confocal.

## 0.11.0 (2026-12-12)

**Added (optional fields; existing records stay valid)**

- `ImageAcquisition.tile_order` (new value list `TileOrderEnum`: raster, snake, other), `tile_positions` (a list of the new
  `TilePosition`: tile index and x, y, z in micrometres), `tile_positions_file` and `tile_position_reference`. Leave `z_um` empty if the instrument does not record a z position per tile.

## 0.10.0 (2026-12-12)

**Added (optional fields; existing records stay valid)**

- `AcquisitionChannel.detector`: the detector of one channel, when it differs from the detector of the acquisition.
- `Component.version`: firmware or software version of a part.
- `ImageAcquisition.tile_columns`, `tile_rows`, `tile_overlap_percent`: the tile grid of a stitched image.
- `Annotations.id` and `Annotations.derived_from`: a name for the annotations and the ids of the images they were made on
  (MIFA: annotation id, source image).

**Changed (breaking for records that use the field)**

- `Annotations.annotation_type` is a list of values from a new value list `AnnotationTypeEnum` (the eleven values of the MIFA
  model: class labels, bounding boxes, counts, derived annotations, geometrical annotations, graphs, point annotations,
  segmentation mask, tracks, weak annotations, other), and several can apply. It was one free-text string. The example
  records do not use the field.

**Examples**

- `examples/case-3-two-components.yaml` shows the tile grid and a detector per channel.

## 0.9.1 (2026-12-11)

**Changed**

- The example facility is made up throughout: its four system profiles (and the copies in the example records and in
  `archive/`) no longer carry real manufacturers, product names, catalogue numbers or links. No field of the schema
  changed; only example texts in the field descriptions did.

## 0.9.0 (2026-12-11)

**Breaking.**

- The schema moved to its own home, `https://github.com/flexOMICS/ADAM`. The schema id and the `adam` prefix are now
  `https://flexomics.github.io/ADAM/` (they were an internal address).
- `InstrumentIdentifiers.ppms_system_id` is now `booking_system_id`, and `Operator.ppms_user_id` and
  `Uploader.ppms_user_id` are now `booking_user_id`. They hold the identifier of the system or the user in the
  facility's booking system, whichever it is. Rename the keys in your records and profiles.

**Changed**

- The example values and descriptions of the schema no longer refer to one facility or one booking or notebook system.

## 0.8.0 (2026-12-01)

**Added**

- `AdamRecord.status`: `draft` (the record is still being written: the required fields and minimum lengths are not enforced, the references between the parts are) or `complete` (the schema is enforced). Optional; a record without a status counts as complete. The new tool `site-extra/adam_record.py` (add an analysis step, set the status, check a record) uses it.

## 0.7.0 (2026-11-26)

**Breaking** (nothing was in use yet).

**Added**

- `StudyComponent.id` (required), in the same form as the id of every other part (for example `c1`). Several components
  can share one `experiment_id`. `site-extra/check_refs.py` checks that ids are unique across components and parts.

## 0.6.0 (2026-11-26)

The record is built the way REMBI builds a real record. **Breaking** (nothing was in use yet).

**Changed**

- `biosamples`, `specimens`, `image_acquisitions`, `image_data`, `image_correlation` and `image_analysis` moved from
  `AdamRecord` into `StudyComponent`, as lists. A study component holds the whole chain. `image_data` is a list now.
- `StudyComponent.biosamples` is optional: a component can point to a biosample of another component. REMBI needs a
  biosample; the check is in `site-extra/check_refs.py`.

**Added**

- `id` (required) on `Biosample`, `Specimen`, `ImageAcquisition`, `ImageData`, `ImageCorrelation` and `ImageAnalysis`.
- `derived_from` (required, a list of ids) on every one of them except `Biosample`: what the part comes from. The
  references (they exist, they are the right kind, ids are unique) are checked by `site-extra/check_refs.py`.
- `site-extra/attach_profiles.py`: appends the facility and the systems to a record, from the archive of profile versions.
- Five example records, one per REMBI case, in `examples/`. The build validates them and shows them on the page
  "How a record is built".

## 0.5.0 (2026-11-26)

**Added**

- `AdamRecord.systems` (required, a list of `SystemProfile`): a copy of the profile of each microscope used, as it was
  at the acquisition. `ImageAcquisition.system_profile` is the id of its entry.
- `AdamRecord.facility` (required, a `FacilityProfile`): a copy of the facility profile.
- `SystemProfile.valid_from` (optional, a date): the day this version of the profile came into effect. The version in
  `systems` is the one valid on the acquisition date. Older versions are archived under
  `profiles/<facility>/archive/<system>/<valid_from>.yaml`.

**Breaking:** a record without `systems` and `facility` is no longer valid. Nothing was in use yet.
The references between `system_profile`, `systems` and the facility are checked by `site-extra/check_refs.py`
(in the build), because the schema cannot check them.

## 0.4.0 (2026-11-26)

**Added**

- Four super-resolution methods in `ImagingMethodEnum`, with their FBbi IDs: structured illumination microscopy
  (SIM, FBbi:00000332), STED (FBbi:00000334), STORM (FBbi:00000336) and PALM (FBbi:00000335). The list had only the
  methods our systems had used.

## 0.3.1 (2026-11-26)

**Changed**

- The descriptions of `Biosample` and `Specimen` say what each is, for biologists: the biological material itself,
  and what is put under the microscope after preparation. No change to fields.

## 0.3.0 (2026-11-26)

**Added**

- `description` (optional, free text) on `Specimen`, `ImageAcquisition`, `ImageData`, `ImageCorrelation` and
  `ImageAnalysis`, so that every part of the record has a short text for the reader. `Study`, `StudyComponent`
  and `Biosample` had one already. Nothing else changed.

## 0.2.0 (2026-11-25)

**Added**

- `SystemProfile.out_of_service` (optional, true or false): the page and the spec sheet of a system that is out of
  service say so.

## 0.1.0 (2026-11-25)

The first numbered version. It collects the changes made in November 2026, since the draft that had no number.

**Breaking**

- **Strict REMBI.** Every field REMBI requires is now required (34 fields, 13 of them only when their section is used),
  and so are the record sections `study_components`, `biosamples`, `specimens` and `image_acquisitions`. A required
  list needs at least one entry. A record that passes the check is complete for REMBI.
- `ImageAcquisition.imaging_method_term_accession` is required.
- `Study.local_id` is removed. The experiment's name is `StudyComponent.experiment_id` (new, optional, with a pattern).
- `Objective.working_distance` is now `working_distance_mm`, a number.
- `Funding.grant_references` is a list of `GrantReference` (identifier and funder), no longer a list of text.
- `SystemProfile.environment_control`, `temperature_control`, `humidity_control` and `co2_control` are replaced by
  `environmental_control_devices` (class `EnvironmentalControlDevice`, as in LiMi).

**No longer required**

- `ImageAcquisition.acquisition_datetime`, `Instrument.identifiers` and `Study.project_id`.

**Added**

- A `pattern` column in the schema table, and the experiment-name pattern.
- Optional `url` on `Objective`, `Detector`, `LightSource`, `FilterSet` and `Component`.
- `Annotator.email`, `GrantReference`, and REMBI marks and titles for the author, affiliation, organism, funding,
  publication, link and imaging-method fields.

**Corrected**

- `ImageAcquisition.objective` is required by ADAM, not by REMBI (REMBI has no objective field).
