"""Independent syntax, JSON Schema, and reference-based semantic checks."""

import json
from pathlib import Path
from typing import Any

import jsonschema

from src.contracts import TestCase, ValidationResult


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SCHEMA_PATH = DATA_DIR / "product_schema.json"


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant {value!r} is not allowed.")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key {key!r} is not allowed.")
        result[key] = value
    return result


def _load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open(encoding="utf-8") as schema_file:
        schema = json.load(schema_file)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _semantic_score(instance: Any, case: TestCase, errors: list[str]) -> float | None:
    """Score only reference fields explicitly supplied by the benchmark case."""
    expected = case.expected
    if not isinstance(expected, dict):
        errors.append("Semantic evaluation unavailable: expected result is not an object.")
        return None

    selected_fields = case.context.get("semantic_fields")
    if selected_fields is None:
        selected_fields = list(expected)
    if not isinstance(selected_fields, list) or any(not isinstance(key, str) for key in selected_fields):
        errors.append("Semantic evaluation unavailable: context.semantic_fields must be a list of field names.")
        return None
    if not selected_fields:
        return None

    if not isinstance(instance, dict):
        errors.append("Semantic mismatch: generated JSON is not an object.")
        return 0.0

    matches = 0
    for key in selected_fields:
        if key not in expected:
            errors.append(f"Semantic reference error: expected field {key!r} is missing.")
            continue
        if key in instance and type(instance[key]) is type(expected[key]) and instance[key] == expected[key]:
            matches += 1
        else:
            errors.append(f"Semantic mismatch for field {key!r}.")
    return matches / len(selected_fields)


def validate(output: str, case: TestCase) -> ValidationResult:
    """Validate raw output without repairing it; return the shared result contract.

    ``syntax_valid`` reports whether JSON parsing succeeded. ``constraints_valid``
    reports JSON Schema conformance. Semantic agreement is a separate 0..1 score.
    """
    if not isinstance(output, str) or not output.strip():
        return ValidationResult(False, False, None, ["Output is empty or is not a string."])

    try:
        instance = json.loads(
            output,
            parse_constant=_reject_constant,
            object_pairs_hook=_unique_object,
        )
    except json.JSONDecodeError as exc:
        return ValidationResult(
            False,
            False,
            None,
            [f"Malformed or truncated JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."],
        )
    except ValueError as exc:
        return ValidationResult(False, False, None, [f"Invalid JSON content: {exc}"])

    errors: list[str] = []
    try:
        schema = _load_schema()
        schema_errors = sorted(
            jsonschema.Draft202012Validator(schema).iter_errors(instance),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
        for error in schema_errors:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            errors.append(f"Schema violation at {path}: {error.message}")
        constraints_valid: bool | None = not schema_errors
    except (OSError, json.JSONDecodeError, jsonschema.SchemaError) as exc:
        return ValidationResult(True, False, None, [f"Validator configuration error: {exc}"])

    semantic_score = _semantic_score(instance, case, errors)
    return ValidationResult(True, constraints_valid, semantic_score, errors)
