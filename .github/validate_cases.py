"""Validate docs/community/cases-data.json against cases-schema.json and check ids are unique."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

data = json.load(open("docs/community/cases-data.json"))
schema = json.load(open("docs/community/cases-schema.json"))

errors = sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path))
for e in errors:
    print("schema:", "/".join(map(str, e.path)), e.message)

ids = [c.get("id") for c in data]
dupes = sorted({i for i in ids if ids.count(i) > 1})
for i in dupes:
    print("duplicate id:", i)

sys.path.insert(0, "hooks")
from cases import copy_of, pictures_of  # noqa: E402

for c in data:
    if c.get("thumbnail") in pictures_of(c) and not copy_of(c, c["thumbnail"]):
        print("note: picture not copied yet, run .github/fetch_case_pictures.py:", c.get("id"))

if errors or dupes:
    sys.exit(1)
print(f"OK: {len(data)} cases valid, ids unique")
