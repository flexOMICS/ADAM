# CLAUDE.md: ADAM (the definition)

For anyone, human or AI, who works on this repository. It holds the ADAM schema, its example records, a made-up example
facility and the tools that check records and build the website. It describes no real facility. Read `README.md` first.

## Rules

- **The two TSV files are the source** (`linkml/schemasheets/adam_classes.tsv`, `adam_enums.tsv`), with `adam_header.yaml`
  for the name, id and version. Do not edit `linkml/adam_schema.yaml` or `.json`; run `./build.sh` and commit them.
- **Run `./build.sh` and `pytest -q` before every commit.** The CI fails when the generated schema files are not committed.
- **A field that REMBI requires must be required** here too (the build checks it).
- **Names are decided together.** Do not rename a field, a class or a file on your own: other programs read the schema.
  A breaking change is marked in `CHANGELOG.md`, and raises the minor version before 1.0.
- **Nothing in this repository refers to one facility.** No real names, institutions, people, e-mail addresses, paths or
  internal systems. Examples use the made-up facility in `examples/profiles/`. A facility's own profiles, pages and tools
  live in its own repository.
- **Do not state what you have not checked.** Check REMBI, OME, LiMi or the schema before you write what they require.
- **Plain, short writing** in the pages, for readers who are not programmers; explain a term the first time it appears.
- **Documents are markdown.** One master per piece of content.
- No secrets, and no data files, in the repository.

## Build

```bash
python3.12 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
./build.sh     # TSV → schema → checks → website in public/
pytest -q
zensical serve
```

## Change the schema

Edit the TSV, run the build, update `CHANGELOG.md` (mark breaking changes), raise `version` in `adam_header.yaml` for a
release, commit the TSV and the regenerated schema files. A release is a git tag `vX.Y.Z`.

## Where things are

See the tables in `README.md`. Generators and checks are in `site-extra/` (system pages, spec sheets, Minimum reporting
page, the Standards page, the menu, `check_refs.py`, `check_names.py`, `attach_profiles.py`, `adam_record.py`). The pages
are in `pages/`. The pinned standards are in `reference/`; the LiMi mapping there says which LiMi attributes the system
profile carries.
