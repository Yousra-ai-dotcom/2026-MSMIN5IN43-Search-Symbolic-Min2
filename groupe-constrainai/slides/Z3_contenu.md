# Contenu proposé pour les slides T3

## Slide 1 — Un format correct ne suffit pas
`{"laptop":"L004","monitor":"M002","keyboard":"K001","mouse":"S001"}` (budget 900 €, 16 Go, écran 24")
JSON valide, conforme au schéma, mais 1480 € et trois périphériques incompatibles.
Exemple construit à la main, pas une sortie de LLM.

## Slide 2 — Architecture T3
Demande → prompt → M1/M2/M3/M4 → JSON → contrôle de structure → Z3 → verdict + erreurs.

## Slide 3 — Modèle Z3
4 variables entières ; contraintes C1 à C8 ; liaison `x_c == choix du LLM` ; C9 sur la structure.

## Slide 4 — SAT / UNSAT / UNKNOWN
Vérification (variables fixées) différente de la faisabilité (variables libres). UNKNOWN n'est jamais accepté.

## Slide 5 — Validation du vérificateur
113 tests ; comparaison à une énumération Python ; 30 cas dont 10 infaisables.

## Slide 6 — Résultats (à compléter avec les vraies mesures)

## Slide 7 — Limites
Connectique simplifiée, catalogue petit, exigences fournies structurées, M4 sans erreurs détaillées dans le moteur actuel.
