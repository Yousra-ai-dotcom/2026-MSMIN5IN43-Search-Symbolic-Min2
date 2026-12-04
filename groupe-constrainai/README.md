
# ConstrainAI — Reliable LLM Generation

Projet P1 — Intelligence Artificielle II (MSMIN5IN43) — Min2 — EPF — 2026-2027.

## Groupe

| Membre | Contribution principale |
|---|---|
| @Yousra-ai-dotcom | Moteur LLM, décodage contraint, mini-DSL, benchmark et intégration |
| @adamazouzi | Génération JSON, validation JSON Schema et visualisation des résultats |
| @aya-aitelcadi | Génération de configurations sous contraintes et validation avec Z3 |

## Sujet

- **Identifiant du catalogue :** G1 — Décodage contraint : forcer un LLM à produire des sorties valides.
- **Problématique :** Comment garantir la validité des sorties générées par un modèle de langage tout en préservant leur qualité sémantique et en limitant leur coût computationnel ?
- **MVP :** Un démonstrateur comparant quatre méthodes de génération sur trois tâches distinctes, avec des vérificateurs indépendants, des tests automatisés et une évaluation expérimentale.

### Contexte

Les grands modèles de langage (LLM) peuvent produire des réponses incorrectes, mal structurées ou incompatibles avec des contraintes métier. Ces erreurs limitent leur utilisation dans des applications nécessitant des sorties fiables et directement exploitables.

ConstrainAI étudie différentes méthodes permettant de contrôler les sorties d'un LLM dans le contexte de la recherche et de la configuration d'équipements informatiques.

Le projet utilise un catalogue synthétique de produits informatiques contenant des caractéristiques, des prix, des informations de disponibilité et des propriétés de compatibilité.

### Tâches étudiées

| Tâche | Objectif | Vérificateur indépendant |
|---|---|---|
| T1 — JSON | Générer une description structurée d'un produit respectant un schéma JSON prédéfini | JSON Schema et jsonschema |
| T2 — Mini-DSL | Transformer une demande en langage naturel en une requête formelle de recherche de produits | Lark et exécution de la requête |
| T3 — Configuration | Générer une configuration informatique respectant des contraintes de budget, de disponibilité et de compatibilité | Z3 |

### Méthodes de génération comparées

| Méthode | Description |
|---|---|
| M1 — Baseline | Génération libre à partir d'un prompt simple, sans contrainte de décodage |
| M2 — Structured Outputs | Génération structurée guidée par un schéma JSON |
| M3 — Grammar-guided decoding | Génération contrainte par une grammaire explicite |
| M4 — Post-validation | Génération libre suivie d'une validation indépendante et de nouvelles tentatives correctives limitées |

Les quatre méthodes seront comparées sur les trois tâches afin d'étudier leur influence sur la validité des sorties, la qualité sémantique, la latence et la consommation de tokens.

Pour la tâche mini-DSL, la méthode Structured Outputs utilisera une structure JSON contenant la requête. La validité de la requête elle-même sera vérifiée séparément.

## Architecture

L'architecture repose sur une séparation entre le moteur de génération, les méthodes de décodage, les tâches, les vérificateurs indépendants et le pipeline d'évaluation.

```mermaid
flowchart TD
    A[Demande en langage naturel] --> B[Selection de la tache]
    B --> C[Selection de la methode]
    C --> M1[Baseline]
    C --> M2[Structured Outputs]
    C --> M3[Grammar-guided decoding]
    C --> M4[Post-validation]
    M1 --> D[Moteur LLM]
    M2 --> D
    M3 --> D
    M4 --> D
    D --> E[Sortie generee]
    E --> F[Verificateur independant]
    F --> V1[JSON Schema]
    F --> V2[Parseur Lark]
    F --> V3[Solveur Z3]
    V1 --> G[Evaluation]
    V2 --> G
    V3 --> G
    F -->|Echec avec M4 uniquement| R[Nouvelle tentative limitee]
    R --> D
    G --> H[Resultats du benchmark]
    H --> I[Notebook et visualisations]
    G --> J[Interface de demonstration]
```

### Structure du projet

```text
groupe-constrainai/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── data/
│   ├── README.md
│   ├── catalog.json
│   ├── product_schema.json
│   ├── json_cases.json
│   ├── dsl_cases.json
│   └── config_cases.json
├── docs/
│   ├── ARCHITECTURE.md
│   ├── TASK_JSON.md
│   ├── TASK_DSL.md
│   └── TASK_Z3.md
├── src/
│   ├── __init__.py
│   ├── contracts.py
│   ├── llm.py
│   ├── methods.py
│   ├── benchmark.py
│   ├── app.py
│   ├── grammars/
│   │   └── products.lark
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── json_task.py
│   │   ├── dsl_task.py
│   │   └── config_task.py
│   └── validators/
│       ├── __init__.py
│       ├── json_validator.py
│       ├── dsl_validator.py
│       └── z3_validator.py
├── tests/
│   ├── test_json.py
│   ├── test_dsl.py
│   ├── test_config.py
│   ├── test_methods.py
│   └── test_integration.py
├── notebooks/
├── results/
└── slides/
```

### Composants principaux

| Composant | Rôle |
|---|---|
| `src/contracts.py` | Définition des structures de données et des interfaces communes |
| `src/llm.py` | Communication avec le modèle de langage |
| `src/methods.py` | Implémentation des quatre méthodes de génération |
| `src/tasks/` | Définition des trois tâches et préparation des entrées |
| `src/validators/` | Vérification indépendante des sorties générées |
| `src/grammars/` | Définition des grammaires utilisées pour les expressions formelles |
| `src/benchmark.py` | Exécution des expériences et collecte des métriques |
| `src/app.py` | Interface de démonstration prévue |
| `data/` | Catalogue synthétique, schéma JSON et cas expérimentaux |
| `tests/` | Tests unitaires et tests d'intégration |
| `notebooks/` | Analyse et visualisation des résultats |
| `results/` | Stockage des résultats expérimentaux |
| `slides/` | Supports de soutenance |

### Technologies

| Technologie | Utilisation |
|---|---|
| Python 3.10 | Langage principal du projet |
| llama.cpp | Moteur LLM local envisagé |
| GBNF | Décodage guidé par grammaire |
| JSON Schema | Définition de la structure JSON attendue |
| jsonschema | Validation indépendante des sorties JSON |
| Lark | Analyse syntaxique du mini-DSL |
| Z3 | Vérification des contraintes métier |
| pytest | Tests automatisés |
| pandas | Traitement des résultats expérimentaux |
| matplotlib | Visualisation des résultats |
| Jupyter Notebook | Analyse expérimentale |
| Streamlit | Interface de démonstration envisagée |
| Git et GitHub | Gestion de versions et collaboration |

Le modèle LLM définitif, sa version, sa licence et ses paramètres de génération seront documentés après validation technique.

Pour davantage de détails, consulter [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Installation

### Prérequis

- Python 3.10.
- Git.
- Un moteur LLM compatible pour les expériences de génération réelle.
- Un environnement disposant de ressources suffisantes pour exécuter le modèle sélectionné.

### Cloner le dépôt

```bash
git clone https://github.com/Yousra-ai-dotcom/2026-MSMIN5IN43-Search-Symbolic-Min2.git
cd 2026-MSMIN5IN43-Search-Symbolic-Min2
git switch groupe-constrainai
cd groupe-constrainai
```

### Créer un environnement virtuel

```bash
python -m venv .venv
```

Sous macOS et Linux :

```bash
source .venv/bin/activate
```

Sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

### Installer les dépendances

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Les versions des dépendances sont fixées dans le fichier `requirements.txt` afin de faciliter la reproductibilité du projet.

### Configurer les variables d'environnement

Sous macOS et Linux :

```bash
cp .env.example .env
```

Sous Windows PowerShell :

```powershell
Copy-Item .env.example .env
```

Renseigner localement les variables nécessaires à la configuration du moteur LLM.

Le fichier `.env.example` contient uniquement les noms des variables nécessaires au projet.

Le fichier `.env`, les clés API, les tokens, les mots de passe et les poids des modèles ne doivent jamais être ajoutés au dépôt Git.

### Configuration du moteur LLM

Les instructions d'installation du moteur LLM, de récupération du modèle et de lancement du serveur seront complétées après validation de la solution technique.

Les poids du modèle seront conservés localement et exclus du dépôt Git.

## Utilisation

Toutes les commandes suivantes doivent être exécutées depuis le dossier `groupe-constrainai/`, avec l'environnement virtuel activé.

Les commandes de lancement du benchmark et de la démonstration correspondent aux interfaces prévues et seront vérifiées après leur implémentation.

### Exécuter le benchmark

```bash
python -m src.benchmark
```

Le benchmark exécutera les quatre méthodes de génération sur les trois tâches et enregistrera les résultats expérimentaux dans le dossier `results/`.

### Lancer l'interface de démonstration

```bash
python -m streamlit run src/app.py
```

L'interface prévue permettra de sélectionner une tâche, de choisir une méthode de génération, de saisir une demande en langage naturel et de consulter la sortie produite ainsi que les résultats de validation.

### Ouvrir les notebooks d'analyse

```bash
python -m jupyter notebook
```

Les notebooks du dossier `notebooks/` présenteront les analyses, les comparaisons et les visualisations des résultats expérimentaux.

## Tests

Les tests automatisés reposent sur pytest et permettent de vérifier séparément les tâches, les vérificateurs indépendants et les composants communs.

### Exécuter tous les tests

```bash
python -m pytest tests/ -v
```

### Tests de la génération JSON

```bash
python -m pytest tests/test_json.py -v
```

### Tests du mini-DSL

```bash
python -m pytest tests/test_dsl.py -v
```

### Tests de la configuration sous contraintes

```bash
python -m pytest tests/test_config.py -v
```

### Tests des méthodes de génération

```bash
python -m pytest tests/test_methods.py -v
```

### Tests d'intégration

```bash
python -m pytest tests/test_integration.py -v
```

### Cas de test prévus

| Catégorie | Cas étudiés |
|---|---|
| JSON | JSON valide, JSON malformé, champs obligatoires manquants, types incorrects et valeurs aberrantes |
| Mini-DSL | Requête valide, erreur syntaxique, champ inconnu, opérateur invalide et requête sans résultat |
| Configuration | Configuration valide, dépassement du budget, produit indisponible, incompatibilité et identifiant inconnu |
| Solveur | Instance infaisable, dépassement du temps limite et résultat indéterminé |
| Moteur LLM | Indisponibilité du serveur, absence de GPU, erreur de communication et réponse vide |
| Post-validation | Sortie invalide, correction réussie et dépassement du nombre maximal de tentatives |
| Intégration | Compatibilité des interfaces, transmission des données et collecte des métriques |

Les vérificateurs indépendants doivent pouvoir être testés sans moteur LLM actif.

### Résultats des tests

| Vérification | État actuel |
|---|---|
| Installation des dépendances Python | Réalisée avec succès |
| Vérification des dépendances avec pip check | Aucune dépendance incompatible détectée |
| Compilation initiale des contrats communs | Réalisée avec succès |
| Validité syntaxique du catalogue JSON | Vérifiée |
| Unicité des identifiants des produits | Vérifiée |
| Tests fonctionnels JSON | À compléter |
| Tests fonctionnels DSL | À compléter |
| Tests fonctionnels Z3 | À compléter |
| Tests des méthodes de génération | À compléter |
| Tests d'intégration | À compléter |

Les résultats définitifs des tests seront documentés après leur implémentation et leur exécution effective.

## Résultats et évaluation

### Baseline

La baseline correspond à une génération libre réalisée à partir d'un prompt simple, sans contrainte de décodage ni nouvelle tentative corrective.

Elle constitue la référence permettant de mesurer l'apport des méthodes Structured Outputs, Grammar-guided decoding et Post-validation.

### Protocole expérimental

1. Préparer des cas expérimentaux synthétiques pour chacune des trois tâches.
2. Définir les résultats attendus et les contraintes applicables à chaque cas.
3. Exécuter les quatre méthodes de génération sur les mêmes cas expérimentaux.
4. Utiliser des vérificateurs indépendants pour évaluer les sorties produites.
5. Collecter les métriques de validité, de qualité sémantique, de latence et de consommation de tokens.
6. Comparer les résultats obtenus pour les différentes méthodes.
7. Analyser les réussites, les échecs et les limites observées.
8. Formuler des recommandations sur les méthodes les plus adaptées à chaque tâche.

Les expériences utiliseront le même modèle de langage et des paramètres de génération comparables lorsque cela est techniquement possible.

Les paramètres expérimentaux, le nombre de cas, le nombre de répétitions et les caractéristiques de l'environnement d'exécution seront documentés afin de permettre la reproduction des expériences.

### Métriques d'évaluation

| Métrique | Description |
|---|---|
| Validité syntaxique | Pourcentage de sorties respectant la syntaxe attendue |
| Validité structurelle | Pourcentage de sorties respectant la structure ou le schéma attendu |
| Satisfaction des contraintes | Pourcentage de sorties respectant les contraintes métier applicables |
| Qualité sémantique | Adéquation de la sortie générée avec la demande initiale |
| Latence | Temps total nécessaire à la génération, à la validation et aux éventuelles nouvelles tentatives |
| Tokens en entrée | Nombre total de tokens fournis au modèle |
| Tokens en sortie | Nombre total de tokens générés par le modèle |
| Nombre de tentatives | Nombre de générations nécessaires pour produire une sortie acceptable |
| Taux d'échec | Pourcentage de cas pour lesquels aucune sortie acceptable n'a été obtenue |

Les métriques non applicables à une tâche seront identifiées explicitement.

Pour la méthode Post-validation, la latence et la consommation de tokens incluront toutes les tentatives effectuées, y compris les tentatives infructueuses.

### Évaluation de la qualité sémantique

La validité syntaxique ne garantit pas qu'une réponse corresponde réellement à la demande de l'utilisateur.

Pour la tâche JSON, la qualité sémantique sera évaluée en comparant les informations générées avec les informations attendues.

Pour la tâche mini-DSL, les résultats obtenus après exécution de la requête seront comparés aux résultats attendus.

Pour la tâche de configuration, la sortie sera évaluée selon le respect des contraintes et des besoins exprimés par l'utilisateur, sans imposer une solution unique lorsqu'il existe plusieurs configurations valides.

### Résultats expérimentaux

Les expériences de génération ne sont pas encore exécutées.

| Méthode | Validité | Qualité sémantique | Latence | Tokens |
|---|---|---|---|---|
| M1 — Baseline | À mesurer | À mesurer | À mesurer | À mesurer |
| M2 — Structured Outputs | À mesurer | À mesurer | À mesurer | À mesurer |
| M3 — Grammar-guided decoding | À mesurer | À mesurer | À mesurer | À mesurer |
| M4 — Post-validation | À mesurer | À mesurer | À mesurer | À mesurer |

Les résultats détaillés seront enregistrés dans le dossier `results/` et analysés dans les notebooks du dossier `notebooks/`.

### Visualisations prévues

- Comparaison des taux de validité par méthode et par tâche.
- Comparaison des scores de qualité sémantique.
- Comparaison des latences moyennes.
- Comparaison de la consommation de tokens.
- Analyse du nombre de tentatives nécessaires.
- Analyse des catégories d'erreurs et des cas d'échec.
- Analyse du compromis entre validité, qualité sémantique et coût.

### Interprétation

L'analyse finale étudiera si les méthodes de décodage contraint améliorent effectivement la validité des sorties, si elles préservent la qualité sémantique et quel coût supplémentaire elles peuvent introduire.

L'ensemble des résultats sera pris en compte, y compris les sorties invalides, les erreurs et les expériences infructueuses.

Aucun résultat expérimental fictif ne sera présenté comme une mesure réelle.

## Limites et plan B

### Limites connues et potentielles

- Une sortie syntaxiquement valide peut rester sémantiquement incorrecte.
- Le respect d'un schéma JSON ne garantit pas automatiquement le respect des contraintes métier.
- Les Structured Outputs et le décodage par grammaire peuvent reposer sur des mécanismes techniques similaires.
- Une grammaire trop restrictive peut limiter certaines réponses pertinentes.
- La post-validation peut augmenter la latence et la consommation de tokens.
- Les performances dépendent du modèle sélectionné et des ressources matérielles disponibles.
- Certaines demandes de configuration peuvent être impossibles à satisfaire.
- Le solveur Z3 peut atteindre son temps limite ou retourner un résultat indéterminé.
- Le catalogue synthétique ne représente pas l'ensemble des situations réelles.
- Les résultats obtenus avec un modèle ne sont pas nécessairement généralisables à tous les modèles de langage.

### Coût

Le coût computationnel sera évalué à partir de la latence, de la consommation de tokens et du nombre de tentatives nécessaires pour chaque méthode.

Si un service externe payant est utilisé, son coût financier sera également documenté.

### Dépendances externes

Le projet dépend principalement du moteur LLM sélectionné et des bibliothèques Python nécessaires à la génération, à la validation et à l'évaluation.

Les vérificateurs indépendants seront conçus pour fonctionner sans connexion à un modèle de langage actif.

### Plan B

En cas d'indisponibilité du GPU, une exécution sur CPU avec un modèle compatible sera envisagée.

En cas d'indisponibilité du moteur LLM ou d'un service externe, la démonstration pourra utiliser des sorties réelles enregistrées lors des expériences précédentes.

Un moteur simulé pourra également être utilisé pour tester le fonctionnement du pipeline, des vérificateurs et de l'interface.

Les sorties simulées seront explicitement identifiées et ne seront pas utilisées comme résultats expérimentaux de génération réelle.

Les tests des vérificateurs indépendants resteront exécutables sans connexion au moteur LLM.

## Répartition du travail

### @Yousra-ai-dotcom — Moteur LLM, mini-DSL et intégration

- Préparation du dépôt GitHub et de la structure commune du projet.
- Définition de l'architecture et des interfaces communes.
- Préparation du catalogue synthétique partagé.
- Intégration et configuration du moteur LLM.
- Implémentation des quatre méthodes de génération.
- Définition de la syntaxe et de la grammaire du mini-DSL.
- Génération des requêtes à partir du langage naturel.
- Implémentation du parseur et du mécanisme d'exécution des requêtes.
- Validation indépendante des sorties DSL.
- Préparation des cas expérimentaux et des tests DSL.
- Implémentation du pipeline de benchmark.
- Intégration des trois tâches et préparation de la démonstration.
- Coordination des contributions GitHub et de la Pull Request finale.

Fichiers principaux :

- `src/contracts.py`
- `src/llm.py`
- `src/methods.py`
- `src/tasks/dsl_task.py`
- `src/validators/dsl_validator.py`
- `src/grammars/products.lark`
- `data/dsl_cases.json`
- `tests/test_dsl.py`
- `tests/test_methods.py`
- `src/benchmark.py`
- `src/app.py`

Consignes détaillées : [docs/TASK_DSL.md](docs/TASK_DSL.md).

### @adamazouzi — Génération JSON et visualisation

- Définition du schéma JSON des produits.
- Préparation des prompts de génération JSON.
- Intégration de la tâche JSON aux méthodes communes de génération.
- Implémentation de la validation indépendante avec jsonschema.
- Vérification de la qualité sémantique des sorties JSON.
- Préparation des cas expérimentaux JSON.
- Implémentation des tests unitaires JSON.
- Création du notebook d'analyse expérimentale.
- Visualisation et comparaison des résultats des quatre méthodes.
- Participation à l'interprétation des résultats.

Fichiers principaux :

- `data/product_schema.json`
- `data/json_cases.json`
- `src/tasks/json_task.py`
- `src/validators/json_validator.py`
- `tests/test_json.py`
- `notebooks/`

Consignes détaillées : [docs/TASK_JSON.md](docs/TASK_JSON.md).

### @aya-aitelcadi — Configuration sous contraintes et Z3

- Définition du format attendu des configurations informatiques.
- Préparation des prompts de génération de configurations.
- Intégration de la tâche de configuration aux méthodes communes de génération.
- Modélisation des contraintes métier avec Z3.
- Vérification du respect du budget.
- Vérification de la disponibilité des produits.
- Vérification de la compatibilité des équipements.
- Validation indépendante des configurations effectivement générées par le LLM.
- Préparation des cas expérimentaux de configuration.
- Implémentation des tests unitaires et des cas d'échec.
- Gestion des instances infaisables et des limites du solveur.

Fichiers principaux :

- `data/config_cases.json`
- `src/tasks/config_task.py`
- `src/validators/z3_validator.py`
- `tests/test_config.py`

Consignes détaillées : [docs/TASK_Z3.md](docs/TASK_Z3.md).

### Travail collectif

- Relecture et validation des contributions des autres membres.
- Tests d'intégration.
- Exécution du benchmark complet.
- Analyse et interprétation des résultats expérimentaux.
- Identification des limites et formulation des recommandations.
- Mise à jour de la documentation.
- Préparation des slides de soutenance.
- Préparation et répétition de la démonstration finale.

### Organisation Git et GitHub

Le projet est développé sur un fork unique du dépôt pédagogique.

La branche `groupe-constrainai` constitue la branche commune d'intégration du groupe.

Chaque membre travaille sur une branche individuelle créée à partir de cette branche commune et réalise régulièrement des commits décrivant précisément ses contributions.

Les contributions sont relues avant leur intégration dans la branche commune.

Une Pull Request brouillon sera ouverte afin de rendre visible la progression du projet.

Avant la remise finale, la branche commune sera synchronisée avec `upstream/main` sans réécriture de l'historique partagé.

Toutes les modifications doivent rester strictement limitées au dossier `groupe-constrainai/`.

La Pull Request finale sera soumise vers la branche `main` du dépôt pédagogique `jsboigeEPF/2026-MSMIN5IN43-Search-Symbolic-Min2`.

### Calendrier

| Étape | Date |
|---|---|
| Préparation de la structure et répartition du travail | 3-4 décembre 2026 |
| Développement des trois tâches | 4-5 décembre 2026 |
| Intégration et tests | 5-6 décembre 2026 |
| Benchmark, documentation et slides | 6-7 décembre 2026 |
| Dépôt de la Pull Request finale | 7 décembre 2026 |
| Soutenance et démonstration | 8 décembre 2026 |

### Utilisation de l'intelligence artificielle

Une assistance par intelligence artificielle a été utilisée pour la planification du projet, la conception de l'architecture, la préparation initiale du code et la rédaction de la documentation.

Chaque membre reste responsable de la compréhension, de la relecture, de l'exécution des tests et de la validation des contributions réalisées avec cette assistance.

Cette déclaration sera actualisée en fonction de l'utilisation effective de l'intelligence artificielle pendant le développement.

## Licence et références

### Licences

| Ressource | Licence |
|---|---|
| Dépôt pédagogique du cours | MIT |
| Code source de ConstrainAI | MIT proposée, à confirmer par le groupe |
| Catalogue et données synthétiques | MIT proposée, à confirmer par le groupe |
| Modèle LLM | À documenter après sélection définitive |
| Bibliothèques et ressources externes | À vérifier et documenter avant la remise finale |

### Provenance des données

Les données utilisées dans le projet sont synthétiques et ont été préparées spécifiquement pour les besoins de l'évaluation expérimentale.

Le catalogue initial contient 16 produits informatiques fictifs avec des caractéristiques, des prix, des informations de disponibilité et des propriétés techniques.

Aucune donnée personnelle, confidentielle ou issue d'un catalogue commercial privé n'est utilisée.

Aucun téléchargement de jeu de données externe n'est nécessaire pour le catalogue synthétique initial.

La provenance et les conditions d'utilisation des données sont détaillées dans [data/README.md](data/README.md).

### Ressources pédagogiques

- Dépôt du cours : https://github.com/jsboigeEPF/2026-MSMIN5IN43-Search-Symbolic-Min2
- Dépôt CoursIA : https://github.com/jsboige/CoursIA
- Notebook pédagogique : `GenAI/Texte/03c_Constrained_Decoding`.
- Notebook pédagogique : `GenAI/Texte/03_Structured_Outputs`.

Les notebooks pédagogiques servent de références pour comprendre les mécanismes de génération structurée et de décodage contraint. Le projet développe une application spécifique avec ses propres tâches, vérificateurs, tests et expériences.

### Références scientifiques et techniques

- Willard, B. T. et Louf, R. (2023). Efficient Guided Generation for Large Language Models. https://arxiv.org/abs/2307.09702
- llama.cpp : https://github.com/ggml-org/llama.cpp
- XGrammar : https://github.com/mlc-ai/xgrammar
- JSON Schema : https://json-schema.org/
- jsonschema : https://python-jsonschema.readthedocs.io/
- Lark : https://lark-parser.readthedocs.io/
- Z3 : https://github.com/Z3Prover/z3
- pytest : https://docs.pytest.org/
- pandas : https://pandas.pydata.org/docs/
- matplotlib : https://matplotlib.org/stable/
- Jupyter : https://jupyter.org/
- Streamlit : https://docs.streamlit.io/

Les références exactes du modèle LLM, les liens directs vers les notebooks pédagogiques et les licences des ressources effectivement utilisées seront complétés avant la remise finale.
