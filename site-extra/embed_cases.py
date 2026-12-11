"""Puts the example records into the page "How a record is built".

    python site-extra/embed_cases.py docs/how-a-record-is-built.md examples

Each line `<!-- case: case-1-single-chain.yaml -->` in the page becomes a closed, collapsible block with the whole record
from that file in examples/. The file is the one that the build validates, so the page cannot differ from it. The copies
of the facility and system profiles at the end are left out here (they are long) and shown as a comment.
"""

import re
import sys
from pathlib import Path

CUT = "# A copy of the facility profile"
MARK = re.compile(r"^<!-- case: (\S+) -->$", re.M)


def block(name, text, number):
    """Pure: the collapsible block of an example record."""
    body = text.split(CUT)[0].rstrip("\n")
    body += ("\n\n# ... then a copy of the facility profile and of the profile of each microscope used (`facility`\n"
             "# and `systems`, as at the end of the minimum record in the downloads)")
    lines = "\n".join(("    " + line) if line else "" for line in body.split("\n"))
    return (f'??? example "Show the full record of case {number}"\n\n'
            f"    The whole record, as in the file `{name}` of the [downloads](downloads/examples/{name}), "
            "which the build checks against the schema.\n\n"
            f"    ```yaml\n{lines}\n    ```\n")


def embed(page, examples):
    """Pure: the page with every marker replaced; examples is {file name: text}."""
    count = 0

    def one(m):
        nonlocal count
        count += 1
        return block(m.group(1), examples[m.group(1)], count)
    return MARK.sub(one, page)


def main(page, folder):
    files = {p.name: p.read_text() for p in Path(folder).glob("case-*.yaml")}
    p = Path(page)
    p.write_text(embed(p.read_text(), files))


if __name__ == "__main__":
    main(*sys.argv[1:3])
