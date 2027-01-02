"""Aides partagées par les tests de l'epic outils (pas un test : rien n'est jugé ici)."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path

from client_pont import DOSSIER_RUNS, RACINE, PontErreur, _empreinte
from verdict import racine_visee, rendre

DEPART = "ababa2e2"   # jeu d'avant l'epic : le commit qu'annonçait `init` à la ligne de base


def jeu_de_depart(commit=DEPART):
    """Copie du moteur d'avant l'epic (ou de `commit`), hors du dépôt. On la JOUE par son pont, on ne la lit pas."""
    DOSSIER_RUNS.mkdir(exist_ok=True)
    cible = DOSSIER_RUNS / f"depart_{commit}"
    if not cible.exists():
        provisoire = Path(tempfile.mkdtemp(dir=DOSSIER_RUNS))
        r = subprocess.run(["git", "-C", str(RACINE), "archive", "-o", str(provisoire / "jeu.tar"),
                            commit, "data/code"], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"jeu de départ introuvable : {r.stderr.strip()}")
        with tarfile.open(provisoire / "jeu.tar") as t:
            t.extractall(provisoire, filter="data")
        try:
            provisoire.rename(cible)
        except OSError:      # un autre test l'a posée entre-temps
            pass
    return cible / "data/code"


def memo(moteur, cle, calcul):
    """Résultat d'une longue partie, gardé sur disque : refait d'office si le code du jeu OU
    le test qui la joue change. `calcul` rend du JSON."""
    source = Path(sys.argv[0]).read_bytes() + Path(__file__).read_bytes()
    h = hashlib.sha256(json.dumps([_empreinte(Path(moteur).resolve()), cle]).encode() + source)
    chemin = DOSSIER_RUNS / f"memo_{h.hexdigest()[:20]}.json"
    if chemin.exists():
        return json.loads(chemin.read_text())
    resultat = json.loads(json.dumps(calcul()))
    DOSSIER_RUNS.mkdir(exist_ok=True)
    fd, provisoire = tempfile.mkstemp(dir=DOSSIER_RUNS)
    with os.fdopen(fd, "w") as f:
        json.dump(resultat, f)
    os.replace(provisoire, chemin)
    return resultat


def moyenne(tuiles):
    """Moyenne du jardin d'un champ rendu par `Pont.champ`."""
    v = [x for t in tuiles.values() for x in t["values"]]
    return sum(v) / len(v)


def sans_perf(snapshot):
    return {k: v for k, v in snapshot.items() if k != "perf"}


def juger(ex, graines, monde, forces, essai):
    """`essai()` rend (réussi, mesure), ou (None, mesure) pour « non observable ». Une commande que
    le pont ne connaît pas encore = « non observable » ; toute autre erreur du pont = « échoue »."""
    try:
        ok, mesure = essai()
    except PontErreur as e:
        ok, mesure = (None if "inconnu" in str(e) else False), f"le pont répond : {str(e)[:200]}"
    verdict = "non observable" if ok is None else "passe" if ok else "échoue"
    rendre(ex, verdict, mesure, graines, monde, forces)


# ── outils ─────────────────────────────────────────────────────────────────
def environnement(**plus):
    """Celui d'un appel à la main : ni le PYTHONPATH ni la graine neuve de la vérification."""
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "SYMBIOSE_GRAINE_NEUVE")}
    return {**env, "PYTHONDONTWRITEBYTECODE": "1", **plus}


def outil(chemin, *args, racine=None, attente=120, **env):
    """(code, sortie et erreurs mêlées) d'un outil Python lancé depuis `racine` (le dépôt visé)."""
    racine = Path(racine or racine_visee())
    if not (racine / chemin).is_file():
        return None, f"{chemin} n'existe pas"
    try:
        r = subprocess.run([sys.executable, "-B", chemin, *map(str, args)], cwd=racine, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=attente,
                           env=environnement(**env))
    except subprocess.TimeoutExpired:
        return -1, f"toujours en marche après {attente} s"
    return r.returncode, r.stdout


def json_de(sortie):
    """La dernière ligne JSON d'une sortie, ou {}."""
    for li in reversed(sortie.splitlines()):
        if li.startswith("{"):
            try:
                return json.loads(li)
            except ValueError:
                pass
    return {}


def resume(sortie, n=160):
    """La fin d'une sortie, sur une ligne et sans barre qui casserait le tableau des verdicts."""
    return " / ".join(sortie.split("\n"))[-n:].replace("|", "¦").strip()


def tableau(sortie):
    """Les tableaux Markdown d'une sortie : une liste de {colonne: cellule}."""
    lignes, tetes = [], None
    for li in sortie.splitlines():
        if not li.startswith("|"):
            tetes = None
            continue
        cellules = [c.strip() for c in li.strip().strip("|").split("|")]
        if tetes is None:
            tetes = cellules
        elif not set("".join(cellules)) <= set("-: "):
            lignes.append(dict(zip(tetes, cellules)))
    return lignes


def bilan(points):
    """(tout bon, phrase) à partir de {ce qu'on attend: vrai ou faux}."""
    rates = [nom for nom, ok in points.items() if not ok]
    return not rates, (f"{len(points) - len(rates)}/{len(points)} points tenus"
                       + (f" ; manque : {' ; '.join(rates)}" if rates else ""))


class Ecriture(threading.Thread):
    """Ajoute une ligne par seconde à un fichier, tant qu'on ne l'arrête pas."""
    def __init__(self, fichier, ligne):
        super().__init__(daemon=True)
        self.fichier, self.ligne, self.fin = fichier, ligne, threading.Event()

    def run(self):
        while not self.fin.wait(1):
            with open(self.fichier, "a") as f:
                f.write(self.ligne(time.time()) + "\n")
