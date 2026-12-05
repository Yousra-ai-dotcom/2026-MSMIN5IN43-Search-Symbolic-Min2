# Contribution JSON et analyse expérimentale

## Schéma de produit

`data/product_schema.json` est l'unique source du schéma. Les catégories viennent du catalogue commun (`laptop`, `monitor`, `keyboard`, `mouse`) et les valeurs de connexion/ports sont limitées à `USB-A`, `USB-C` et `HDMI`. L'objet contient les champs du catalogue: `id`, `name`, `category`, `price`, `ram_gb`, `storage_gb`, `ports`, `screen_inches`, `connection` et `stock`. Les propriétés supplémentaires sont interdites.

Tous les champs sont requis pour obtenir un objet de forme stable entre les méthodes. Les faits inconnus ou non applicables, y compris le nom si la demande n'en fournit pas, sont représentés par `null`. Les bornes numériques évitent les valeurs négatives ou manifestement déraisonnables tout en dépassant les valeurs présentes dans le petit catalogue synthétique. Le schéma reste volontairement simple pour faciliter son réemploi; le respect de contraintes conditionnelles par catégorie doit être évalué sémantiquement si le protocole de benchmark le requiert.

Le format est un objet JSON Schema Draft 2020-12 sans `$ref`, `oneOf` ni propriété supplémentaire. Les annotations d'objet strict d'un backend Structured Outputs peuvent exiger une adaptation ciblée (`strict` et `additionalProperties: false`); l'interface et le backend partagés étant encore vides, la compatibilité effective avec un fournisseur n'a pas pu être vérifiée. Le schéma doit être passé à M2 depuis `get_schema()` plutôt que recopié. M1 et M4 peuvent utiliser le même prompt et le même validateur. M3 requiert un vrai moteur de décodage par grammaire: ce module ne le simule pas et aucun moteur commun n'est encore fourni.

## Prompt et validation

`src/tasks/json_task.py` fournit `build_prompt(case)` et `get_schema()`. Le prompt transmet la demande et le schéma canonique, demande un objet seul sans Markdown et prescrit `null` au lieu d'inventer une information absente. La référence `case.expected` ne se retrouve pas dans le prompt.

`src/validators/json_validator.py` respecte le contrat `validate(output, case) -> ValidationResult`:

1. `syntax_valid` signifie uniquement que `json.loads` a réussi. Une réponse vide, tronquée ou mal formée est rejetée sans réparation.
2. `constraints_valid` représente la conformité au schéma et est distincte de la syntaxe.
3. `semantic_score` compare chaque champ dans `case.expected` (ou les noms de `case.context["semantic_fields"]`) à la valeur de sortie. Le score est la fraction de champs égaux, entre 0 et 1. Les champs non donnés comme critères de référence ne sont pas notés. Un score faible n'altère pas `ValidationResult.valid`, car le contrat commun définit cette propriété à partir de la syntaxe et des contraintes. M4 doit donc examiner aussi `semantic_score` si la politique de retry veut corriger les erreurs sémantiques.

Les erreurs sont des chaînes lisibles et stables au niveau du champ; elles peuvent être transmises au mécanisme de correction. Les exceptions de configuration du validateur sont retournées comme erreurs et ne sont pas confondues avec une sortie de modèle conforme.

## Cas et exécution

`data/json_cases.json` comprend 30 requêtes synthétiques avec références limitées aux critères explicitement demandés, notamment unités/formulations différentes, champs manquants, catégories multiples, ambiguïté et limites. Aucun nouveau produit n'est ajouté au catalogue partagé.

Depuis `groupe-constrainai/`:

```bash
python -m pytest tests/test_json.py -v
```

Les tests sont locaux, déterministes et n'appellent aucun modèle. Les versions requises de `jsonschema` et `pytest` figurent dans `requirements.txt`.

Validation effectuée pendant le développement: `24 passed` avec `pytest 8.3.4` et `jsonschema 4.23.0`, exécuté sous Python 3.14.9. Le Python 3.10 global disponible sur la machine est une préversion `3.10.0a6` dont les extensions binaires ne sont pas compatibles avec les dépendances actuelles; l'environnement déclaré par le projet est Python 3.10, et une répétition dans un Python 3.10 stable reste à faire.

## Benchmark et limites d'intégration

Il n'y a pas de résultats expérimentaux enregistrés au moment de cette contribution, et `src/benchmark.py`, `src/llm.py` et `src/methods.py` sont encore vides. La comparaison effective M1–M4 dépend donc du travail d'intégration. Le notebook `notebooks/benchmark_analysis.ipynb` charge des exports CSV, JSON ou JSONL sous `results/`; il n'invente aucune ligne et ne remplace aucune mesure absente par zéro. Il accepte les champs à plat ou les objets imbriqués selon `BenchmarkResult`/`GenerationResult`/`ValidationResult`.

## Présentation orale

« La tâche JSON réutilise un seul schéma dérivé du vocabulaire du catalogue. Le prompt demande de garder la sortie brute en JSON et d'utiliser `null` pour les informations manquantes. Le validateur sépare le parsing, les contraintes structurelles et la comparaison sémantique aux champs de référence; cela évite de confondre un JSON bien formé avec une réponse correcte. Les tests sont indépendants du LLM. Le benchmark et le moteur commun n'étant pas encore implémentés, aucune conclusion expérimentale sur les méthodes ne peut être tirée à ce stade. »

Questions possibles:

- **Un JSON valide est-il forcément correct ?** Non. Le parseur vérifie uniquement la syntaxe; JSON Schema valide la forme et les domaines; la comparaison aux références mesure des critères sémantiques distincts.
- **Pourquoi ne pas utiliser un second LLM comme juge ?** Le contrat du projet favorise une évaluation reproductible sans dépendance de modèle; les cas de test fournissent des critères explicites et déterministes.
- **Pourquoi utiliser `null` ?** Cela distingue une information inconnue ou inapplicable d'une valeur devinée, tout en gardant un ensemble de clés stable.
- **Comment M4 exploite-t-il le résultat ?** Il peut fournir les erreurs structurelles au prochain essai; si la politique inclut le sens, elle doit aussi traiter `semantic_score` car la propriété `valid` commune n'intègre pas ce score.
- **M2 et M3 sont-ils déjà intégrés ?** Le module fournit le schéma réutilisable pour M2, mais le backend commun est vide. M3 n'est réel que si une grammaire contraint effectivement le décodage; une validation après génération ne suffit pas.
- **Que conclure sur les performances ?** Rien sans exécutions réelles; les fichiers d'expérience sont absents et le notebook l'affiche.

## Assistance par IA

Une assistance par intelligence artificielle a été utilisée pour l'implémentation du prompt et du validateur, la préparation des cas et des tests, ainsi que la rédaction de cette documentation et du notebook d'analyse. L'auteur reste responsable de relire le code, de comprendre les choix et de vérifier les résultats exécutés, conformément à `AGENTS.md`.
