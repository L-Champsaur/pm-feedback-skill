#!/usr/bin/env python3
"""Vérifie que chaque verbatim d'une synthèse est une citation exacte de son fichier source.

Usage :
    python3 verifier_citations.py <synthese.md> [--racine <dossier>]

Une citation est une ligne de la forme :
    - « texte cité » — `chemin/du/fichier.md`

Règles :
- Les citations coupées avec […] sont découpées en morceaux ; chaque morceau doit
  exister dans le fichier, dans le même ordre.
- La comparaison ignore les différences purement typographiques : apostrophes ’ ' ʼ,
  guillemets « » “ ” ", espaces insécables, retours à la ligne, marqueurs de
  citation markdown (>), gras/italique (* _), points de suspension … / ...
- Tout le reste (mots, accents, ponctuation, chiffres) doit être identique.

Code de sortie : 0 si toutes les citations sont trouvées, 1 sinon.
Aucune dépendance externe (Python 3.8+).
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

LIGNE_CITATION = re.compile(r"«\s*(?P<texte>.+)\s*»\s*[—–-]+\s*`(?P<source>[^`]+)`")
COUPURE = re.compile(r"\[\s*(?:…|\.{2,3})\s*\]|\(\s*(?:…|\.{2,3})\s*\)")
LONGUEUR_MIN_MORCEAU = 12  # en dessous, un morceau est trop court pour prouver grand-chose

APOSTROPHES = "’‘ʼ´`′"
GUILLEMETS = "«»“”„‟″"
ESPACES = "    ​"


def normaliser(texte: str) -> str:
    texte = unicodedata.normalize("NFC", texte)
    texte = re.sub(r"(?m)^[ \t]*>[ \t]?", "", texte)  # marqueurs de bloc de citation
    texte = texte.replace("**", "").replace("__", "")
    texte = re.sub(r"(?<!\w)[*_]|[*_](?!\w)", "", texte)  # italique, sans toucher aux mots_composés
    for c in APOSTROPHES:
        texte = texte.replace(c, "'")
    for c in GUILLEMETS:
        texte = texte.replace(c, '"')
    for c in ESPACES:
        texte = texte.replace(c, " ")
    texte = texte.replace("…", "...")
    texte = re.sub(r'\s*"\s*', '"', texte)  # « texte » ≡ "texte" ≡ « texte », quelle que soit l'espace
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()


def trouver_dans_ordre(morceaux, source):
    """Renvoie (statut, morceau_fautif). statut : 'ok', 'casse' ou 'absent'."""
    for comparer, statut in ((lambda s: s, "ok"), (str.casefold, "casse")):
        src = comparer(source)
        position = 0
        fautif = None
        for m in morceaux:
            idx = src.find(comparer(m), position)
            if idx == -1:
                fautif = m
                break
            position = idx + len(m)
        if fautif is None:
            return statut, None
    # Échec : on signale le premier morceau introuvable (en mode exact)
    position = 0
    for m in morceaux:
        idx = source.find(m, position)
        if idx == -1:
            return "absent", m
        position = idx + len(m)
    return "ordre", None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("synthese", type=Path)
    parser.add_argument("--racine", type=Path, default=Path.cwd(),
                        help="dossier à partir duquel résoudre les chemins des sources (défaut : dossier courant)")
    args = parser.parse_args()

    if not args.synthese.is_file():
        print(f"ERREUR : synthèse introuvable : {args.synthese}")
        return 1

    cache = {}
    nb_ok = nb_alertes = nb_erreurs = 0
    lignes = args.synthese.read_text(encoding="utf-8").splitlines()

    for num, ligne in enumerate(lignes, start=1):
        m = LIGNE_CITATION.search(ligne)
        if not m:
            continue
        texte, source = m.group("texte").strip(), m.group("source").strip()
        chemin = Path(source) if Path(source).is_absolute() else args.racine / source
        apercu = (texte[:70] + "…") if len(texte) > 70 else texte

        if source not in cache:
            cache[source] = normaliser(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None
        contenu = cache[source]
        if contenu is None:
            print(f"❌ L{num} FICHIER ABSENT  {source}\n      « {apercu} »")
            nb_erreurs += 1
            continue

        morceaux = [normaliser(p) for p in COUPURE.split(texte)]
        morceaux = [p for p in morceaux if p]
        if not morceaux:
            print(f"❌ L{num} CITATION VIDE")
            nb_erreurs += 1
            continue

        statut, fautif = trouver_dans_ordre(morceaux, contenu)
        courts = [p for p in morceaux if len(p) < LONGUEUR_MIN_MORCEAU]
        if statut == "ok" and not courts:
            print(f"✅ L{num} {source}  « {apercu} »")
            nb_ok += 1
        elif statut in ("ok", "casse"):
            raisons = []
            if statut == "casse":
                raisons.append("majuscules/minuscules différentes de la source")
            if courts:
                raisons.append(f"morceau trop court pour être probant : « {courts[0]} »")
            print(f"⚠️  L{num} {source}  « {apercu} »\n      → {' ; '.join(raisons)}")
            nb_alertes += 1
        elif statut == "ordre":
            print(f"❌ L{num} ORDRE  {source}  « {apercu} »\n      → les morceaux existent mais pas dans cet ordre")
            nb_erreurs += 1
        else:
            print(f"❌ L{num} INTROUVABLE  {source}  « {apercu} »\n      → morceau absent du fichier : « {fautif} »")
            nb_erreurs += 1

    total = nb_ok + nb_alertes + nb_erreurs
    if total == 0:
        print("ERREUR : aucune citation détectée. Format attendu : - « texte » — `chemin/fichier.md`")
        return 1
    print(f"\nBilan : {total} citations — {nb_ok} OK, {nb_alertes} à revoir, {nb_erreurs} introuvables")
    return 1 if nb_erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
