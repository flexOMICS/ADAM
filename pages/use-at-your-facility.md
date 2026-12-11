# Use ADAM at your facility

ADAM is the same for every facility. What belongs to your facility is its description (the facility profile and one system profile per microscope) and the records of your studies. This page says how to set that up. The example facility on this site, `examples/profiles/example-facility`, is a made-up facility that shows the layout.

## 1. Keep your own repository, and use a release of this one

Do not copy the schema into your repository and edit it. Use a numbered release (a git tag such as `v0.9.0`) and say which one you use, so that a schema change never surprises you. For example, your build can start with:

```bash
git clone --depth 1 --branch v0.9.0 https://github.com/flexOMICS/ADAM.git adam-definition
```

and then run the tools from `adam-definition/`, on your own profiles. What changed between releases is in the [change log](changelog.md); a change that can break your files is marked **breaking**. If you need a field that is not in the schema, ask for it in the ADAM repository instead of adding it on your side, so that every facility has the same fields.

## 2. Describe your facility and your systems

In your repository, one folder per facility:

```
profiles/<facility>/facility.yaml                          name, institution, contact, acknowledgement
profiles/<facility>/systems/<system>.yaml                  one file per microscope
profiles/<facility>/archive/<system>/<valid_from>.yaml     older versions of a system, one file per version
```

Copy the files of the [example facility](downloads/examples/profiles/example-facility/facility.yaml) and change them. Each system profile has a `valid_from` date. When a microscope changes, keep the old file in `archive/` under its `valid_from`, so that a record can carry the description that was valid on the day of its acquisition.

Where the descriptions come from is your choice. You can write the files by hand. You can also generate them from the equipment records you already have. We keep ours in a SeaTable database and generate the files from it every week. That generator is specific to our database and is not part of ADAM. What ADAM defines is the file, not how you make it.

Check your profiles against the schema:

```bash
linkml-validate -s linkml/adam_schema.yaml -C FacilityProfile profiles/<facility>/facility.yaml
linkml-validate -s linkml/adam_schema.yaml -C SystemProfile profiles/<facility>/systems/<system>.yaml
```

## 3. Make the pages and the spec sheets

The generators read your profiles folder and write markdown pages and PDFs into a folder that your website then publishes (see `build.sh` of this repository for the order and the arguments):

| Tool | Makes |
| --- | --- |
| `site-extra/system_pages.py <profiles> <docs>` | one page per system: description, the acknowledgement to copy, a draft Materials & Methods paragraph, the instrument details, the profile download |
| `site-extra/spec_sheets.py <profiles> <docs> <site id>` | one spec sheet (PDF) per system |
| `site-extra/minimum_page.py ...` | the Minimum reporting page and its PDF checklist |

To put your logo and colour on the PDFs, set `ADAM_LOGO` and `ADAM_ACCENT` (see the README). `ADAM_BOOKING_LABEL` names the booking-system identifier, for example `PPMS system`.

## 4. Write and check records

A record is one file per study. At the end it carries a copy of the facility profile and of the profile of each system it used, as it was at the acquisition. Each acquisition names its system with `system_profile`. You do not type the copy:

```bash
python site-extra/attach_profiles.py record.yaml --facility <facility> --profiles profiles
linkml-validate -s linkml/adam_schema.yaml -C AdamRecord record.yaml
python site-extra/check_refs.py record.yaml
```

The first command appends the facility and the systems, taking for each system the version valid on the acquisition date. The second checks the record against the schema, and the third checks the references between its parts. A record with `status: draft` is checked less strictly while it is being written: see [Files and how to check a record](format.md).

`site-extra/adam_record.py` adds analysis steps to a record and checks it; its first lines say how to use it.
