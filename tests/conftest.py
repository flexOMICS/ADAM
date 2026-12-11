"""The generators live in site-extra/, the schema fix-up in linkml/schemasheets/: make them importable."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for folder in ("site-extra", "linkml/schemasheets"):
    sys.path.insert(0, str(ROOT / folder))
