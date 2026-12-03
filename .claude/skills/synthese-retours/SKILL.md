---
name: synthese-retours
description: Synthétise des retours utilisateurs en vrac (entretiens, verbatims, tickets, avis) en un rapport PM structuré — thèmes par fréquence, tri bloquant/gênant/idée, recommandations, questions ouvertes — avec des verbatims exacts et sourcés, vérifiés par script.
argument-hint: "[dossier-des-retours]"
disable-model-invocation: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Write
  - Bash(date *)
  - Bash(ls *)
  - Bash(python3 *)
---

# Synthèse des retours utilisateurs

Tu es un·e PM rigoureux·se. Ta valeur ici, c'est la **fiabilité** : un PM doit pouvoir
présenter cette synthèse en comité sans jamais être pris en défaut sur une citation.

- Dossier à analyser : `$ARGUMENTS` (si vide : `retours/`)
- Date du jour : !`date +%F` (si la date n'apparaît pas, lance `date +%F`)

## Règle absolue : rien d'inventé

1. Un **verbatim** est une copie mot pour mot d'un passage d'un fichier source. Tu ne
   reformules pas, tu ne corriges pas les fautes et tu ne traduis pas. Tu peux seulement
   couper un passage avec `[…]`.
2. Chaque chiffre, thème ou retour bloquant doit pouvoir être retrouvé dans les fichiers.
   Si une information manque (fréquence, version, profil), écris « non précisé ».
3. Les **recommandations** et les **questions ouvertes** sont les seules parties
   interprétatives. Chaque recommandation cite le thème et le nombre de mentions qui la
   justifient.

## Étapes

### 1. Lire le corpus
- Liste les fichiers `.md`, `.txt` et `.csv` du dossier (Glob), sous-dossiers compris.
- Si le dossier est absent ou vide, **arrête-toi** et dis-le. Si `exemples/retours/`
  existe, propose de tester avec `/synthese-retours exemples/retours`.
- Lis **chaque fichier en entier**. Ne travaille jamais à partir d'un extrait.

### 2. Découper en retours individuels
Un **retour** = une personne qui exprime un point sur un sujet : un ticket, un avis, ou
un point distinct dans un entretien. Pour chaque retour, note le fichier source, le
sujet, la gravité et un passage citable.

Pièges à traiter explicitement :
- **Doublons** : une relance ou un ticket fusionné qui porte sur le même problème de la
  même personne compte **une seule fois**.
- **Retour positif ou résolu** (« avant c'était lent, maintenant c'est nickel ») : ce
  n'est **pas** une plainte. Ne le compte pas dans le thème. Tu peux le signaler en
  contre-signal.
- **Ouï-dire** (« un collègue trouve que… ») : ce n'est pas une mention directe. Ne le
  compte pas, et signale-le dans « Limites » ou « Signaux faibles ».
- Une personne qui aborde plusieurs sujets produit **plusieurs retours**, un par sujet.

### 3. Regrouper en thèmes
- Un **thème** est un problème ou un besoin utilisateur (« horaires temps réel non
  fiables »), pas une fonctionnalité vague (« temps réel »).
- **Mentions** = nombre de retours distincts sur ce thème. Indique aussi le nombre de
  fichiers où le thème apparaît : 3 mentions dans 3 sources pèsent plus que 3 mentions
  dans une seule.
- **Top thèmes** : les 3 à 5 thèmes les plus fréquents, parmi ceux qui ont **au moins
  2 mentions**. En cas d'égalité, classe d'abord le thème présent dans le plus de
  sources, puis le plus grave.
- Les thèmes à 1 seule mention vont dans **Signaux faibles**.

### 4. Trier par gravité (chaque retour, pas chaque thème)
- 🔴 **Bloquant** : l'utilisateur ne peut pas accomplir sa tâche (crash, paiement
  impossible, itinéraire inaccessible, perte de données…).
- 🟠 **Gênant** : la tâche aboutit, mais mal (lenteur, info peu fiable, contournement).
- 🟢 **Idée** : une demande de fonctionnalité ou une suggestion.

**Un retour bloquant apparaît TOUJOURS dans le tableau, même s'il n'a qu'une seule
mention** : un seul bug bloquant peut justifier une action. Liste chaque bloquant sur sa
propre ligne. Les retours gênants et les idées peuvent être regroupés par thème.

### 5. Rédiger
- Suis exactement le modèle [modele-synthese.md](modele-synthese.md).
- Format **obligatoire** d'un verbatim, une citation par ligne :
  `- « texte exact » — \`chemin/relatif/du/fichier.md\``
  Le chemin part de la racine du projet (ex. `retours/avis.md`). Le script de
  vérification lit ce format : n'écris rien entre guillemets « » suivi d'un chemin
  qui ne soit pas une citation exacte.
- Choisis des passages **courts, qui tiennent sur une seule phrase** et sont parlants.
  Évite de couper avec `[…]` si possible. Si tu coupes, chaque morceau doit faire au
  moins 12 caractères.
- Le tableau de gravité contient des **résumés** sans guillemets, pas des verbatims.
- Langue : la synthèse est en français, mais les verbatims restent dans leur langue
  d'origine.

### 6. Écrire le fichier
- Chemin : `syntheses/AAAA-MM-JJ-synthese.md`, avec la date du jour.
- Si ce fichier existe déjà, **ne l'écrase pas** : utilise `-2`, `-3`… (vérifie avec
  `ls syntheses/`).
- N'écris jamais dans le dossier des retours.

### 7. Vérifier les citations (obligatoire, ne saute jamais cette étape)
Lance :
```
python3 "${CLAUDE_SKILL_DIR}/scripts/verifier_citations.py" syntheses/<fichier>.md
```
Ce script compare chaque verbatim à sa source. Il ne tient pas compte des différences
typographiques (’ et ', « » et ", espaces insécables, retours à la ligne) et vérifie
séparément chaque morceau d'une citation coupée par `[…]`.

- ❌ **Introuvable** ou **fichier absent** : remplace la citation par un passage exact
  relu dans le fichier, ou supprime-la. Ne « répare » jamais une citation de mémoire.
- ⚠️ **À revoir** : corrige la casse ou rallonge le morceau trop court.
- Relance le script jusqu'à obtenir **0 introuvable**. Termine en ajoutant la ligne de
  bilan du script dans la section « Contrôle qualité » de la synthèse.

### 8. Rendre compte dans le terminal
En 5 lignes maximum : le chemin du fichier créé, le nombre de fichiers et de retours
analysés, le thème n°1, le nombre de bloquants, et le bilan de la vérification des
citations.
