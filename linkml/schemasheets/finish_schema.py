"""After sheets2linkml: take id, name, prefixes, … from adam_header.yaml and drop the
from_schema entries schemasheets writes into every element (its id is not a URI).

    python schemasheets/finish_schema.py adam_schema_from_sheets.yaml schemasheets/adam_header.yaml
"""

import sys

import yaml


def drop_from_schema(node):
    if isinstance(node, dict):
        node.pop("from_schema", None)
        for value in node.values():
            drop_from_schema(value)
    elif isinstance(node, list):
        for value in node:
            drop_from_schema(value)


def require_one(schema):
    """A required list needs at least one entry: `authors: []` must not pass as 'has authors'."""
    for cls in (schema.get("classes") or {}).values():
        for slot in (cls.get("attributes") or {}).values():
            if slot.get("required") and slot.get("multivalued"):
                slot["minimum_cardinality"] = 1


def main(schema_path, header_path):
    schema = yaml.safe_load(open(schema_path, encoding="utf-8"))
    header = yaml.safe_load(open(header_path, encoding="utf-8"))
    drop_from_schema(schema)
    require_one(schema)
    body = {k: v for k, v in schema.items() if k not in header}
    with open(schema_path, "w", encoding="utf-8") as f:
        yaml.safe_dump({**header, **body}, f, sort_keys=False, allow_unicode=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
