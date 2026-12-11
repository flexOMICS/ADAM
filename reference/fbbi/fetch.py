"""The FBbi terms the schema uses, checked against the live ontology (OLS4) → fbbi_terms_used.csv.

    python reference/fbbi/fetch.py            from the repository root
Prints every term whose label differs from the schema's title or that is obsolete.
"""

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OLS = "https://www.ebi.ac.uk/ols4/api/ontologies/fbbi"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def main():
    schema = yaml.safe_load((ROOT / "linkml" / "adam_schema.yaml").read_text())
    info = get(OLS)
    rows, odd = [], []
    for value, v in schema["enums"]["ImagingMethodEnum"]["permissible_values"].items():
        curie, title = (v or {}).get("meaning"), (v or {}).get("title") or value
        found = get(f"{OLS}/terms?obo_id={urllib.parse.quote(curie)}").get("_embedded", {}).get("terms", [])
        t = found[0] if found else {}
        label = t.get("label", "")
        rows.append({"fbbi_id": curie, "label": label, "obsolete": t.get("is_obsolete", ""), "adam_value": value,
                     "adam_title": title, "iri": t.get("iri", ""),
                     "definition": ((t.get("description") or [""])[0])[:300].replace("\n", " ")})
        if not t or label.lower() != title.lower() or t.get("is_obsolete"):
            odd.append((curie, title, label or "NOT FOUND", t.get("is_obsolete")))
    with open(Path(__file__).with_name("fbbi_terms_used.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"FBbi version {info.get('config', {}).get('version')} loaded {info.get('loaded')}: {len(rows)} terms, {len(odd)} to look at")
    for o in odd:
        print("  ", o)


if __name__ == "__main__":
    main()
