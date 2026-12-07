# ConstrainAI — génération structurée sous contraintes

**Projet G1 · EPF IA II · branche `groupe-constrainai`**
Équipe : [@Yousra-ai-dotcom](https://github.com/Yousra-ai-dotcom), [@adamazouzi](https://github.com/adamazouzi), [@aya-aitelcadi](https://github.com/aya-aitelcadi).

ConstrainAI compare quatre façons de faire produire à un petit modèle de langage une réponse exploitable par un programme. Une réponse bien formée est-elle aussi fidèle à la demande et correcte pour le métier ? Le projet répond expérimentalement à cette question sur trois tâches complémentaires, avec **Qwen2.5-1.5B-Instruct Q4_K_M**, servi localement par llama.cpp.

Le code des trois tâches, les expériences, le benchmark hors ligne, le notebook et les cinq pages Streamlit sont opérationnels. Les **slides finales restent à préparer** séparément ; le dossier n’est donc pas encore un rendu complet. Aucun poids de modèle n’est inclus.

## Trois tâches, quatre méthodes

| Tâche | Entrée et sortie | Vérification indépendante | Prompt final |
|---|---|---|---|
| T1 JSON | Description → objet produit, sans enrichissement | JSON Schema ; fidélité aux dix champs de référence après génération | V3 `json-extract-v3` |
| T2 DSL | Recherche → requête dans un mini-langage | Lark et exécution sur le catalogue ; résultats et conditions logiques | V3 |
| T3 Z3 | Besoin et exigences publiques → configuration ou refus `no_solution` | Contraintes de budget, stock, matériel et connectique ; faisabilité Z3 | V1 |

| Méthode | Principe | Limite |
|---|---|---|
| M1 — Génération par prompt simple | Consignes textuelles | Aucune garantie de forme |
| M2 — Sorties structurées | JSON Schema envoyé au serveur | Le schéma n’impose pas la fidélité sémantique ; T2 utilise une enveloppe JSON |
| M3 — Décodage guidé par grammaire | Grammaire GBNF envoyée au serveur | La forme ne garantit pas les contraintes métier |
| M4 — Post-validation et nouvelles tentatives | Validation opérationnelle et correction générique, trois tentatives au total | Aucun accès aux réponses attendues ; une réponse acceptée peut rester sémantiquement fausse |

Les réponses de référence sont réservées à l’évaluation ultérieure. Les entrées du moteur sont assainies ; T3 conserve seulement ses exigences publiques. Les réponses brutes, y compris les balises Markdown et erreurs, ne sont pas nettoyées.

## Résultats mesurés

**15 expériences, 936 évaluations réelles**, conservées avec leurs tentatives. La comparaison principale épingle explicitement trois Full ; elle ne choisit jamais la dernière expérience par date :

| Tâche | Expérience finale | Périmètre principal par méthode | Cas particuliers par méthode |
|---|---|---:|---:|
| T1 | `json_full_20261206T133044Z` | 30 | 0 |
| T2 | `t2_full_20261204T171906Z` | 28 recherches | 2 demandes de clarification |
| T3 | `t3_full_20261205T235341Z` | 28 exigences valides | 2 exigences invalides |

Cela représente **360 évaluations finales : 344 principales et 16 particulières**. Les coûts incluent les 30 cas de chaque tâche et méthode, exclusions comprises.

Dans le tableau suivant, les valeurs sont dans l’ordre **M1 / M2 / M3 / M4** :

| Tâche | Syntaxe valide | Validité opérationnelle | Réussite sémantique stricte |
|---|---|---|---|
| T1, n = 30 | 25 / 30 / 30 / 26 | 25 / 30 / 30 / 26 | 1 / 2 / 2 / 1 |
| T2, n = 28 | 28 / 21 / 28 / 28 | 28 / 21 / 28 / 28 | 23 / 19 / 23 / 23 |
| T3, n = 28 | 17 / 28 / 28 / 13 | 6 / 8 / 8 / 6 | 6 / 8 / 8 / 6 |

T3 : configurations correctes sur 18 demandes faisables = **0 / 1 / 2 / 0** ; refus justifiés sur 10 demandes infaisables = **6 / 7 / 6 / 6**. Ces deux résultats doivent être lus séparément. V3 améliore la syntaxe et certaines configurations, mais dégrade les refus ; V1 a été retenue pour la tâche complète. V2 est une expérience négative documentée.

Les 360 évaluations finales représentent **417 appels LLM et 301 431 tokens**. Aucune moyenne sémantique globale n’est calculée : T1 mesure l’extraction de champs, T2 des requêtes et T3 des configurations/refus. Les scores partiels et leurs dénominateurs restent disponibles, ainsi que les hallucinations, le F1 conditionnel, les faux refus et les valeurs inconnues.

Voir [les résultats globaux](reports/BENCHMARK_RESULTS.md), les rapports détaillés [T1](docs/T1_RESULTS.md), [T2](docs/T2_RESULTS.md), [T3](docs/T3_RESULTS.md) et [les définitions du benchmark](docs/BENCHMARK.md). Les récupérations M4 sont distinguées en opérationnelles et sémantiques ; M4 n’a récupéré aucun cas dans les expériences T3.

## Installation et consultation hors ligne

Python **3.10** est l’environnement vérifié. Depuis ce dossier :

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Aucun serveur LLM n’est nécessaire pour ces commandes :

```sh
python -m pytest -q
python -m src.benchmark
python -m src.benchmark --history
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Ouvrir http://127.0.0.1:8501. Les cinq pages sont **Vue d’ensemble**, **Démonstration interactive**, **Expérimentations**, **Analyse comparative** et **Méthodologie**. Les archives, graphiques, filtres et preuves fonctionnent sans le modèle ; seuls les boutons de génération demandent un serveur. En soutenance, le [scénario de démonstration](docs/DEMO_SCRIPT.md) prévoit ce mode hors ligne.

Le guide [INSTALLATION.md](docs/INSTALLATION.md) décrit également `.env`, llama.cpp, l’acquisition du GGUF, le serveur, les paramètres explicites de T2 et les limites de reproduction historique. `.env.example` reste sans valeurs ni secrets. Les valeurs vides de l’adresse et du modèle reprennent désormais les valeurs locales par défaut, sans changer les paramètres de génération.

## Benchmark, notebook et figures

```sh
# Le dossier de sortie doit être nouveau : aucun écrasement.
python -m src.benchmark --history --output outputs/analyse_livraison
python -m jupyter nbconvert --to notebook --execute   --ExecutePreprocessor.timeout=300 --inplace notebooks/benchmark_analysis.ipynb
```

Le benchmark vérifie les empreintes, audits et agrégats des archives ; il refuse les archives absentes, incomplètes ou incohérentes. Les exports JSON, JSONL et CSV conservent les inconnues, tentatives et provenances. Le notebook utilise la même source, présente les onze sections d’analyse et exporte [15 figures PNG/SVG](reports/figures/README.md). Sa réexécution régénère ces figures dérivées, jamais les archives expérimentales.

## Architecture et tests

```text
src/llm.py, methods.py   client et quatre méthodes partagées
src/tasks/, validators/         tâches et vérifications indépendantes
data/, src/grammars/                catalogue synthétique, cas, schémas, grammaires
src/analysis/, benchmark.py     adaptateurs d’archives, métriques et export hors ligne
src/ui/, app.py                 interface Streamlit et démonstration
results/                        preuves expérimentales protégées
notebooks/, reports/figures/    analyse reproductible et figures de présentation
```

Voir [l’architecture](docs/ARCHITECTURE.md), [la documentation de l’interface](docs/STREAMLIT.md) et les spécifications [JSON](docs/TASK_JSON.md), [DSL](docs/TASK_DSL.md), [Z3](docs/TASK_Z3.md).

**519 tests** couvrent notamment les quatre méthodes avec des clients simulés, les validateurs, les cas limites, la séparation des références, les erreurs, les audits, le benchmark hors ligne, la configuration et les cinq pages Streamlit. Ils n’appellent pas de LLM réel. Commande complète : `python -m pytest -q`. Le [rapport de finalisation](reports/FINALISATION.md) consigne les vérifications effectivement exécutées et leurs limites.

## Limites scientifiques et techniques

- Les prompts V2/V3 ont été conçus après observation des résultats précédents : ce sont des expériences de développement, **pas une évaluation indépendante**. Les cas complémentaires au Smoke ne constituent pas un jeu de test indépendant.
- Un seul petit modèle, une quantification et un catalogue synthétique de taille limitée ont été étudiés. La génération contrainte améliore surtout la forme ; la fidélité et le raisonnement métier restent fragiles.
- Les scores T1, T2 et T3 ont des définitions différentes. Le F1 T2 est conditionnel aux requêtes analysables ; les coûts comprennent les cas exclus des conclusions principales. Un résultat Z3 `unknown` n’est jamais une preuve de validité.
- Les latences sont descriptives : ordre, cache, charge et compilation serveur ne sont pas contrôlés. Les tokens sont ceux remontés par le serveur ; les valeurs inconnues ne deviennent pas zéro.
- Le premier Smoke T2 V1 conserve ses prompts exacts par tentative, mais pas de copie autonome complète du gabarit et du runner. L’empreinte historique des poids et la commande exacte de démarrage du serveur n’ont pas été archivées ; une reproduction bit à bit n’est pas garantie.
- L’interface ne déduit pas automatiquement les exigences structurées Z3 du texte libre. Les nouvelles générations de démonstration sont conservées en session, pas ajoutées aux archives.

## Contributions et assistance IA

| Compte | Contributions |
|---|---|
| @adamazouzi | Implémentation initiale de T1 JSON : extraction, schéma, grammaire, validateur et benchmark |
| @Yousra-ai-dotcom | T2 DSL, moteur partagé M1–M4 ; corrections et campagnes T1, intégration des trois tâches, benchmark, notebook, interface, documentation et vérifications |
| @aya-aitelcadi | T3 configuration Z3 : tâche, contraintes, grammaire, cas, tests, runner et documentation initiale |

Les historiques des trois PR internes et des commits préservent ces contributions. Les campagnes T3 et leur finalisation ont également été vérifiées avec @Yousra-ai-dotcom. Les comptes de commits ne mesurent pas la quantité de travail.

**Assistance IA déclarée :** ChatGPT/Codex a aidé à concevoir, expliquer, corriger et tester le code, analyser les résultats, rédiger la documentation et harmoniser l’interface. Les décisions de protocole et de sélection des prompts ont été validées par l’équipe via @Yousra-ai-dotcom ; les résultats proviennent des archives réelles, pas de chiffres générés par l’assistant. Le groupe doit relire les changements et pouvoir les expliquer en soutenance.

## Licences, références et livraison

Le code, la documentation originale et les données synthétiques du groupe sont sous [licence MIT](LICENSE), conformément à l’accord transmis par @Yousra-ai-dotcom ; la notice MIT amont est conservée. Les modèles et bibliothèques conservent leurs licences propres : voir [LICENCES.md](docs/LICENCES.md) et [REFERENCES.md](docs/REFERENCES.md).

La [proposition locale de PR professeur #4](reports/PR_PROFESSEUR.md) respecte le modèle officiel et laisse les exigences non satisfaites décochées. Aucune publication GitHub n’est effectuée par ces vérifications. Les slides finales et la confirmation administrative des horaires/modalités de dépôt restent à traiter avant soumission.
