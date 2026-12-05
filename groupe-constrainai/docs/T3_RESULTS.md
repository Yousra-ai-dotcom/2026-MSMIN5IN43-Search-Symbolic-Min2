# T3 — Résultats expérimentaux

> **État : en attente des exécutions avec le vrai modèle.** Aucun chiffre ci-dessous n'est mesuré. Ne pas remplir à partir de tests simulés.

## Protocole

Voir [Z3.md](Z3.md), section « Protocole de mesure ». Séries prévues : `smoke` (CFG-001 à CFG-006, 24 évaluations) puis `full` (30 cas, 120 évaluations ; taux principaux sur 18 faisables + 10 infaisables).

| Série | Dossier | Commit du code | Remarques |
|---|---|---|---|
| smoke | à compléter | à compléter | |
| full | à compléter | à compléter | |

Si le prompt change après une série, conserver l'ancien dossier et décrire ici la modification et sa raison.

## Tableau comparatif (28 cas évaluables)

| Métrique | M1 | M2 | M3 | M4 |
|---|---:|---:|---:|---:|
| Validité syntaxique | à mesurer | | | |
| Validité structurelle | à mesurer | | | |
| Satisfaction des contraintes | à mesurer | | | |
| Configurations valides | à mesurer | | | |
| Refus justifiés / injustifiés | à mesurer | | | |
| `unknown` | à mesurer | | | |
| Score sémantique moyen (nombre de cas notés) | à mesurer | | | |
| Latence moyenne autour de `engine.run()` (ms) | à mesurer | | | |
| Latence moyenne du moteur (ms) | à mesurer | | | |
| Tokens entrée / sortie | à mesurer | | | |
| Tentatives / appels LLM | à mesurer | | | |
| Erreurs de génération | à mesurer | | | |

## Validité syntaxique et respect des contraintes

À rédiger, avec les contraintes les plus violées par méthode.

## Latence et tokens

À rédiger.

## Exemples réels

À copier depuis `REPORT.md` : configuration correcte ; JSON correct mais budget, stock ou connectique violés ; refus justifié ; refus injustifié. Si un type n'est pas observé, l'écrire.

## Efficacité des nouvelles tentatives de M4

À rédiger : exécutions relancées, récupérées, échecs après 3 tentatives, coût supplémentaire. Le retour envoyé au modèle est générique.

## Cas à exigences invalides (CFG-029, CFG-030)

À décrire séparément.

## Limites

- Exigences structurées fournies dans le prompt.
- Un seul modèle, une graine, une répétition ; 28 cas évaluables.
- Compatibilité limitée aux types de connexion ; catalogue de 16 produits.
- Cache, échauffement et charge de la machine non contrôlés.

## Recommandations

À rédiger après les mesures.
