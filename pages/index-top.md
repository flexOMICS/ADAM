# ADAM

**Version @VERSION@** · [what changed](changelog.md)

ADAM (Automated Data And Metadata) is a way to describe imaging data completely and in the same way every time, so that it can be checked, found and reused. It is a metadata schema with a record for every study, built on community standards: REMBI for the record, OME and QUAREP-LiMi for the microscope, FBbi for the imaging methods. A record covers the whole life of a dataset: study, sample, acquisition, image data, analysis and packaging for deposit.

ADAM is made for imaging core facilities. The schema and everything generated from it is the same for every facility. What belongs to a facility is its own description: its microscopes, and where each value comes from in its own systems.

[Understand the record](how-a-record-is-built.md){ .md-button .md-button--primary } [Check a record](format.md){ .md-button } [Download](files.md){ .md-button }

| I want to | Go to |
| --- | --- |
| understand what a record contains and how it is built | [How a record is built](how-a-record-is-built.md) |
| know what has to be filled in | [Minimum reporting](minimum.md) |
| check my own file against the schema | [Files and how to check a record](format.md) |
| look up a class, a field or a value list | [Reference](reference.md) |
| download the schema, an example record or an example profile | [Downloads](files.md) |
| use ADAM at my facility | [Use ADAM at your facility](use-at-your-facility.md) |

## Why

- A dataset is only useful later if it says what was imaged, how, and on which system. That description is easiest to make at acquisition, and hardest to rebuild afterwards.
- Data leaving a facility should be as well annotated as possible, even once it is outside the facility's reach.
- A facility that records what it produces, and not only how much, can report on it and look after the data.

## What it brings

- **Imaging to analysis.** The same record every time. Pipelines find new data and read pixel size, channels and conditions without asking. Results link back to the raw data.
- **Papers.** The record holds what a Methods section needs: sample, preparation, instrument, settings, software.
- **Sharing and reuse.** Records follow REMBI, so deposition in the BioImage Archive only needs the licence, publications and the release date. Ontology terms, identifiers and checksums make data FAIR.
- **The facility.** Usage and quality figures for reports.

## How a record is built

A record describes one study. A study has one or more study components, and each holds the chain from biosample to analysis. The page [How a record is built](how-a-record-is-built.md) explains it with figures and six worked cases.

![A study component with its chain: biosample, specimen, image acquisition, image data, analysis](img/record-case-1-single-chain.svg)

## The microscopes

Each system of a facility has a structured description of its objectives, detectors, light sources and filter sets, following OME and QUAREP-LiMi: the system profile. A record carries a copy of the profile of the system it was made on, as it was at the acquisition, so that one file is complete and stays correct if the microscope is changed later. The example facility of this site shows what a profile looks like.

## How it fits together

- **Sources:** the facility's own systems for study, sample, protocol, booking, equipment and training, the image headers, and the folder and file names.
- **Validation:** a LinkML schema. The schema requires everything REMBI requires, so a record that passes the check is complete for the BioImage Archive. See [Minimum reporting](minimum.md).
- **Outputs:** BioImage Archive, Methods text.

The standards ADAM follows are on [Standards and resources](standards-and-resources.md).
