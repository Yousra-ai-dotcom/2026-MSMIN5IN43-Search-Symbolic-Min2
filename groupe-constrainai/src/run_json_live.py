"""Run JSON smoke/full experiments through the shared local llama.cpp engine.

Reference answers are removed from every GenerationEngine TestCase and only
loaded by evaluate() after all generations in a suite have finished.
"""

import argparse
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
import time
from urllib.parse import urlsplit

import requests

from src.contracts import GenerationMethod, TaskType, TestCase
from src.llm import LLMClient, LLMConfig
from src.methods import GenerationEngine
from src.tasks.json_task import PROMPT_VERSION, build_prompt, get_schema, load_grammar
from src.validators.json_validator import evaluate, validate


ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "data" / "json_cases.json"
RESULTS_DIR = ROOT / "results"
SMOKE_CASE_IDS = tuple(f"json-{index:02d}" for index in range(1, 7))
METHODS = tuple(GenerationMethod)
EXPECTED_MODEL = "qwen2.5-1.5b-instruct"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_cases() -> list[TestCase]:
    rows = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    return [
        TestCase(
            case_id=row["case_id"], task=TaskType.JSON,
            prompt=row["prompt"], expected=row["expected"],
            context=row.get("context", {}),
        )
        for row in rows
    ]


def generation_view(case: TestCase) -> TestCase:
    """Create the generation-only case, stripping references and context."""
    return replace(case, expected=None, context={})


def preflight(config: LLMConfig) -> dict:
    """Verify the expected local server/model without persisting credentials."""
    address = urlsplit(config.base_url)
    if (address.scheme != "http" or address.hostname not in {"127.0.0.1", "localhost"}
            or address.port != 8080 or address.username or address.password
            or address.path.rstrip("/") != "/v1" or address.query or address.fragment):
        raise RuntimeError("JSON experiments require the configured local llama.cpp server on port 8080.")
    origin = f"{address.scheme}://{address.netloc}"
    headers = {"Authorization": f"Bearer {config.api_key}"} if config.api_key else {}
    try:
        health = requests.get(origin + "/health", headers=headers, timeout=5)
        health.raise_for_status()
        models_response = requests.get(origin + "/v1/models", headers=headers, timeout=5)
        models_response.raise_for_status()
        props_response = requests.get(origin + "/props", headers=headers, timeout=5)
        props_response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError("Local llama.cpp preflight failed; no experiment was started.") from exc

    models = models_response.json().get("data", [])
    model_ids = [item.get("id") for item in models]
    props = props_response.json()
    model_filename = Path(props.get("model_path", "")).name
    if config.model != EXPECTED_MODEL or EXPECTED_MODEL not in model_ids:
        raise RuntimeError("The local server is not advertising the expected Qwen2.5-1.5B model.")
    if "q4_k_m" not in model_filename.lower():
        raise RuntimeError("The local server model path does not confirm Q4_K_M quantization.")
    return {
        "health": health.json(), "model_ids": model_ids,
        "model_filename": model_filename,
        "model_alias": props.get("model_alias"),
        "build_info": props.get("build_info"),
        "total_slots": props.get("total_slots"),
        "server_defaults": props.get("default_generation_settings"),
    }


class RecordingClient:
    """Record actual outputs and request fingerprints without changing calls."""
    def __init__(self, client: LLMClient):
        self.client = client
        self.attempts: list[dict] = []

    def generate(self, prompt: str, **kwargs):
        result = self.client.generate(prompt, **kwargs)
        grammar = kwargs.get("grammar")
        schema = kwargs.get("json_schema")
        self.attempts.append({
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "json_schema_sha256": hashlib.sha256(
                json.dumps(schema, sort_keys=True).encode("utf-8")
            ).hexdigest() if schema is not None else None,
            "grammar_sha256": hashlib.sha256(grammar.encode("utf-8")).hexdigest() if grammar else None,
            "generation": asdict(result),
        })
        return result


def complete_sum(values: list[int | None]) -> int | None:
    return None if any(value is None for value in values) else sum(values)


def summarize(rows: list[dict]) -> dict:
    result = {}
    for method in METHODS:
        subset = [row for row in rows if row["method"] == method.value]
        count = len(subset)
        scores = [row["semantic_score"] for row in subset if row["semantic_score"] is not None]
        result[method.value] = {
            "runs": count,
            "syntax_valid": sum(row["operational"]["syntax_valid"] for row in subset),
            "syntax_valid_rate": (sum(row["operational"]["syntax_valid"] for row in subset) / count) if count else None,
            "schema_valid": sum(row["operational"]["constraints_valid"] is True for row in subset),
            "schema_valid_rate": (sum(row["operational"]["constraints_valid"] is True for row in subset) / count) if count else None,
            "operational_valid": sum(row["operational_valid"] for row in subset),
            "operational_valid_rate": (sum(row["operational_valid"] for row in subset) / count) if count else None,
            "semantic_score_mean": statistics.mean(scores) if scores else None,
            "scored_runs": len(scores),
            "fully_correct": sum(row["exact_match"] is True for row in subset),
            "fully_correct_rate": (sum(row["exact_match"] is True for row in subset) / count) if count else None,
            "mean_latency_ms": statistics.mean(row["engine_wall_ms"] for row in subset) if subset else None,
            "prompt_tokens": complete_sum([row["generation"]["prompt_tokens"] for row in subset]),
            "completion_tokens": complete_sum([row["generation"]["completion_tokens"] for row in subset]),
            "total_tokens": complete_sum([row["total_tokens"] for row in subset]),
            "attempts": sum(row["generation"]["attempts"] for row in subset),
            "generation_failures": sum(row["generation"]["error"] is not None for row in subset),
            "evaluation_failures": sum(row["evaluation"]["status"] == "evaluation_error" for row in subset),
            "failures": sum(row["generation"]["error"] is not None or not row["operational_valid"] for row in subset),
            "failure_rate": (sum(row["generation"]["error"] is not None or not row["operational_valid"] for row in subset) / count) if count else None,
        }
    return result


def run(suite: str) -> Path:
    config = LLMConfig.from_env()
    server = preflight(config)
    all_cases = load_cases()
    cases_by_id = {case.case_id: case for case in all_cases}
    if suite == "smoke":
        cases = [cases_by_id[case_id] for case_id in SMOKE_CASE_IDS]
    else:
        cases = all_cases

    schema = get_schema()
    grammar = load_grammar()
    client = RecordingClient(LLMClient(config))
    engine = GenerationEngine(client=client)
    started = datetime.now(timezone.utc)
    run_id = f"json_{suite}_{started.strftime('%Y%m%dT%H%M%SZ')}"
    folder = RESULTS_DIR / run_id
    folder.mkdir(parents=True, exist_ok=False)

    source_files = [
        Path(__file__), Path(__file__).parent / "methods.py", Path(__file__).parent / "llm.py",
        Path(__file__).parent / "tasks" / "json_task.py",
        Path(__file__).parent / "validators" / "json_validator.py",
        Path(__file__).parent / "grammars" / "json_product.gbnf",
        CASES_PATH, ROOT / "data" / "product_schema.json",
    ]
    manifest = {
        "run_id": run_id, "suite": suite, "task": "json", "started_utc": started.isoformat(),
        "planned_runs": len(cases) * len(METHODS), "completed_runs": 0,
        "prompt_version": PROMPT_VERSION,
        "configuration": {
            "model": config.model, "timeout": config.timeout, "max_tokens": config.max_tokens,
            "temperature": config.temperature, "seed": config.seed,
            "max_attempts": engine.max_attempts,
        },
        "server": server,
        "hashes": {str(path.relative_to(ROOT)): sha256_file(path) for path in source_files},
        "latency_protocol": "engine_wall_ms surrounds GenerationEngine.run; M4 includes all attempts and operational validation; semantic evaluation and file writes are excluded.",
        "reference_policy": "expected values are removed from generation TestCases and evaluated only after all calls have completed",
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    prompts_path = folder / "prompts.jsonl"
    generations_path = folder / "generations.jsonl"
    pending: list[tuple[TestCase, dict]] = []

    with prompts_path.open("w", encoding="utf-8") as prompts, generations_path.open("w", encoding="utf-8") as generations:
        for case_index, reference_case in enumerate(cases):
            generation_case = generation_view(reference_case)
            prompt = build_prompt(generation_case)
            prompts.write(json.dumps({
                "case_id": reference_case.case_id, "prompt_version": PROMPT_VERSION,
                "prompt": prompt,
            }, ensure_ascii=False) + "\n")
            rotation = case_index % len(METHODS)
            ordered_methods = METHODS[rotation:] + METHODS[:rotation]
            for method in ordered_methods:
                client.attempts = []
                start = time.perf_counter()
                result = engine.run(
                    generation_case, method, prompt, validate,
                    json_schema=schema, grammar=grammar,
                )
                wall_ms = (time.perf_counter() - start) * 1000
                for attempt_index, attempt in enumerate(client.attempts, start=1):
                    generation_record = {
                        "case_id": reference_case.case_id, "method": method.value,
                        "attempt": attempt_index, "prompt_version": PROMPT_VERSION,
                        **attempt,
                    }
                    generations.write(json.dumps(generation_record, ensure_ascii=False) + "\n")
                generations.flush()
                row = {
                    "case_id": reference_case.case_id, "method": method.value,
                    "generation": asdict(result.generation), "total_tokens": result.generation.total_tokens,
                    "operational": asdict(result.validation), "operational_valid": result.validation.valid,
                    "engine_wall_ms": wall_ms, "attempt_count": len(client.attempts),
                }
                pending.append((reference_case, row))
                print(f"{len(pending):03}/{manifest['planned_runs']} {reference_case.case_id} {method.value}: "
                      f"attempts={row['attempt_count']}, error={result.generation.error!r}", flush=True)

    evaluated = []
    # Do not expose references to the generation or retry phase above.
    for reference_case, row in pending:
        raw_output = row["generation"].pop("output")
        scored, metrics = evaluate(raw_output, reference_case)
        row["evaluation"] = metrics
        row["semantic_score"] = scored.semantic_score if row["generation"]["error"] is None else None
        row["exact_match"] = metrics["exact_match"]
        row["operational"]["semantic_score"] = None
        evaluated.append(row)

    manifest["completed_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["completed_runs"] = len(evaluated)
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    report = {
        "run_id": run_id, "task": "json", "suite": suite,
        "planned_runs": manifest["planned_runs"], "completed_runs": len(evaluated),
        "summary": summarize(evaluated), "runs": evaluated,
    }
    (folder / "evaluations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RESULTS: {folder}", flush=True)
    return folder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("smoke", "full"), default="smoke")
    args = parser.parse_args()
    try:
        run(args.suite)
    except RuntimeError as exc:
        parser.exit(2, f"Blocked: {exc}\n")


if __name__ == "__main__":
    main()
