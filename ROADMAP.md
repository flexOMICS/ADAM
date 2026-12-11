# Roadmap

What is planned for the schema and its tools. Nothing here is promised for a date. Raise a point in an issue.

**Schema**

- Ontology terms for the sample: organism, cell line and antibody first, with validated values and a way to keep the term lists.
- The LiMi Tier 1 attributes the system profile does not carry yet: stand type and origin, autofocus mechanism and algorithm, filter coating, light-path location.
- The fields still missing for MIFA (annotation of images for AI), and the question of which MITI items apply to spatial omics.
- A schema for spatial omics data (SpatialData, OME-Zarr).
- Split by imaging modality (light microscopy, electron microscopy, high-content screening), with a core and one file per modality.

**Tools**

- Export of a record to the BioImage Archive.
- Packaging of a dataset and its record as an RO-Crate.
- Extraction of the acquisition parameters from instrument files into a record.

**Other**

- An example that turns a few CSV tables of equipment into system profiles, for facilities with no database.
- A permanent schema address (w3id.org).
