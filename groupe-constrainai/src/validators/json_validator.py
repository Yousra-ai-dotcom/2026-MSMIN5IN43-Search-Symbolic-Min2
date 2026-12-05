"""Operational JSON validation and post-generation reference evaluation."""

import json
import math
from decimal import Decimal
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


def _non_finite_path(value: Any, path: str = "$") -> str | None:
    if isinstance(value, float) and not math.isfinite(value):
        return path
    if isinstance(value, dict):
        for key, item in value.items():
            invalid = _non_finite_path(item, f"{path}.{key}")
            if invalid:
                return invalid
    elif isinstance(value, list):
        for index, item in enumerate(value):
            invalid = _non_finite_path(item, f"{path}[{index}]")
            if invalid:
                return invalid
    return None


def _parse(output: str) -> tuple[Any | None, str | None]:
    if not isinstance(output, str) or not output.strip():
        return None, "Output is empty or is not a string."
    try:
        value = json.loads(
            output,
            parse_constant=_reject_constant,
            object_pairs_hook=_unique_object,
        )
    except json.JSONDecodeError as exc:
        return None, f"Malformed or truncated JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."
    except ValueError as exc:
        return None, f"Invalid JSON content: {exc}"
    non_finite = _non_finite_path(value)
    if non_finite:
        return value, f"Non-finite numeric value at {non_finite}."
    return value, None


def validate(output: str, case: TestCase) -> ValidationResult:
    """Check syntax and schema only; never read benchmark references.

    This function is safe to pass directly to ``GenerationEngine``. In
    particular, its errors do not contain or derive from ``case.expected``.
    """
    instance, parse_error = _parse(output)
    if parse_error and instance is None:
        return ValidationResult(False, False, None, [parse_error])
    if parse_error:
        return ValidationResult(True, False, None, [parse_error])

    try:
        schema = _load_schema()
        schema_errors = sorted(
            jsonschema.Draft202012Validator(schema).iter_errors(instance),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
    except (OSError, json.JSONDecodeError, jsonschema.SchemaError) as exc:
        return ValidationResult(True, False, None, [f"Validator configuration error: {exc}"])

    errors = []
    for error in schema_errors:
        path = ".".join(str(part) for part in error.absolute_path) or "$"
        errors.append(f"Schema violation at {path}: {error.message}")
    return ValidationResult(True, not schema_errors, None, errors)


def _same_value(field: str, actual: Any, expected: Any) -> bool:
    """Compare schema values, treating JSON numbers and port order carefully."""
    if field == "ports" and isinstance(actual, list) and isinstance(expected, list):
        return sorted(actual) == sorted(expected)
    numeric_types = (int, float)
    actual_number = isinstance(actual, numeric_types) and not isinstance(actual, bool)
    expected_number = isinstance(expected, numeric_types) and not isinstance(expected, bool)
    if actual_number and expected_number:
        return Decimal(str(actual)) == Decimal(str(expected))
    return type(actual) is type(expected) and actual == expected


def evaluate(output: str, case: TestCase) -> tuple[ValidationResult, dict[str, Any]]:
    """Score a completed output against the case reference after generation.

    The returned operational validity is unchanged. Reference-derived details
    are kept in the separate metrics dictionary, never in retry feedback.
    """
    operational = validate(output, case)
    metrics: dict[str, Any] = {
        "status": "invalid_output",
        "semantic_score": None,
        "exact_match": None,
        "matched_fields": 0,
        "field_count": None,
        "mismatched_fields": [],
        "evaluation_errors": [],
    }
    if not operational.valid:
        metrics["mismatched_fields"] = ["$"]
        metrics["semantic_score"] = 0.0
        return operational, metrics

    expected = case.expected
    try:
        if not isinstance(expected, dict):
            raise ValueError("Expected result must be an object.")
        schema = _load_schema()
        fields = schema["required"]
        if set(expected) != set(fields):
            raise ValueError("Expected result must contain exactly the ten schema fields.")
        instance, parse_error = _parse(output)
        if parse_error or not isinstance(instance, dict):
            raise ValueError(parse_error or "Generated JSON must be an object.")
    except (OSError, json.JSONDecodeError, jsonschema.SchemaError, KeyError, TypeError, ValueError) as exc:
        metrics.update(status="evaluation_error", evaluation_errors=[str(exc)])
        return operational, metrics

    mismatches = [
        field for field in fields
        if not _same_value(field, instance[field], expected[field])
    ]
    matched = len(fields) - len(mismatches)
    score = matched / len(fields)
    metrics.update(
        status="evaluated",
        semantic_score=score,
        exact_match=not mismatches,
        matched_fields=matched,
        field_count=len(fields),
        mismatched_fields=mismatches,
    )
    # This score is attached only after generation; M4's validate() callback
    # always returns semantic_score=None.
    return ValidationResult(
        operational.syntax_valid,
        operational.constraints_valid,
        score,
        operational.errors,
    ), metrics
