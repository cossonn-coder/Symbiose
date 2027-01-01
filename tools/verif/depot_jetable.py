"""depot_jetable — un faux dépôt, avec son faux epic, pour tester NOS OUTILS (DEC-25).

Un test d'outil ne se joue jamais sur le vrai dépôt : il en monte un petit, lance l'outil
dessus et lit sa sortie.

    import subprocess, sys, tempfile
    from depot_jetable import couper_effet, depot_jetable

    FAUX = '''
    from pathlib import Path
    from verdict import moteur_vise, rendre
    effet = int((Path(moteur_vise()) / "effet.txt").read_text())
    rendre("EX-1", "passe" if effet == 1 else "échoue", f"effet {effet}", (42,), "sans monde", "aucune")
    '''   # dans un vrai test : sans retrait, c'est un fichier Python entier

    with tempfile.TemporaryDirectory() as d:
        epic = depot_jetable(d, ["sprint_un"],
                             [{"id": "EX-1", "phrase": "L'effet est là", "sprint": "sprint_un"}],
                             {"ex_bon.py": FAUX}, {"EX-1": couper_effet()})
        r = subprocess.run([sys.executable, "-B", "tools/verif/verdict.py", str(epic)],
                           cwd=d, capture_output=True, text=True)

Ici `cwd=d` lance la COPIE de l'outil, venue de `racine_visee()` : elle prend d'office le
faux moteur. Lancé depuis `racine_visee()`, `verdict.py` viserait le vrai jeu : lui ajouter
`--moteur <d>/data/code`.
"""
import os
import shutil
import subprocess
from pathlib import Path

from verdict import racine_visee

EPIC = "sprints/meta/essai/epic_essai"
# De quoi être jugée recevable par `controle.py exigences` ; chaque champ se remplace.
CHAMPS = {"Sert": "UC-1", "Genre": "nouveauté", "Preuve": "machine",
          "Observer": "le nombre écrit dans le fichier de l'effet", "Où": "`effet.txt` du faux moteur",
          "Monde": "sans monde, faux epic jetable", "Graines": "42", "Durée": "0 semaine",
          "Seuil": "effet = 1", "État": "à tester"}


def couper_effet():
    """Le patch qui coupe le faux effet : `data/code/effet.txt` passe de 1 à 0."""
    sans_fin = "\\ No newline at end of file\n"
    return ("diff --git a/data/code/effet.txt b/data/code/effet.txt\n"
            "--- a/data/code/effet.txt\n+++ b/data/code/effet.txt\n"
            f"@@ -1 +1 @@\n-1\n{sans_fin}+0\n{sans_fin}")


def _git(depot, *args):
    # Ni réglage de la machine (signature, crochets) ni variable GIT_* héritée : elles
    # pourraient faire écrire git dans un autre dépôt que celui-ci.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    return subprocess.run(["git", "-C", str(depot), *args], env=env, check=True,
                          capture_output=True, text=True).stdout.strip()


def _commiter(depot, message):
    _git(depot, "add", "-A")
    _git(depot, "commit", "-q", "-m", message)
    return _git(depot, "rev-parse", "HEAD")


def _bloc(titre, champs):
    return f"### {titre}\n" + "".join(f"- **{n}** : {v}\n" for n, v in champs.items()) + "\n"


def _ecrire(dossier, fichiers):
    dossier.mkdir()
    for nom, texte in fichiers.items():
        if Path(nom).name != nom:   # « ../x » sortirait du dépôt jetable
            raise ValueError(f"nom de fichier seul attendu : {nom!r}")
        (dossier / nom).write_text(texte, "utf-8")


def depot_jetable(dossier, sprints, exigences, tests, coupures=None):
    """Monte le faux dépôt dans `dossier` (vide ou absent) et rend le chemin de son epic.

    sprints    noms dans l'ordre : ["sprint_un", "sprint_deux"], tous « à faire ». Pour un
               autre état ou une dépendance, réécrire ensuite `00_epic.md` de l'epic rendu ;
    exigences  [{"id": "EX-1", "phrase": …, "sprint": "sprint_un"}], plus les champs à
               remplacer, par leur nom : {"Genre": "non-régression", "Graines": "42, 7"} ;
    tests      {"ex_bon.py": source}, écrits dans `verif/` ;
    coupures   {"EX-1": texte du patch}, écrits dans `coupures/EX-1.patch`.

    Contenu : `tools/verif/` copié de `racine_visee()` ; `data/code/effet.txt`, qui vaut
    « 1 », le faux moteur. Deux commits : le jeu de départ, celui que cite la ligne
    « Départ » de l'epic, puis l'epic.
    """
    dossier = Path(dossier).resolve()
    if dossier.exists() and any(dossier.iterdir()):
        raise ValueError(f"dossier non vide : {dossier}")
    shutil.copytree(racine_visee() / "tools/verif", dossier / "tools/verif",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (dossier / "data/code").mkdir(parents=True)
    (dossier / "data/code/effet.txt").write_text("1")
    _git(dossier, "init", "-q", "-b", "main")
    # Identité locale : les commits que le test ajoute ensuite marchent aussi.
    _git(dossier, "config", "user.name", "Essai")
    _git(dossier, "config", "user.email", "essai@exemple.invalid")
    depart = _commiter(dossier, "Jeu de départ")

    epic = dossier / EPIC
    epic.mkdir(parents=True)
    blocs, servent = [], []
    for e in exigences:
        propres = {n: v for n, v in e.items() if n not in ("id", "phrase", "sprint")}
        champs = {"Sprint": f"`{e['sprint']}`", **CHAMPS, **propres}
        blocs.append(_bloc(f"{e['id']} — {e['phrase']}", champs))
        if "UC-1" in champs["Sert"]:
            servent.append(e["id"])
    lignes = "".join(f"| `{s}` | `sprints/meta/essai/{s}/` | à faire | |\n" for s in sprints)
    (epic / "00_epic.md").write_text(
        f"# EPIC ESSAI — état\n**Départ** : `{depart}`\n\n## Sprints, dans l'ordre\n"
        f"| Sprint | Dossier | État | Commit de départ |\n|---|---|---|---|\n{lignes}", "utf-8")
    (epic / "01_cahier_des_charges.md").write_text("# Cahier des charges\n\n" + _bloc(
        "UC-1 — J'essaie un outil", {"Situation": "un faux dépôt", "Nico fait": "il lance l'outil",
                                     "Nico voit": "sa réponse", "Exigences": ", ".join(servent)}), "utf-8")
    (epic / "02_exigences.md").write_text("# Exigences\n\n" + "".join(blocs), "utf-8")
    _ecrire(epic / "verif", tests)
    _ecrire(epic / "coupures", {f"{ex}.patch": texte for ex, texte in (coupures or {}).items()})
    _commiter(dossier, "Epic d'essai")
    return epic
