"""Validate every docs/data/<name>.json against <name>-schema.json and check that ids are unique."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

failed = False
for schema_path in sorted(Path("docs/data").glob("*-schema.json")):
    path = schema_path.with_name(schema_path.name.replace("-schema", ""))
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    problems = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft202012Validator(schema).iter_errors(data)]
    ids = [entry.get("id") for entry in data]
    problems += [f"duplicate id: {one}" for one in sorted({i for i in ids if ids.count(i) > 1}, key=str)]
    for problem in problems:
        print(f"{path}: {problem}")
    failed = failed or bool(problems)
    print(f"{path}: {len(data)} entries, {len(problems)} problems")
sys.exit(failed)
