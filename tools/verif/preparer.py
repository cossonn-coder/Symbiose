#!/usr/bin/env python3
"""preparer — ce que `/verifier` donne au testeur après un sprint : le jeu de départ et une
graine que le codeur n'a pas vue.

    python3 -B tools/verif/preparer.py <dossier-epic> <sprint>

Une ligne JSON : {"depart": dossier, "commit_depart": commit, "graine": n}.
  depart   copie du jeu et des outils au commit de la ligne **Départ** de `00_epic.md` ; gardée
           hors du dépôt et réutilisée ;
  graine   tirée du dernier commit et du nom du sprint : le codeur ne peut pas la connaître
           avant d'avoir commité, et le même commit redonne la même.
Sortie 0, ou 2 si c'est impossible (travail non commité, sprint ou départ inconnu).
"""
import hashlib
import io
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from client_pont import DOSSIER_RUNS   # noqa: E402
from exigences import lire_epic   # noqa: E402
from releve_epic import depart, git   # noqa: E402

VISES = ("data/code", "tools")


def copie_de_depart(commit):
    cible = DOSSIER_RUNS / f"depart_{commit}"
    # Sans `tools`, c'est une copie posée par un test d'avant cet outil : à refaire.
    if all((cible / d).is_dir() for d in VISES):
        return cible
    DOSSIER_RUNS.mkdir(exist_ok=True)
    archive = git("archive", commit, *VISES, brut=True)
    # Extraire à côté puis renommer : une copie coupée en route ne passe pas pour complète.
    with tempfile.TemporaryDirectory(dir=DOSSIER_RUNS) as d:
        provisoire = Path(d) / "jeu"
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(provisoire, filter="data")
        if cible.exists():
            shutil.rmtree(cible)
        provisoire.rename(cible)
    return cible


def graine_neuve(sprint):
    tirage = hashlib.sha256(f"{git('rev-parse', 'HEAD').strip()} {sprint}".encode()).hexdigest()
    return 1000 + int(tirage, 16) % 999_000   # de 1000 à 999999


def preparer(epic, sprint):
    sprints = lire_epic(epic)[2]
    if sprint not in sprints:
        raise ValueError(f"{sprint} absent du tableau des sprints : {sprints}")
    if sale := git("status", "--porcelain", "--", *VISES).rstrip():
        raise ValueError(f"changements non commités, la graine ne vaudrait rien :\n{sale}")
    commit = depart(Path(epic))
    return {"depart": str(copie_de_depart(commit)), "commit_depart": commit,
            "graine": graine_neuve(sprint)}


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        print(json.dumps(preparer(*argv), ensure_ascii=False))
    except (OSError, ValueError, SystemExit) as e:   # SystemExit : les refus de `releve_epic`
        print(f"préparation impossible : {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
