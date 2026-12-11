"""Build check: the experiment-name pattern of the schema accepts and rejects the names the project plan says it should.

Run by build.sh: python site-extra/check_names.py linkml/adam_schema.json
The calendar (is 2026-02-30 a day?) is the validator's job (naming YAML, DateSpec); the pattern only checks the shape.
"""

import json
import re
import sys

GOOD = ["2026-01-01_epoxyd-embedding", "2026-11-04_smFISH-clearing-test", "2026-12-31_a"]
BAD = ["2026-11-04 smFISH test", "2026-13-04_x", "2026-00-10_x", "smFISH-clearing-test", "2026-11-04_a_b", "2026-11-04_été",
       "2026-11-04_", "2026-11-4_x", "2026-11-04_a b", "2026-11-04_a--b", "2026-11-04_-a", "2026-11-04_a?"]


def find_pattern(node):
    """The `pattern` of StudyComponent.experiment_id in the JSON Schema."""
    props = (node.get("$defs", {}).get("StudyComponent") or {}).get("properties", {})
    field = props.get("experiment_id", {})
    return field.get("pattern") or next((o["pattern"] for o in field.get("anyOf", []) if "pattern" in o), None)


def main(path):
    pattern = find_pattern(json.load(open(path)))
    if not pattern:
        raise SystemExit("check_names: no pattern on StudyComponent.experiment_id")
    wrong = [n for n in GOOD if not re.match(pattern, n)] + [n for n in BAD if re.match(pattern, n)]
    if wrong:
        raise SystemExit(f"check_names: the pattern gives the wrong answer for {wrong}")
    print(f"  experiment-name pattern: {len(GOOD)} good and {len(BAD)} bad names as expected")


if __name__ == "__main__":
    main(sys.argv[1])
