# Parts of the record

Which parts of the schema are in use and which are only defined. The classes of each part are in the [Reference](reference.md); the structure of a record is explained on [How a record is built](how-a-record-is-built.md).

## Modules

| Module | Status | What it holds |
| --- | --- | --- |
| [Microscope](#microscope) | **in use** | the instrument and its parts, once per system |
| [Study](#study) | defined | the research question, the people, the funding |
| [Sample](#sample) | defined | the organism and how the sample was prepared |
| [Acquisition](#acquisition) | defined | the settings and files of one dataset |
| [Analysis](#analysis) | defined | correlation, analysis and annotations |
| [Packaging](#packaging) | defined | how a record and its data are packaged for deposition |

A record (AdamRecord) brings the modules together. Its acquisition names the system it was made on, and the record carries a copy of that system's profile as it was at the acquisition (see [How a record is built](how-a-record-is-built.md)).

## Microscope

*In use.* Every system of the Photonic BioImaging facility has a page with its description and specifications, a spec
sheet (PDF), how to acknowledge it, a draft Materials & Methods and its profile (YAML). The profiles are not written
by hand: they come from the facility's inventory, are checked against this schema before they are published, and are
rebuilt every week.

- [The systems](systems/index.md): one page and spec sheet per system.
- [Standards](standards.md): how the profile relates to FBbi, OME and LiMi, and how much of LiMi it carries today.
- The classes of the profile are in the Reference, under *System profile*.

## Study

*Defined, not in use yet.* The study a dataset belongs to: title, description, people and their affiliations,
publications, funding. Filled by the researcher. [Diagram](diagrams/Study.md).

## Sample

*Defined, not in use yet.* The biological sample (organism, source, biosafety) and its preparation (antibodies,
labels, fixation). Filled by the researcher. Diagrams: [Biosample](diagrams/Biosample.md), [Specimen](diagrams/Specimen.md).

## Acquisition

*Defined, not in use yet.* How one dataset was acquired (channels, exposure, time lapse, physical size) and its
files (dimensions, formats, conversion). Part of it can be read from the image files. Diagrams:
[Image acquisition](diagrams/ImageAcquisition.md), [Image data](diagrams/ImageData.md).

## Analysis

*Defined, not in use yet.* Correlation between images, analysis methods and results, and annotations of a dataset.
Only when the study has them. Diagrams: [Correlation](diagrams/ImageCorrelation.md), [Analysis](diagrams/ImageAnalysis.md),
[Annotations](diagrams/Annotations.md).

## Packaging

*Defined, not in use yet.* The crate that packages a record with its data for deposition. [Diagram](diagrams/Crate.md).

## Vocabularies

The standards and resources behind the terms are on [Standards and resources](standards-and-resources.md).

- **Imaging methods** are FBbi terms (the Biological Imaging Methods ontology), each with its ID.
- **Equipment terms** use the values of OME 2016-06 (immersion, detector type, light source type, filter kind) and of the
  LiMi model (objective correction, contrast modulation, environment control).
- **Structure and requirements** follow REMBI 1.5: every field names its REMBI target and whether REMBI requires it.

Everything else is in the Reference: the [classes and fields](reference.md), the value lists and the [downloads](files.md). Source and how to change it: [github.com/flexOMICS/ADAM](https://github.com/flexOMICS/ADAM).
