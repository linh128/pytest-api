import json
from pathlib import Path

from jsonschema import validate

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"


def load_schema(filename):
    with open(SCHEMA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def assert_schema(data, filename):
    validate(instance=data, schema=load_schema(filename))