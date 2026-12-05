# T3 — Informations pour l'intégration

## Interfaces

```python
from src.tasks.config_task import build_prompt, load_grammar, CONFIG_SCHEMA
from src.validators.z3_validator import validate, analyze

engine.run(case, method, build_prompt(case), validate,
           json_schema=CONFIG_SCHEMA, grammar=load_grammar())
result, details = analyze(output, case)  # détails pour l'analyse des échecs
```

## Points à décider avec le groupe

1. Valider le format de refus `{"no_solution": true}`.
2. M4 : le moteur commun n'envoie volontairement qu'un message générique ; le test `test_retry_does_not_expose_expected_answer` interdit de recopier les messages du validateur. Or TASK_Z3 demande un retour utile. Les messages T3 sont construits à partir de la sortie, des exigences publiques et du catalogue, jamais de `expected`. Les transmettre (par exemple uniquement pour la tâche config) demande une décision de la responsable du moteur, une adaptation de ce test et de nouvelles exécutions pour les tâches concernées. Un essai d'ajout pour toutes les tâches fait échouer ce test (1 échec, 276 réussis).
3. Benchmark : exclure des taux les cas dont `expected.feasible` vaut `null` ; compter `unknown` à part.

## Texte proposé pour le README commun

- Tests fonctionnels Z3 : 113 tests réussis, sans modèle LLM (`python -m pytest tests/test_config.py -v`).
- T3 : 30 cas synthétiques ; vérification de la configuration réellement générée avec Z3 ; refus vérifiés par un test de faisabilité. Détails : [docs/Z3.md](docs/Z3.md).
- Résultats avec un vrai LLM : à mesurer.
- Assistance IA : T3 développée avec l'aide de Claude (Anthropic).
