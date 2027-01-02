"""suivant — quel sprint d'un epic mener maintenant, et prévenir Nico des questions qui l'attendent.

    python3 -B tools/verif/suivant.py <dossier-epic> [--prevenir]

Une ligne JSON, tirée des tableaux de `00_epic.md` :
    {"action": "lancer", "sprint": nom}   un sprint entamé d'abord, sinon le premier « à faire » ;
    {"action": "nico", …}                 tout ce qui reste est bloqué, ou dépend d'un sprint bloqué ;
    {"action": "fini", …}                 tous les sprints sont conformes.
Sortie 0, ou 2 si le tableau ne se lit pas (dépendance inconnue, cercle, état inconnu).

`--prevenir` envoie chaque question sans réponse, une seule fois (`ntfy.py`). Un envoi raté se dit
sur la sortie d'erreur et repart à l'appel suivant : une panne de réseau n'arrête pas un epic.
"""
import argparse
import contextlib
import hashlib
import json
import sys
from graphlib import CycleError, TopologicalSorter
from http.client import HTTPException
from pathlib import Path

import ntfy
from exigences import lire_sprints, questions_en_attente

ENTAMES = ("en cours", "à vérifier", "correction", "à trier")
ETATS = ("à faire", "conforme", "bloqué", *ENTAMES)


def controler(sprints):
    """Lève ValueError, avec le nom fautif, si l'ordre des sprints ne peut pas se calculer."""
    noms = {s["nom"] for s in sprints}
    if not sprints:
        raise ValueError("aucun sprint dans le tableau « Sprints »")
    for s in sprints:
        if not s["etat"].startswith(ETATS):
            raise ValueError(f"{s['nom']} : état inconnu « {s['etat']} »")
        for d in s["depend"]:
            if d not in noms:
                raise ValueError(f"{s['nom']} dépend d'un sprint inconnu : {d}")
    try:
        TopologicalSorter({s["nom"]: s["depend"] for s in sprints}).prepare()
    except CycleError as e:
        raise ValueError("dépendances en cercle : " + " → ".join(e.args[1])) from None


def choisir(sprints):
    """La réponse de l'outil, pour des sprints déjà contrôlés."""
    conformes = {s["nom"] for s in sprints if s["etat"].startswith("conforme")}
    if len(conformes) == len(sprints):
        return {"action": "fini", "raison": "tous les sprints sont conformes"}
    prets = [s for s in sprints
             if not s["etat"].startswith(("conforme", "bloqué"))
             and conformes.issuperset(s["depend"])]
    if prets:   # `min` garde l'ordre du tableau entre deux sprints du même rang
        return {"action": "lancer",
                "sprint": min(prets, key=lambda s: not s["etat"].startswith(ENTAMES))["nom"]}
    return {"action": "nico", "raison": "rien à faire, Nico nécessaire",
            "bloques": [s["nom"] for s in sprints if s["etat"].startswith("bloqué")]}


def texte(question):
    conseil = question.get("Conseil") or "attendre ta réponse"
    message = f"Question : {question['Question']} Conseil : {conseil}"
    if not message.endswith((".", "!", "?")):
        message += "."
    if not conseil.lower().lstrip("*« ").startswith("attendre"):
        message += " Sans réponse dans 30 minutes, je suis le conseil."
    return ntfy.PROJET.sub("le jeu", message)


def prevenir(epic):
    """Envoie les questions en attente qui ne sont pas encore parties."""
    fichier = ntfy.DOSSIER / "envoyes.json"
    envoyes = json.loads(fichier.read_text()) if fichier.exists() else []
    for q in questions_en_attente(epic):
        cle = "\n".join((Path(epic).resolve().name, q.get("Sprint", "").strip("`"), q["Question"]))
        empreinte = hashlib.sha256(cle.encode()).hexdigest()
        if empreinte in envoyes:
            continue
        try:
            with contextlib.redirect_stdout(sys.stderr):   # la sortie reste une seule ligne JSON
                ntfy.dire(texte(q))
        except (SystemExit, OSError, ValueError, HTTPException) as e:
            # Seul un refus de `dire` se cite : une erreur d'adresse contiendrait le nom du canal.
            raison = e if isinstance(e, SystemExit) else type(e).__name__
            print(f"question non envoyée, {q.get('Sprint', '')} : {raison}", file=sys.stderr)
            continue
        envoyes.append(empreinte)   # après l'envoi réussi, jamais avant
        fichier.write_text(json.dumps(envoyes))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("epic")
    p.add_argument("--prevenir", action="store_true")
    a = p.parse_args()
    try:
        sprints = lire_sprints(a.epic)
        controler(sprints)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    if a.prevenir:
        try:
            prevenir(a.epic)
        except (OSError, ValueError) as e:
            print(f"envoyes.json illisible, rien envoyé : {type(e).__name__}", file=sys.stderr)
    print(json.dumps(choisir(sprints), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
