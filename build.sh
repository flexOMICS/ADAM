#!/usr/bin/env bash
# TSV → LinkML schema → checks → website (public/). Run from anywhere: ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
SHEETS=linkml/schemasheets
SCHEMA=linkml/adam_schema.yaml

echo "1/5 TSV → $SCHEMA"
sheets2linkml "$SHEETS/adam_classes.tsv" "$SHEETS/adam_enums.tsv" --use-attributes \
  --base-schema-path "$SHEETS/adam_header.yaml" -o "$SCHEMA" 2> >(grep -v "Prefix adam not declared" >&2)
python "$SHEETS/finish_schema.py" "$SCHEMA" "$SHEETS/adam_header.yaml"

echo "2/5 check"
linkml-lint --ignore-warnings "$SCHEMA" > linkml-lint.txt || { cat linkml-lint.txt; exit 1; }
tail -1 linkml-lint.txt

echo "3/5 Python models (check that the schema compiles)"
gen-pydantic "$SCHEMA" > /dev/null
gen-json-schema "$SCHEMA" > linkml/adam_schema.json     # committed: other tools check profiles and records against it

echo "3b/5 check the facility and system profiles of the examples against the schema"
for f in examples/profiles/*/facility.yaml; do
  linkml-validate -s "$SCHEMA" -C FacilityProfile "$f" > /dev/null || { echo "✗ $f"; linkml-validate -s "$SCHEMA" -C FacilityProfile "$f"; exit 1; }
done
for f in examples/profiles/*/systems/*.yaml; do
  linkml-validate -s "$SCHEMA" -C SystemProfile "$f" > /dev/null || { echo "✗ $f"; linkml-validate -s "$SCHEMA" -C SystemProfile "$f"; exit 1; }
done

for f in examples/profiles/*/archive/*/*.yaml; do
  [ -e "$f" ] || continue          # the archive of older profile versions
  linkml-validate -s "$SCHEMA" -C SystemProfile "$f" > /dev/null || { echo "✗ $f"; linkml-validate -s "$SCHEMA" -C SystemProfile "$f"; exit 1; }
done

echo "3c/5 check the example records"
for f in examples/*.yaml; do
  linkml-validate -s "$SCHEMA" -C AdamRecord "$f" > /dev/null || { echo "✗ $f"; linkml-validate -s "$SCHEMA" -C AdamRecord "$f"; exit 1; }
done

echo "3d/5 check the references inside the example records (systems, facility)"
python site-extra/check_refs.py examples/*.yaml

echo "4/5 documentation, diagrams, downloads → docs/"
rm -rf docs && mkdir -p docs/downloads
gen-doc "$SCHEMA" -d docs --subfolder-type-separation --hierarchical-class-view > /dev/null
{ printf '# Schema reference\n\nEvery class, field and value list of the schema. Click a name for its details.\n\n'; sed '1{/^# /d;}' docs/index.md; } > docs/reference.md
cp pages/index-top.md docs/index.md                       # the landing page
for f in pages/*.md; do [ "$(basename "$f")" = index-top.md ] || cp "$f" docs/; done   # the hand-written pages
python site-extra/embed_cases.py docs/how-a-record-is-built.md examples     # the example records of the cases, from examples/
mkdir -p docs/img && cp pages/img/* docs/img/                  # the figures of the pages
VERSION=$(python -c 'import yaml; print(yaml.safe_load(open("linkml/schemasheets/adam_header.yaml"))["version"])')
for f in docs/files.md docs/index.md; do sed -i.bak "s/@VERSION@/$VERSION/g" "$f" && rm "$f.bak"; done       # the schema version on the Downloads page and the landing page
cp CHANGELOG.md docs/changelog.md                        # what changed between versions
HIDE=$'---\nhide: [navigation, toc]\n---\n'      # the diagrams get the full page width
mkdir -p docs/diagrams
{ printf '%s\n# Overview\n\nAll classes, names only. Each part of the record has its own diagram with the fields.\n\n' "$HIDE"
  gen-erdiagram "$SCHEMA" --exclude-attributes | sed "s/^erDiagram$/erDiagram\ndirection LR/"; } > docs/diagrams/index.md
for part in Study StudyComponent Biosample Specimen ImageAcquisition ImageData ImageCorrelation ImageAnalysis Annotations Crate; do
  { printf '%s\n# %s\n\n' "$HIDE" "$part"; gen-erdiagram "$SCHEMA" -c "$part" | sed "s/^erDiagram$/erDiagram\ndirection LR/"; } > "docs/diagrams/$part.md"
done
cp "$SCHEMA" docs/downloads/adam_schema.yaml
cp linkml/adam_schema.json docs/downloads/adam_schema.json
cp -R examples/profiles docs/downloads/profiles
cp -R examples docs/downloads/examples
python site-extra/system_pages.py examples/profiles docs      # one page per system of the example facility
python site-extra/spec_sheets.py examples/profiles docs "$(python -c 'import yaml; print(yaml.safe_load(open("linkml/schemasheets/adam_header.yaml"))["id"])')"   # one PDF per system
cp -R site-extra/stylesheets site-extra/javascripts docs/

echo "5/5 website → public/"
python site-extra/limi_page.py reference docs                            # Standards: FBbi, OME, LiMi
python site-extra/minimum_page.py linkml/schemasheets/adam_classes.tsv "$SCHEMA" reference/limi-model examples/profiles docs   # Minimum reporting (page + PDF)
python site-extra/check_names.py linkml/adam_schema.json                   # the experiment-name pattern against good and bad names
python site-extra/make_nav.py zensical.toml docs zensical.build.toml    # the left menu, in sections
zensical build --clean -f zensical.build.toml > /dev/null
echo "done: open public/index.html, or run: zensical serve"
