# T3 — Informations pour l'intégration

## Interfaces

```python
from src.tasks.config_task import build_prompt, load_grammar, CONFIG_SCHEMA
from src.validators.z3_validator import validate, analyze

engine.run(case, method, build_prompt(case), validate,
           json_schema=CONFIG_SCHEMA, grammar=load_grammar())
result, details = analyze(output, case)  # détails pour l'analyse des échecs
```

## Décisions validées par la responsable de l'intégration

1. Format de refus : `{"no_solution": true}`.
2. M4 : message générique du moteur commun, identique pour les trois tâches. `methods.py` et `llm.py` ne sont pas modifiés par T3.
3. Les exigences structurées restent dans `context.requirements` ; la limite est documentée dans [Z3.md](Z3.md).

## Pour le benchmark global

- Passer au moteur un cas sans `expected` (conserver `context.requirements`).
- Calculer les taux sur les cas dont `expected.feasible` n'est pas `null` ; présenter les 2 autres à part.
- Ne jamais compter comme valide une erreur de génération ou un `unknown`.
- Comparer les latences avec la durée mesurée autour de `engine.run()`.
- `src/check_config_live.py` réutilise `RecordingClient`, `audit_run`, `preflight` et `total_if_known` de `src/check_dsl_live.py`.

## État

- Tests T3 : 154 réussis ; suite complète : 318 réussis (sans modèle LLM).
- Expériences réelles (24 puis 120 évaluations) : **à exécuter**.
- Assistance IA : T3 développée avec l'aide de Claude (Anthropic).
