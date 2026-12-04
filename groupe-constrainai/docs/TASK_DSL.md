
# Task 2 - Mini-DSL Query Generation

## 1. Objective

Transform natural language product search requests into valid queries expressed in a Domain-Specific Language (DSL).

The generated queries must respect a formal grammar and accurately represent the user's search requirements.

This task evaluates the impact of constrained decoding on syntactic validity and semantic correctness.

## 2. Example

User input:

"Find available laptops with at least 16 GB of RAM and a maximum price of 800 euros."

Expected DSL query:

    FIND laptop WHERE ram_gb >= 16 AND price <= 800 AND stock > 0

Expected product identifiers:

    ["L002", "L006"]

The generated query must be independently parsed and executed against the synthetic product catalog.

## 3. Files to implement

| File | Responsibility |
|---|---|
| data/dsl_cases.json | Create synthetic DSL benchmark cases. |
| src/grammars/products.lark | Define the formal DSL grammar. |
| src/tasks/dsl_task.py | Implement the task-specific prompt builder. |
| src/validators/dsl_validator.py | Implement query parsing, execution and semantic evaluation. |
| tests/test_dsl.py | Implement executable unit tests. |

## 4. Mini-DSL specification

The DSL must support product searches using a simple and restricted query language.

### Supported categories

- laptop
- monitor
- keyboard
- mouse

### Supported numerical fields

- price
- ram_gb
- storage_gb
- screen_inches
- stock

### Supported comparison operators

- Equal to: =
- Not equal to: !=
- Greater than: >
- Greater than or equal to: >=
- Less than: <
- Less than or equal to: <=

### Supported logical operators

- AND
- OR

The initial implementation supports conjunctions and disjunctions of numerical conditions, with AND taking precedence over OR.

The grammar must support searches with or without filtering conditions.

Only fields applicable to the selected product category may be used.

### Example queries

    FIND laptop WHERE price <= 800

    FIND laptop WHERE ram_gb >= 16 AND stock > 0

    FIND monitor WHERE screen_inches >= 24 AND price <= 200

    FIND keyboard WHERE price <= 50

    FIND mouse WHERE stock > 0 AND price <= 30

    FIND laptop WHERE price <= 500 OR ram_gb >= 32

    FIND monitor

## 5. Formal grammar

Define the DSL grammar in src/grammars/products.lark using Lark.

The grammar must explicitly define valid categories, numerical fields, comparison operators, logical operators and numerical values.

Implement an equivalent GBNF grammar for grammar-guided generation in coordination with the shared generation engine.

The generation grammar and independent parsing grammar must describe the same language.

The parser must reject malformed queries, unsupported operators, unknown fields and unexpected content.

Category-specific field restrictions must be independently checked during validation.

Do not use Python eval or exec to execute generated queries.

## 6. Benchmark dataset

Create approximately 30 synthetic benchmark cases in data/dsl_cases.json, starting with a small subset for initial integration.

Include the following scenarios:

- Simple product searches.
- Searches involving multiple conditions.
- Searches using AND and OR.
- Budget limits and exact boundary values.
- RAM and storage requirements.
- Monitor size requirements.
- Stock availability requirements.
- Queries returning multiple products.
- Queries returning no products.
- Ambiguous or unsupported requests.

Each benchmark case must follow the TestCase structure defined in src/contracts.py.

Expected product identifiers must be determined independently using the shared catalog.

Expected answers must never be included in the generation prompt.

Unsupported requests must follow an explicit evaluation policy and must not be silently treated as valid searches.

## 7. Prompt builder

Implement the following function in src/tasks/dsl_task.py:

    def build_prompt(case: TestCase) -> str:

The prompt must describe the supported DSL syntax, categories, fields and operators.

The prompt must instruct the model to generate a query representing the user's requirements.

Do not implement a separate LLM engine inside this module.

## 8. Independent validator

Implement the following function in src/validators/dsl_validator.py:

    def validate(output: str, case: TestCase) -> ValidationResult:

The validator must independently perform the following operations:

- Parse the generated query using Lark.
- Verify that the query respects the formal grammar.
- Check category-specific field restrictions.
- Extract the selected product category and filtering conditions.
- Execute the query safely against data/catalog.json.
- Retrieve the matching product identifiers.
- Compare the returned identifiers with the expected results.
- Evaluate whether the generated conditions accurately represent the user requirements.
- Return a ValidationResult compatible with src/contracts.py.
- Provide useful error messages when validation fails.

The validator must not silently correct malformed queries.

A syntactically valid query may still be semantically incorrect.

Equivalent queries must not be rejected solely because their textual representations differ.

Matching product identifiers alone do not guarantee semantic equivalence, especially when both queries return an empty result.

## 9. Semantic evaluation

Compare the generated query results with the expected product identifiers using precision, recall and F1-score.

An exact match between the generated and expected product sets must be recorded separately.

When both result sets are empty, the result-set score is 1, but the query conditions must also be checked against the intended requirements.

Use reference conditions or additional controlled catalog cases to detect queries that accidentally return the expected products despite incorrect filtering conditions.

Document the semantic scoring policy and apply it consistently across all generation methods.

## 10. Generation methods

The DSL task must support the four shared generation methods.

### M1 - Baseline

Generate a DSL query using a simple prompt without enforcing a grammar during generation.

### M2 - Structured Outputs

Generate a JSON object containing the DSL query in a string property named query.

Example:

    {
        "query": "FIND laptop WHERE price <= 800"
    }

The JSON Schema enforces the response structure but does not guarantee that the DSL query itself respects the grammar.

The shared generation engine must extract the query before applying the independent DSL validator.

Invalid JSON wrappers must be recorded as generation failures.

### M3 - Grammar-guided decoding

Use an explicit grammar to restrict the generated tokens and enforce valid DSL syntax during generation.

### M4 - Post-validation

Generate a DSL query, validate it independently and retry with validation feedback when the output is invalid.

The maximum number of generation attempts is limited to three.

Validation feedback must not reveal the expected benchmark answer.

The same independent DSL validator must be used for all four methods.

## 11. Unit tests

Implement executable pytest tests in tests/test_dsl.py.

Required test scenarios:

- Valid query without filtering conditions.
- Valid query with one condition.
- Valid query with multiple conditions.
- Valid query using AND.
- Valid query using OR.
- Correct logical operator precedence.
- Unknown product category.
- Unknown filtering field.
- Field incompatible with the selected category.
- Invalid comparison operator.
- Missing comparison value.
- Malformed query.
- Empty generated output.
- Query returning no products.
- Query returning multiple products.
- Exact price boundary.
- Correct syntax but incorrect semantic result.
- Equivalent queries producing the same correct result.
- Incorrect query accidentally producing an empty expected result.
- Unexpected or potentially unsafe query content.

Run the tests from the groupe-constrainai directory using:

    python -m pytest tests/test_dsl.py -v

Document the actual test results and correct any detected failures.

## 12. Evaluation metrics

Evaluate the following metrics for each generation method:

- Syntax validity rate.
- Overall validity rate.
- Semantic quality score.
- Exact result-set match rate.
- Precision, recall and F1-score.
- Generation latency.
- Token consumption.
- Number of generation attempts.
- Failure types.

Record the results using the shared benchmark pipeline.

Do not invent experimental measurements.

## 13. Failure analysis

Analyze the difference between syntactically valid queries and semantically correct queries.

Identify common LLM errors, including unsupported operators, incorrect categories, missing conditions and incorrect numerical values.

Compare the effectiveness of structured generation, grammar-guided decoding and post-validation.

Analyze whether constrained decoding affects semantic quality, latency and token consumption.

Document the limitations of the simplified DSL.

## 14. Additional shared responsibilities

The DSL task owner is also responsible for implementing and coordinating the shared generation pipeline.

| File | Responsibility |
|---|---|
| src/contracts.py | Maintain shared interfaces and data structures. |
| src/llm.py | Implement the common LLM backend. |
| src/methods.py | Implement the four generation methods. |
| src/benchmark.py | Execute comparative experiments and export results. |
| src/app.py | Implement the functional demonstration if time permits. |
| tests/test_methods.py | Test the shared generation methods and failure handling. |
| tests/test_integration.py | Test integration of the three tasks. |
| requirements.txt | Maintain reproducible Python dependencies. |

Use the same LLM and comparable generation parameters for all methods whenever technically possible.

Record model errors, timeouts and unavailable measurements explicitly.

For post-validation, include the latency and token consumption of all attempts.

Keep the benchmark reproducible and provide a demonstration fallback when the LLM is unavailable.

All team members must participate in integration testing and code reviews.

## 15. Git workflow

Work on a dedicated branch named feature/dsl-engine.

Make regular commits with descriptive messages.

Only modify files inside groupe-constrainai.

Coordinate shared interface changes with the other team members.

Do not commit credentials, environment files, model weights, virtual environments or caches.

## 16. Expected deliverables

- Formal DSL grammar.
- Equivalent grammar for constrained generation.
- Synthetic DSL benchmark dataset.
- Functional prompt builder.
- Independent parser and query executor.
- Semantic evaluation mechanism.
- Executable unit tests and documented results.
- Shared LLM generation engine.
- Four functional generation methods.
- Reproducible benchmark pipeline.
- Integration of the three generation tasks.
- Analysis of limitations and failure scenarios.
- Visible Git contributions.
- Contribution to the presentation slides.

## 17. References

- Course notebook: 03c_Constrained_Decoding_Python.ipynb.
- Course notebook: 03_Structured_Outputs.ipynb.
- Willard and Louf, Efficient Guided Generation for LLMs, arXiv:2307.09702.
- Lark documentation: https://lark-parser.readthedocs.io/
- llama.cpp repository: https://github.com/ggml-org/llama.cpp
- pytest documentation: https://docs.pytest.org/

