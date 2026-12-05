"""Run task 3 on a real llama.cpp server with the four shared methods.

    python -m src.check_config_live --suite smoke   (6 cases, 24 runs)
    python -m src.check_config_live --suite full    (30 cases, 120 runs)

Results are written to a new directory in results/. This is a T3 check;
it does not replace the common benchmark.
"""

import argparse
import hashlib
import json
from dataclasses import asdict
from datetime import datetime, timezone
from urllib.parse import urlsplit

import requests

from src.contracts import GenerationMethod, TaskType, TestCase
from src.llm import LLMClient, LLMConfig
from src.methods import GenerationEngine
from src.tasks.config_task import CONFIG_SCHEMA, build_prompt, load_grammar
from src.validators.z3_validator import ROOT, analyze, solver_timeout_ms, validate


def total(values):
    """Sum, or None when at least one measurement is unavailable."""
    return None if any(v is None for v in values) else sum(values)


def mean(values):
    known = [v for v in values if v is not None]
    return sum(known) / len(known) if known else None


def summarize(rows):
    summary = {}
    for method in GenerationMethod:
        # Cases with invalid requirements are reported but not scored.
        subset = [r for r in rows if r["method"] == method.value and r["evaluable"]]
        if not subset:
            continue
        violations = {}
        for row in subset:
            for code in row["details"]["violations"]:
                violations[code] = violations.get(code, 0) + 1
        generations = [r["generation"] for r in subset]
        summary[method.value] = {
            "runs": len(subset),
            "syntax_valid": sum(r["validation"]["syntax_valid"] for r in subset),
            "structure_valid": sum(r["details"]["structure_valid"] is True for r in subset),
            "constraints_valid": sum(r["validation"]["constraints_valid"] is True for r in subset),
            "mean_semantic_score": mean([r["validation"]["semantic_score"] for r in subset]),
            "scored_runs": sum(r["validation"]["semantic_score"] is not None for r in subset),
            "mean_latency_ms": mean([g["latency_ms"] for g in generations]),
            "prompt_tokens": total([g["prompt_tokens"] for g in generations]),
            "completion_tokens": total([g["completion_tokens"] for g in generations]),
            "attempts": sum(g["attempts"] for g in generations),
            "generation_errors": sum(g["error"] is not None for g in generations),
            "solver_unknown": sum(r["details"]["status"] == "unknown" for r in subset),
            "violations": violations,
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("smoke", "full"), default="smoke")
    args = parser.parse_args()

    config = LLMConfig.from_env()
    try:
        url = config.base_url.rstrip("/") + "/models"
        headers = {"Authorization": "Bearer " + config.api_key} if config.api_key else {}
        requests.get(url, headers=headers, timeout=10).raise_for_status()
    except requests.RequestException:
        host = urlsplit(config.base_url).hostname
        raise SystemExit(f"LLM server unavailable ({host}). Start llama-server first; "
                         "no result was written.")

    data = (ROOT / "data/config_cases.json").read_text(encoding="utf-8")
    cases = [TestCase(**{**row, "task": TaskType(row["task"])}) for row in json.loads(data)]
    if args.suite == "smoke":
        cases = cases[:6]

    engine = GenerationEngine(client=LLMClient(config))
    grammar = load_grammar()
    started = datetime.now(timezone.utc)
    folder = ROOT / "results" / f"t3_{args.suite}_{started:%Y%m%dT%H%M%SZ}"
    folder.mkdir(parents=True, exist_ok=False)
    manifest = {
        "started_utc": started.isoformat(), "suite": args.suite,
        "model": config.model, "temperature": config.temperature, "seed": config.seed,
        "max_tokens": config.max_tokens, "max_attempts": engine.max_attempts,
        "z3_timeout_ms": solver_timeout_ms(),
        "cases_sha256": hashlib.sha256(data.encode()).hexdigest(),
        "grammar": grammar, "json_schema": CONFIG_SCHEMA,
        "example_prompt": build_prompt(cases[0]),
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                          encoding="utf-8")

    rows = []
    with (folder / "runs.jsonl").open("w", encoding="utf-8") as stream:
        for case in cases:
            for method in GenerationMethod:
                result = engine.run(case, method, build_prompt(case), validate,
                                    json_schema=CONFIG_SCHEMA, grammar=grammar)
                _, details = analyze(result.generation.output, case)
                if result.generation.error is not None:
                    details.update(status="generation_error", structure_valid=None,
                                   violations=[])
                row = {
                    "case_id": case.case_id, "task": "config", "method": method.value,
                    "evaluable": case.expected["feasible"] is not None,
                    "expected_feasible": case.expected["feasible"],
                    "generation": {**asdict(result.generation),
                                   "total_tokens": result.generation.total_tokens},
                    "validation": {**asdict(result.validation),
                                   "valid": result.validation.valid},
                    "details": details,
                }
                rows.append(row)
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                stream.flush()
                print(case.case_id, method.value, details["status"])

    summary = summarize(rows)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Results written to", folder.relative_to(ROOT))


if __name__ == "__main__":
    main()
