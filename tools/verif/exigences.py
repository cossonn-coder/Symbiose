#!/usr/bin/env python3
"""exigences — lire le cahier et la table des exigences d'un epic.

Seul lecteur de ce format : le contrôle, `/verifier` et la page s'en servent.
Format (gabarits : `.claude/skills/epic/gabarits/`) : un titre `### EX-1 — phrase` ou
`### UC-1 — phrase` (pour la page, aussi AC, acteur, et DEC, décision), puis une ligne
`- **Champ** : valeur` par champ. Une valeur longue continue sur les lignes suivantes, indentées.

    python3 tools/verif/exigences.py <dossier-epic> [--sprint sprint_x]   → JSON

`--sprint` garde les exigences de ce sprint et des précédents, dans l'ordre de `00_epic.md`.
"""
import argparse
import json
import re
from pathlib import Path

TITRE = re.compile(r"^### ((?:EX|UC|AC|DEC)-\d+) — (.+)$")
CHAMP = re.compile(r"^- \*\*(.+?)\*\* : ?(.*)$")


def lire_blocs(fichier):
    """[{id, phrase, champs: {nom: valeur}}], dans l'ordre du fichier."""
    blocs, bloc, nom = [], None, None
    for ligne in Path(fichier).read_text(encoding="utf-8").splitlines():
        if ligne.startswith("#"):
            titre, bloc, nom = TITRE.match(ligne), None, None
            if titre:
                bloc = {"id": titre[1], "phrase": titre[2].strip(), "champs": {}}
                blocs.append(bloc)
        elif bloc is not None and (champ := CHAMP.match(ligne)):
            nom = champ[1]
            bloc["champs"][nom] = champ[2].strip()
        elif nom and ligne.startswith("  ") and ligne.strip():
            bloc["champs"][nom] = f"{bloc['champs'][nom]} {ligne.strip()}".strip()
        elif not ligne.strip():
            nom = None
    return blocs


def _tableau(epic, debut):
    """[{titre de colonne: cellule}] du premier tableau de la section de `00_epic.md` dont le titre
    commence par `debut`. Colonnes prises par leur titre : leur rang change d'un epic à l'autre."""
    texte = (Path(epic) / "00_epic.md").read_text(encoding="utf-8")
    texte = re.sub(r"<!--.*?-->", "", texte, flags=re.S)
    section = re.search(rf"^## {debut}.*?(?=^## |\Z)", texte, re.M | re.S)
    tableau = section and re.search(r"(?:^\|.*\n?)+", section[0], re.M)
    if not tableau:
        return []
    lignes = [[c.strip() for c in re.split(r"(?<!\\)\|", ligne)[1:]]   # « \| » : un trait dans le texte
              for ligne in tableau[0].splitlines()]
    return [dict(zip(lignes[0], cellules)) for cellules in lignes[2:]]


def lire_sprints(epic):
    """[{nom, etat, depend}] dans l'ordre du tableau « Sprints ». `depend` : les noms écrits dans
    « Dépend de » ; cellule vide ou colonne absente (vieux epics), tous les sprints qui précèdent."""
    sprints = []
    for ligne in _tableau(epic, "Sprints"):
        nom = ligne.get("Sprint", "").strip("`")
        if not re.fullmatch(r"sprint_\w+", nom):
            continue
        depend = [d.strip(" `") for d in ligne.get("Dépend de", "").split(",") if d.strip(" `")]
        sprints.append({"nom": nom, "etat": ligne.get("État", ""),
                        "depend": [d for d in depend if d != "rien"] if depend
                        else [s["nom"] for s in sprints]})
    return sprints


def questions_en_attente(epic):
    """Lignes sans réponse de « Questions à Nico » : {Sprint, Question, Conseil, Posée le, Réponse}."""
    return [q for q in _tableau(epic, "Questions à Nico")
            if q.get("Question") and not re.search(r"\w", q.get("Réponse", ""))]


def lire_epic(epic):
    """(use cases, exigences, sprints dans l'ordre) d'un dossier d'epic."""
    epic = Path(epic)
    return (lire_blocs(epic / "01_cahier_des_charges.md"), lire_blocs(epic / "02_exigences.md"),
            [s["nom"] for s in lire_sprints(epic)])


def ids(texte, prefixe):
    """Les identifiants cités dans un champ : « UC-1, UC-3 » → [UC-1, UC-3]."""
    return re.findall(rf"\b{prefixe}-\d+\b", texte)


def dispense(exigence, champ):
    """La raison d'une dispense écrite « non, <raison> » (champs Coupure, Graine neuve), ou None."""
    m = re.match(r"non, (.*\w.*)$", exigence["champs"].get(champ, ""))
    return m[1] if m else None


def jusqu_a(exigences, sprints, sprint):
    """Exigences dues une fois `sprint` fini : les siennes et toutes les précédentes."""
    if sprint not in sprints:
        raise SystemExit(f"{sprint} absent du tableau des sprints : {sprints}")
    dus = sprints[:sprints.index(sprint) + 1]
    return [e for e in exigences if e["champs"].get("Sprint", "").strip("`") in dus]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("epic")
    p.add_argument("--sprint")
    a = p.parse_args()
    cas, exigences, sprints = lire_epic(a.epic)
    if a.sprint:
        exigences = jusqu_a(exigences, sprints, a.sprint)
    print(json.dumps({"sprints": sprints, "use_cases": cas, "exigences": exigences},
                     ensure_ascii=False, indent=1))
