# Contribution JSON et analyse expérimentale

## Schéma et données

`data/product_schema.json` est l'unique source du schéma officiel. Il décrit les dix champs du catalogue partagé : `id`, `name`, `category`, `price`, `ram_gb`, `storage_gb`, `ports`, `screen_inches`, `connection` et `stock`. Les catégories, ports et connexions sont limités aux valeurs du catalogue; les propriétés supplémentaires sont rejetées. Les dix propriétés sont requises pour produire une représentation stable, et les informations absentes ou inapplicables sont indiquées par `null`.

Le schéma fixe notamment `price` entre 0 et 100000, `ram_gb` entre 1 et 1024, `storage_gb` entre 1 et 100000, `screen_inches` entre 1 et 100, et `stock` à un entier positif ou nul. Les bornes générales sont plus larges que les valeurs observées dans le petit catalogue synthétique; elles ne signifient pas que chaque combinaison par catégorie est réaliste. La vérification JSON Schema n'impose pas de règles croisées telles que « un écran n'a pas de RAM ».

Convention de stockage pour les cas et les prompts : **1 TB = 1024 GB**, afin de rester cohérent avec les valeurs 1024 GB des produits synthétiques du catalogue. Les cas `json-05`, `json-27` et `json-28` demandent maintenant des valeurs exactes, compatibles avec la comparaison aux références complètes. Chaque cas comporte les dix clés, et chaque référence est vérifiée contre le schéma par les tests.

## Prompt, grammaire et méthodes

`src/tasks/json_task.py` expose `build_prompt(case)`, `get_schema()` et `load_grammar()`. Le prompt versionné `json-v3` ne lit pas `case.expected`; la grammaire M3 est chargée depuis `src/grammars/json_product.gbnf`.

La grammaire impose un objet JSON avec les dix propriétés, leur ordre, les types lexicaux, les catégories et connexions autorisées, et l'une des combinaisons uniques de ports. Elle ne peut pas garantir les bornes numériques du schéma ni la cohérence conditionnelle des champs avec la catégorie. Le validateur opérationnel doit donc rester actif après chaque génération, y compris M3.

La tâche utilise le moteur partagé `GenerationEngine` : M1 passe le prompt, M2 reçoit `get_schema()`, M3 reçoit `load_grammar()`, et M4 utilise `validate()`. Le runner enlève `expected` et le contexte des objets de cas transmis au moteur; l'évaluation de référence ne commence qu'après la dernière génération. Les retries ne reçoivent ainsi aucune erreur calculée à partir des réponses attendues.

La compatibilité réelle du schéma avec Structured Outputs de la version de llama.cpp installée n'a pas été vérifiée : le serveur local n'était pas joignable pendant les tests. Les fonctionnalités à vérifier avec le backend comprennent les propriétés nullable, les bornes numériques et `uniqueItems`. Aucun support n'est affirmé sans ce test.

## Validation et évaluation

`src/validators/json_validator.py` sépare deux étapes :

- `validate(output, case)` est opérationnel et ne consulte jamais `case.expected`. Il contrôle le JSON strict (sortie vide, syntaxe, clés dupliquées, constantes non standard), les nombres non finis ou débordés, puis la conformité au schéma. Son `semantic_score` demeure `None`, ce qui le rend utilisable comme callback des retries M4.
- `evaluate(output, case)` s'exécute après les générations et retourne `(ValidationResult, metrics)`. Elle exige une référence complète à dix champs. Elle compare les valeurs numériques par valeur (`799` et `799.0` sont équivalents, `true` ne l'est pas), ignore l'ordre des ports et pénalise toute valeur ajoutée lorsque la référence est `null`. Le score correspond à la proportion de champs correspondants; `exact_match` indique si les dix champs correspondent.

Aucune sortie n'est corrigée ou nettoyée avant validation. Les détails de référence restent dans les métriques post-génération et ne sont pas ajoutés aux erreurs opérationnelles.

## Tests et commandes

Depuis `groupe-constrainai/` :

```bash
python -m pytest tests/test_json.py -v
python -m src.run_json_live --suite smoke
python -m src.run_json_live --suite full
```

Les tests unitaires sont sans LLM. Ils couvrent la syntaxe, les bornes, les valeurs nulles, les références complètes, l'évaluation numérique, l'ordre des ports, les inventions, les retries sans référence, le passage par l'engine partagé et les ressources GBNF.

Le runner utilise `LLMClient` et `GenerationEngine`, sans client LLM supplémentaire. Il refuse de démarrer si le serveur local n'annonce pas Qwen2.5-1.5B-Instruct en Q4_K_M sur le port attendu. Il enregistre dans un dossier `results/json_{smoke|full}_<UTC>/` les sorties brutes par tentative, les prompts réellement envoyés, les paramètres, les empreintes des fichiers et un rapport d'évaluation. Les prompts et sorties brutes ne contiennent pas les références; seules les métriques calculées après génération figurent dans le rapport.

## Résultats observés et blocages

Le dépôt contient des expériences réelles DSL dans des sous-dossiers de `results/`; le notebook choisit au plus une exécution par tâche, privilégie une suite complète, affiche les identifiants sélectionnés et écarte les doublons `run_id/case_id/method`. `EXPERIMENT_IDS` permet d'épingler explicitement les versions comparées.

Aucune expérience JSON n'a été exécutée dans cet environnement : `127.0.0.1:8080` ne répond pas, et aucun binaire llama.cpp ni poids GGUF n'est disponible dans le dépôt. Le smoke test et le benchmark complet de 120 évaluations attendent que le serveur local demandé soit démarré. Aucun résultat JSON n'a été inventé. La grammaire GBNF est présente et testée indirectement par les tests de ressource et d'intégration mockée, mais sa compilation par llama.cpp reste à vérifier sur le backend réel.

## Présentation orale

« La génération et l'évaluation sont séparées pour éviter que M4 voie les réponses attendues. Le validateur opérationnel ne regarde que la syntaxe et le schéma; l'évaluateur compare ensuite les dix champs de référence. J'ai ajouté un schéma réutilisé par M2, une grammaire JSON pour M3, et un runner qui passe par le moteur commun pour les quatre méthodes. Les cas utilisent une référence complète avec `null` pour distinguer l'absence d'information d'une valeur inventée. Les expériences JSON restent à lancer lorsque llama.cpp et le modèle Q4_K_M seront disponibles. »

Questions possibles :

- **Un JSON syntaxiquement valide est-il forcément correct ?** Non : il peut être non conforme au schéma ou ne pas correspondre à la requête. Ces vérifications sont distinctes.
- **M4 utilise-t-il la référence pour ses retries ?** Non. Le runner transmet au moteur un `TestCase` dont `expected` est `None`; l'évaluateur n'est appelé qu'après toutes les générations.
- **Que garantit la grammaire M3 ?** Elle impose la forme, les propriétés, les valeurs enum et les ports uniques; le validateur vérifie les bornes et la cohérence de valeur après génération.
- **Comment traitez-vous `799` et `799.0` ?** Comme des valeurs numériques équivalentes, mais un booléen ne peut jamais correspondre à un nombre.
- **Que signifie `null` dans une référence ?** Le cas ne fournit pas cette information; toute valeur générée à sa place est comptée comme une invention.
- **Les quatre méthodes sont-elles déjà mesurées pour JSON ?** Non. Le moteur est prêt à être appelé par le runner, mais le serveur et le modèle ne sont pas accessibles dans l'environnement de ce développement.

## Assistance par IA

Une assistance par intelligence artificielle a été utilisée pour l'implémentation, la préparation des cas et des tests, le runner et la documentation. L'auteur reste responsable de relire le code, de comprendre les choix et de vérifier les résultats exécutés, conformément à `AGENTS.md`.
