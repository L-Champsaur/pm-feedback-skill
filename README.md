# pm-feedback-skill

Un skill [Claude Code](https://code.claude.com/docs/en/skills) qui transforme des retours utilisateurs en vrac (notes d'entretien, verbatims, tickets support, avis store) en **synthèse PM structurée**. Il ne demande ni clé API, ni dépendance, ni configuration.

```
/synthese-retours
```

produit `syntheses/AAAA-MM-JJ-synthese.md` avec :

- les **3 à 5 thèmes principaux**, triés par fréquence (nombre de mentions et nombre de sources), avec 1 à 2 verbatims sourcés pour chacun ;
- un **tri par gravité** 🔴 bloquant / 🟠 gênant / 🟢 idée. Un bloquant apparaît toujours, même s'il n'est cité qu'une fois ;
- **3 recommandations** concrètes et les **questions ouvertes** ;
- les signaux faibles et les limites du corpus.

👉 Exemple de résultat : [`exemples/syntheses/2026-12-03-synthese.md`](exemples/syntheses/2026-12-03-synthese.md), généré à partir de 3 fichiers fictifs sur une app de métro.

## Rien d'inventé : chaque citation est vérifiée

Un modèle de langage peut reformuler une citation sans le signaler. Le skill termine donc **toujours** par un script ([`verifier_citations.py`](.claude/skills/synthese-retours/scripts/verifier_citations.py), en Python pur) qui recherche chaque verbatim dans son fichier source :

- les citations coupées par `[…]` sont vérifiées morceau par morceau, dans l'ordre ;
- les différences typographiques sont ignorées : apostrophes `’` et `'`, guillemets `« »` et `"`, espaces insécables, retours à la ligne ;
- tout le reste doit être identique, mot pour mot.

Claude corrige les citations introuvables jusqu'à ce que le bilan affiche **0 introuvable**. Ce bilan est reproduit en bas de chaque synthèse.

## Utilisation

1. Cloner le repo et ouvrir Claude Code à sa racine : `claude`
2. Déposer les retours dans `retours/` (`.md`, `.txt` ou `.csv`, sans format imposé).
3. Taper `/synthese-retours`. Pour analyser un autre dossier : `/synthese-retours chemin/du/dossier`

Pour essayer sans vos propres données : `/synthese-retours exemples/retours`

## Confidentialité

`retours/` et `syntheses/` sont dans le `.gitignore`. Vous pouvez y mettre de vrais retours utilisateurs, ils ne seront jamais poussés sur GitHub. Seules les données **fictives** de `exemples/` sont versionnées.

## Structure

```
.claude/skills/synthese-retours/
├── SKILL.md                    # la marche à suivre que Claude applique
├── modele-synthese.md          # le format de sortie
└── scripts/verifier_citations.py
exemples/                       # données fictives et synthèse d'exemple (versionnées)
retours/    syntheses/          # vos données réelles (ignorées par Git)
```

## Limites

- Le script vérifie les **citations**, pas les **comptages** : les nombres de mentions restent à relire.
- La qualité du regroupement en thèmes dépend du modèle. Sur un petit corpus, les fréquences indiquent une tendance, pas un volume.
- Les fichiers sont lus en entier, ce qui convient à quelques dizaines de fichiers, pas à des milliers de tickets.
