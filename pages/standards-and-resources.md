# Standards and resources

ADAM does not invent a vocabulary. Each part of the schema follows a published standard, and each standard has a different job.

| Standard | What it covers | What we take from it | Pinned in the repository |
| --- | --- | --- | --- |
| **REMBI 1.5** | What to report about an imaging dataset so others can understand and reuse it: study, sample, acquisition, image data, analysis | The structure of the record. Each field names its REMBI element in the schema, and we mark which ones REMBI requires. | the REMBI columns of `linkml/schemasheets/adam_classes.tsv` |
| **OME model (2016-06)** | How a microscope and an image are described in a file | The allowed values for objective immersion, detector type, light source type and filter type. | `reference/ome/` |
| **QUAREP-LiMi** | How detailed a hardware description should be, in three tiers, with a flag for what belongs in Materials & Methods | The list of hardware attributes. The profile carries 40 of the 62 tier-1 attributes. The [Standards page](standards.md) shows each one. | `reference/limi-model/` (its `SOURCE.md` names the version) |
| **FBbi** | An ontology of imaging methods, with an ID per method | The imaging-method list (38 methods), each with its FBbi ID. | `reference/fbbi/` |
| **MIFA** | What to report about annotated image datasets for AI: study, images, annotations, versions; formats and credit | The annotation module (`Annotations`, `Annotator`) follows it; four fields are still missing | |
| **MITI** | What to report about highly multiplexed tissue images (antibody-based) | The idea of data levels; the antibody tables do not apply to our RNA experiments | |
| **SpatialData** | A Zarr-based format for spatial omics (images, labels, points, shapes, tables, coordinate systems) | A format planned for spatial transcriptomics | |
| **BioImage Archive** | Where records are deposited, and the home of REMBI | The target of the export (not built yet). | |

## Where the values come from

The system description is written once, in the facility's equipment records, and turned into a system
profile. Other facts come from the booking system (who booked, when), the electronic lab notebook (study and sample), the image headers and the folder
name. The schema defines every field; which source fills it is the facility's choice.

## Where the system description fits with REMBI

REMBI asks for the imaging method, and for the instrument and the acquisition parameters as free text. It has no
model of a microscope's parts. The system profile is our addition, built on OME and LiMi. A record names it with
`system_profile` and carries a copy of it, and the profile supplies the text for REMBI's two free-text fields. None of the profile's fields has
a REMBI element of its own.

## Resources for the microscope and the acquisition

| Resource | What ADAM uses it for |
| --- | --- |
| **OME data model** | The names for hardware and settings (objective, numerical aperture, detector, light source, channel). The values for immersion, detector type, light source type and filter kind are those of OME 2016-06. Bio-Formats reads them from the image files. |
| **LiMi model** (formerly 4DN-BINA-OME, NBO-Q) | The tiered description of the hardware. **Tier 1, the minimum information for a full documentation, is the level ADAM aims for**: the system profile carries 40 of the 62 Tier 1 attributes of the LiMi classes it relates to. The [Standards page](standards.md) lists the rest. |
| **FBbi imaging methods** | The imaging method of an acquisition. The schema lists the 38 methods in use, each with its FBbi ID ([ImagingMethodEnum](enums/ImagingMethodEnum.md)). |
| **FBbi visualisation methods** | The labels of a specimen channel (fluorophores, dyes). `SpecimenChannel.visualisation_method` takes the name, and `visualisation_method_term_accession` the FBbi term. |
| **Micro-Meta App** | A tool to document a microscope's hardware once, following the LiMi model. A facility can keep the description in its own equipment records instead and publish it as a system profile. |

The facility list of objectives, detectors, light sources, filters and other parts is kept by the facility, named as in OME, and published as system profiles (see the example facility).

## Analysis

| Resource | Use |
| --- | --- |
| **EDAM-Bioimaging** | Terms for analysis operations (segmentation, tracking, deconvolution), data types and formats. Still in alpha. |
| **BIII** (bio-image informatics index) | A catalogue of tools and workflows, tagged with EDAM-Bioimaging terms. |
| **CMPO** | Phenotype terms for screening results. |

Possible use: tag each analysis step in `image_analysis.method` with an EDAM operation, and the software with its BIII entry. This is not done yet.

## Quality control

Quick reference for metric names. The definitions and thresholds are in the quality control document of the platform. A record can state the last valid measurement before the acquisition (`instrument_qc`).

| Metric | Source |
| --- | --- |
| Resolution (PSF FWHM x, y, z) | MetroloJ_QC, QUAREP-LiMi |
| Field illumination flatness | MetroloJ_QC |
| Chromatic aberration (co-registration) | MetroloJ_QC |
| Illumination power stability | MetroloJ_QC, QUAREP-LiMi |
| Stage drift, positioning repeatability | MetroloJ_QC |
| Camera noise | MetroloJ_QC |
| Data QC: intensity statistics, outliers, flags | PixelPatrol |

## Lookup tools

- **EMBL-EBI Ontology Lookup Service (OLS):** search for terms. The BioImage Archive's form uses it.
- **BioPortal:** ontologies that are not in OLS, such as EDAM-Bioimaging.
- **Bioregistry:** prefixes and ID patterns.

## Sources

- Hammer *et al.*, Towards community-driven metadata standards for light microscopy: tiered specifications extending the OME model, Nature Methods 2021 ([preprint](https://www.biorxiv.org/content/10.1101/2021.04.25.441198v3.full.pdf))
- [Microscopy metadata specifications](https://www.umassmed.edu/strambiolab/resources/metadata-standards/microscopy-metadata-specifications/) (4DN-BINA-OME, UMass)
- [FBbi on OBO Foundry](https://obofoundry.org/ontology/fbbi)
- [EDAM-Bioimaging on BioPortal](https://bioportal.bioontology.org/ontologies/EDAM-BIOIMAGING)
- [CMPO](https://www.ebi.ac.uk/cmpo/about.html)
- Faklaris *et al.*, Quality assessment in light microscopy, J Cell Biol 2022 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/36173380/))
- [LinkML enumerations](https://linkml.io/linkml/schemas/enums.html) and [linkml-term-validator](https://github.com/linkml/linkml-term-validator)
- [REMBI model reference](https://www.ebi.ac.uk/bioimage-archive/rembi-model-reference/)
