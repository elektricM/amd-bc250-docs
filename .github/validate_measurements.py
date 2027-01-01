"""Check the data files in docs/measurements against docs/measurements/schema.json, plus what a schema cannot say."""
import datetime
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

DATA = Path(__file__).resolve().parent.parent / "docs/measurements"
RANGES = (("fps_from", "fps_to"), ("watts_from", "watts_to"), ("score", "score_to"))
LOWS = ("low_01", "low_1", "low_5", "fps")  # each at most the next
# A row with none of these says nothing
VALUES = {
    "power": ("watts", "watts_from"),
    "ai": ("answer_tps", "prompt_tps", "seconds"),
}


def check(name, row):
    for low, high in RANGES:
        if high in row and not row.get(low, float("inf")) < row[high]:
            yield f"{low} must be there and below {high}"
    if "fps" in row and "fps_from" in row or "watts" in row and "watts_from" in row:
        yield "give one value or a range, not both"
    for low, high in (("fps_from", "fps_to"), ("watts_from", "watts_to")):
        if low in row and high not in row:
            yield f"{low} needs {high}"
    lows = [row[key] for key in LOWS if key in row]
    if lows != sorted(lows):
        yield "0.1% low, 1% low, 5% low and average must go up in this order"
    if row["date"] > datetime.date.today().isoformat():
        yield "the date is in the future"
    if name in VALUES and not any(key in row for key in VALUES[name]):
        yield "no value in it"
    if row.get("status") in ("fix", "broken") and not (row.get("fix") or row.get("note")):
        yield "say what the fix is, or why it does not run"


def main():
    schema = json.loads((DATA / "schema.json").read_text(encoding="utf-8"))
    failed = False
    for path in sorted(DATA.glob("*.json")):
        if path.name == "schema.json":
            continue
        rows = json.loads(path.read_text(encoding="utf-8"))
        validator = Draft202012Validator({"type": "array", "items": {"$ref": f"#/$defs/{path.stem}"}, "$defs": schema["$defs"]})
        errors = [(list(e.path), e.message) for e in validator.iter_errors(rows)]
        if not errors:
            errors = [([place], text) for place, row in enumerate(rows) for text in check(path.stem, row)]
            seen = set()
            for place, row in enumerate(rows):
                key = json.dumps(row, sort_keys=True)
                if key in seen:
                    errors.append(([place], "the same entry is there twice"))
                seen.add(key)
        for where, text in errors:
            row = rows[where[0]] if where else {}
            print(f"{path.name}: entry {where[0] + 1 if where else '-'} ({row.get('game') or row.get('test') or row.get('model') or row.get('load')}) {'/'.join(map(str, where[1:]))} {text}")
        failed |= bool(errors)
        print(f"{path.name}: {len(rows)} entries, {len(errors)} errors")
    sys.exit(failed)


main()
