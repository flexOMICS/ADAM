# How a record is built

[Download markdown](https://github.com/flexOMICS/ADAM/raw/main/pages/how-a-record-is-built.md){ .md-button } [Open in GitHub](https://github.com/flexOMICS/ADAM/blob/main/pages/how-a-record-is-built.md){ .md-button }

This is the structure of an ADAM record, built the way REMBI builds a real record. The schema has this structure. The six examples below are whole records in the [downloads](files.md), and the build checks them.

## The logic

- A **record** describes one **study**.
- A study has one or more **study components**. A study component is one coherent piece of work: a sample, how it was prepared, how it was imaged, the image files, and what was done with them.
- Inside a study component there is a chain: biosample, specimen, image acquisition, image data, analysis.
- Every part has an **id** (the study component too), and every part except a biosample says what it **comes from** (`derived_from`, a list of ids). The chain is therefore written down, and a checker can verify that every reference points to something that exists.

!!! info "Biosample and specimen"

    **Biosample:** the biological material itself, as it exists before any preparation for imaging. The HeLa cells growing in a flask are a biosample, and so is a piece of mouse liver.

    **Specimen:** what is put under the microscope after preparation: the fixed, stained cells on the coverslip, or the sections on the slide.

    One biosample can give several specimens, for example untreated and stressed cells from the same culture (case 2).

!!! info "The microscope, as it was at the acquisition"

    The record ends with a `systems` block: a copy of the description of each microscope used (objectives, detectors, light sources, filters), taken from the facility's system profile as it was **at the time of the acquisition**: the version with the latest `valid_from` on or before the acquisition date. Each image acquisition names its entry with `system_profile`, for example `leica-stellaris-metchnikoff`, and adds only what is specific to it: the objective used, the pixel size, the channels. A profile is small (about 100 lines), so the record is complete in one file, and it stays correct if the microscope is changed later. The copy is made by a small tool (`site-extra/attach_profiles.py`) from the archive of profile versions, so nobody types it. The live profiles are on the pages under [Microscopes](systems/index.md).

![One study component with a simple chain: biosample b1, specimen s1, acquisition a1, image data d1, analysis n1](img/record-case-1-single-chain.svg)

This follows the REMBI guidance and the records in the BioImage Archive, where the study components are inside the study and hold their own biosample, specimen, acquisition and analysis. The archive only implies which part belongs to which (by numbering, for example `Specimen-2-1`). ADAM writes it down.

## The cases

REMBI explains study components with five examples on its page [Examples of study components](https://www.ebi.ac.uk/bioimage-archive/rembi-help-examples/), which links to real records in the BioImage Archive. Here is each of them in ADAM, followed by a sixth that ADAM adds, as a figure and the part of the record that matters. Every part has an id for the computer and a short `description` for the reader. The snippets leave out the other fields; the button under each case opens the whole record.

In the whole records, `systems` at the end is the microscope description, and each acquisition names its entry with `system_profile`.

### 1. One specimen from one biosample

The simple chain above. Most experiments are like this.

```yaml
study_components:
  - id: c1
    name: Mitochondrial fission after stress
    experiment_id: 2026-08-04_e1-mito-fission-stress
    biosamples:
      - {id: b1, description: "HeLa cells, passage 12"}
    specimens:
      - {id: s1, derived_from: [b1], description: "fixed with 4% PFA, stained for TOM20"}
    image_acquisitions:
      - {id: a1, derived_from: [s1], description: "confocal fluorescence microscopy"}
    image_data:
      - {id: d1, derived_from: [a1], description: "24 z-stacks, 3 channels"}
    image_analysis:
      - {id: n1, derived_from: [d1], description: "segmentation of mitochondria and count per cell"}
```

<!-- case: case-1-single-chain.yaml -->

### 2. Several specimens from one biosample

The specimens get different growth or imaging protocols and are then imaged. One biosample has several specimens.

![One biosample, two specimens, each with its own acquisition and image data, analysed together](img/record-case-2-several-specimens.svg)

```yaml
    biosamples:
      - {id: b1, description: "HeLa cells, one culture"}
    specimens:
      - {id: s1, derived_from: [b1], description: "untreated, fixed"}
      - {id: s2, derived_from: [b1], description: "2 h stress, then fixed"}
    image_acquisitions:
      - {id: a1, derived_from: [s1], description: "confocal microscopy"}
      - {id: a2, derived_from: [s2], description: "confocal microscopy"}
    image_data:
      - {id: d1, derived_from: [a1], description: "control images"}
      - {id: d2, derived_from: [a2], description: "stressed images"}
    image_analysis:
      - {id: n1, derived_from: [d1, d2], description: "number, length per cell"}
```

<!-- case: case-2-several-specimens.yaml -->

### 3. The same biosample, different specimens and acquisitions

When both the specimen and the way of imaging differ (here thin sections on a confocal, and a cleared piece of the same liver on a light-sheet microscope), the work is split into **two study components**. The biosample is made once, in the first component. The second one points to it, and nothing is copied. A pointer into another component is written with the same `derived_from`.

![Two study components; the specimen of the second component comes from the biosample b1 of the first](img/record-case-3-two-components.svg)

```yaml
study_components:
  - id: c1
    name: Component 1, sections on the confocal
    biosamples:
      - {id: b1, description: "mouse liver, one animal"}
    specimens:
      - {id: s1, derived_from: [b1], description: "thin sections, stained"}
    # ...
  - id: c2
    name: Component 2, cleared piece on the light-sheet
    specimens:
      - {id: s2, derived_from: [b1], description: "cleared piece, stained"}   # b1 is in component 1
    # ...
```

<!-- case: case-3-two-components.yaml -->

### 4. Several biosamples, one acquisition

Different biosamples and specimens can be in the same component when the acquisition method and its parameters are the same, for example several tissues on one slide.

![Two biosamples and two specimens, imaged by one acquisition](img/record-case-4-shared-acquisition.svg)

```yaml
    biosamples:
      - {id: b1, description: "mouse liver"}
      - {id: b2, description: "mouse kidney"}
    specimens:
      - {id: s1, derived_from: [b1], description: "liver section, left on the slide"}
      - {id: s2, derived_from: [b2], description: "kidney section, right on the slide"}
    image_acquisitions:
      - {id: a1, derived_from: [s1, s2], description: "widefield fluorescence, both sections in one run"}
```

<!-- case: case-4-shared-acquisition.yaml -->

### 5. The same sample, two imaging methods, one analysis

The same specimen is imaged with two methods, and the images are analysed together (for example confocal and structured illumination microscopy). The analysis names both sets of image data. If part of the data lived in another archive, its link would go in the study's `links`.

![One specimen, two acquisitions with their image data, and one analysis that uses both](img/record-case-5-two-methods-one-analysis.svg)

```yaml
    specimens:
      - {id: s1, derived_from: [b1], description: "fixed cells, stained for TOM20"}
    image_acquisitions:
      - {id: a1, derived_from: [s1], description: "confocal, 63x oil"}
      - {id: a2, derived_from: [s1], description: "Lattice SIM, 63x oil"}
    image_data:
      - {id: d1, derived_from: [a1], description: "confocal stack"}
      - {id: d2, derived_from: [a2], description: "SIM stack, reconstructed"}
    image_analysis:
      - {id: n1, derived_from: [d1, d2], description: "mitochondria width measured in both"}
```

<!-- case: case-5-two-methods-one-analysis.yaml -->

### 6. Replicates, one analysis

Several biological replicates, for example five mice, each with its own biosample, specimen, acquisition and image data. They are one study component because one analysis uses all of them. This one is ADAM's own and is not among the REMBI examples. What decides whether work is one component or several is whether it feeds the same analysis (see Record structure: to discuss).

![Five biosamples, each with its specimen, acquisition and image data, and one analysis that uses all five](img/record-case-6-replicates-one-analysis.svg)

```yaml
    biosamples:
      - {id: b1, description: "liver of mouse 1"}
      # ... b2 to b5
    specimens:
      - {id: s1, derived_from: [b1], description: "liver section of mouse 1"}
      # ... s2 to s5
    image_acquisitions:
      - {id: a1, derived_from: [s1], description: "confocal, 63x oil, same settings for all"}
      # ... a2 to a5
    image_data:
      - {id: d1, derived_from: [a1], description: "images of mouse 1"}
      # ... d2 to d5
    image_analysis:
      - {id: n1, derived_from: [d1, d2, d3, d4, d5], description: "mitochondria number and length per cell, compared between the mice"}
```

<!-- case: case-6-replicates-one-analysis.yaml -->

## Analysis is a chain too

A pipeline has several steps, for example segmentation, spot detection and counting. Each step is an `image_analysis` item. It comes from image data or from an earlier step, and it records its method (software, version and parameters), its parameters, and what it produced. For a step with a model, the details of the model go with it (MIFA). This is the "record that follows the analysis" of the next-generation file formats roadmap, and it fits how an RO-Crate describes a workflow.

```yaml
    image_analysis:
      - {id: n1, derived_from: [d1], method: {software: Cellpose, version: "3.0"}}        # segmentation
      - {id: n2, derived_from: [d1, n1], method: {software: Spotiflow, version: "0.5"}}   # spots, using the masks
      - {id: n3, derived_from: [n1, n2], method: {software: counting-script, version: "1.0"}}   # per-cell counts
```

## Where the metadata comes from

| Part | Fields | Source |
| --- | --- | --- |
| Study | title, description, keywords, release date | the lab notebook |
| Study | authors, ORCIDs, project, funding | the facility's staff and project records |
| Study | principal investigator, affiliations | the booking system |
| Study | license, embargo, anything else | a small file in the study folder, filled in once per study |
| Study component | name, experiment | the folder name (`experiment_id`) and the lab notebook |
| Biosample, specimen | sample, preparation | the lab notebook, and the sample keys in the file names |
| Image acquisition | instrument, objective, settings | the image headers, and the system profile |
| Image data | files, formats, checksums | the validator's checksum list and the file names |
| Image analysis | method (software, version, parameters), inputs | the analysis tools and the analysis steps written into the record |

Each source is a separate gatherer, and the record is assembled from all of them.

## What the checker verifies

The schema checks that every part has an `id` and, except for a biosample, a `derived_from`. A second check, `site-extra/check_refs.py`, covers what the schema cannot. It runs in the build on the examples, and the upload tool will run it on every record.

- Every id is unique in the record, across all study components.
- Every `derived_from` points to an id that exists, in the same component or in another.
- A part comes from the right kind of part: a specimen from a biosample, an acquisition from a specimen, image data from an acquisition, a correlation from image data, an analysis step from image data or from an earlier step.
- The record has at least one biosample, which REMBI requires (a component may point to the biosample of another).
- Every `system_profile` is the id of an entry in `systems`, every system names the facility of the record, and the system ids are unique.
