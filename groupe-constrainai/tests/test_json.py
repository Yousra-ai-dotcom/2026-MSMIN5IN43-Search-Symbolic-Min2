"""Deterministic tests for the JSON task and its independent validator."""

import json

import pytest

from src.contracts import TaskType, TestCase as CaseContract
from src.tasks.json_task import build_prompt, get_schema
from src.validators import json_validator


@pytest.fixture
def case():
    return CaseContract(
        case_id="unit-1",
        task=TaskType.JSON,
        prompt="A laptop with 16 GB RAM costing 799 euros.",
        expected={"category": "laptop", "ram_gb": 16, "price": 799},
    )


@pytest.fixture
def valid_product():
    return {
        "id": None,
        "name": "Example laptop",
        "category": "laptop",
        "price": 799,
        "ram_gb": 16,
        "storage_gb": None,
        "ports": None,
        "screen_inches": None,
        "connection": None,
        "stock": None,
    }


def encoded(instance):
    return json.dumps(instance)


def test_valid_json_and_semantics(case, valid_product):
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid is True
    assert result.constraints_valid is True
    assert result.semantic_score == 1.0
    assert result.valid is True
    assert result.errors == []


@pytest.mark.parametrize("output", ["{bad json}", '{"name":', "{\"name\": \"x\",}"])
def test_malformed_or_truncated_json(case, output):
    result = json_validator.validate(output, case)
    assert result.syntax_valid is False
    assert result.constraints_valid is False
    assert result.semantic_score is None
    assert result.errors


@pytest.mark.parametrize("output", ['{"price": NaN}', '{"price": Infinity}', '{"x": 1, "x": 2}'])
def test_nonstandard_or_ambiguous_json_rejected(case, output):
    result = json_validator.validate(output, case)
    assert result.syntax_valid is False
    assert result.constraints_valid is False
    assert result.errors


def test_missing_required_property(case, valid_product):
    del valid_product["category"]
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid is True
    assert result.constraints_valid is False
    assert any("required" in error for error in result.errors)


def test_incorrect_type(case, valid_product):
    valid_product["ram_gb"] = "sixteen"
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is False
    assert any("ram_gb" in error for error in result.errors)


@pytest.mark.parametrize("value", ["desktop", "", 42])
def test_invalid_category(case, valid_product, value):
    valid_product["category"] = value
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


@pytest.mark.parametrize("price", [-0.01, 100000.01])
def test_price_outside_bounds(case, valid_product, price):
    valid_product["price"] = price
    assert json_validator.validate(encoded(valid_product), case).constraints_valid is False


def test_additional_property_rejected(case, valid_product):
    valid_product["brand"] = "Unlisted"
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is False
    assert any("Additional properties" in error for error in result.errors)


@pytest.mark.parametrize("output", ["", "  \n"])
def test_empty_output(case, output):
    result = json_validator.validate(output, case)
    assert not result.syntax_valid
    assert not result.constraints_valid
    assert "empty" in result.errors[0].lower()


def test_semantically_wrong_but_schema_valid(case, valid_product):
    valid_product["ram_gb"] = 8
    valid_product["price"] = 1200
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid and result.constraints_valid
    assert result.semantic_score == pytest.approx(1 / 3)
    assert any("Semantic mismatch" in error for error in result.errors)


def test_inclusive_numeric_boundaries(case, valid_product):
    valid_product.update(price=0, ram_gb=1, storage_gb=1, stock=0)
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is True


def test_optional_or_inapplicable_facts_use_null(case, valid_product):
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is True


def test_semantic_score_is_none_when_no_reference_fields(case, valid_product):
    case.expected = {}
    result = json_validator.validate(encoded(valid_product), case)
    assert result.constraints_valid is True
    assert result.semantic_score is None


def test_invalid_validator_schema_is_reported(monkeypatch, tmp_path, case, valid_product):
    bad_schema = tmp_path / "schema.json"
    bad_schema.write_text('{"type":"unknown-type"}', encoding="utf-8")
    monkeypatch.setattr(json_validator, "SCHEMA_PATH", bad_schema)
    result = json_validator.validate(encoded(valid_product), case)
    assert result.syntax_valid is True
    assert result.constraints_valid is False
    assert result.errors[0].startswith("Validator configuration error:")


def test_prompt_includes_schema_and_does_not_leak_expected(case):
    case.expected = {"private_reference_marker": "SHOULD_NOT_APPEAR"}
    prompt = build_prompt(case)
    assert '"category"' in prompt
    assert case.prompt in prompt
    assert "SHOULD_NOT_APPEAR" not in prompt


def test_schema_and_cases_have_stable_shapes():
    assert get_schema()["additionalProperties"] is False
    with open("data/json_cases.json", encoding="utf-8") as cases_file:
        cases = json.load(cases_file)
    assert len(cases) == 30
    assert len({item["case_id"] for item in cases}) == len(cases)
    assert all(item["task"] == "json" and isinstance(item["expected"], dict) for item in cases)
