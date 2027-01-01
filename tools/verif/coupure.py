"""coupure — un test voit-il vraiment ce qu'il dit voir ? On coupe la nouveauté, il doit échouer.

Appelé par `verdict.py --sprint S --coupures`. Pour chaque nouveauté de preuve machine du sprint,
le codeur a laissé `<epic>/coupures/<EX>.patch`, le plus petit changement qui retire l'effet. On
l'applique à une COPIE jetable du jeu et des outils, puis on y relance le fichier de test qui a
rendu le verdict : rouge, il est accepté ; vert, il ne prouvait rien.
"""
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from exigences import dispense

COPIES = ("data/code", "tools")
SANS = shutil.ignore_patterns("__pycache__", "perf_dumps", "build", "dist")
A_LA_FOIS = 4   # une copie coupée rejoue ses parties : mémoire et processeur bornés


def _appliquer(patch, copie):
    """Applique le patch dans la copie ; rend la raison d'un refus, "" si tout va bien."""
    # `git apply` marche hors d'un dépôt. Mais s'il en trouve un au-dessus (un TMPDIR rangé dans
    # un dépôt), il saute sans rien dire les chemins qui n'y sont pas : on lui cache le dessus.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CEILING_DIRECTORIES"] = str(copie.parent)
    r = subprocess.run(["git", "apply", str(patch)], cwd=copie, env=env,
                       capture_output=True, text=True)
    return "" if r.returncode == 0 else " / ".join(r.stderr.splitlines()).replace("|", "¦")


def copie_coupee(patch, racine, dossier):
    """(copie du jeu et des outils rangée dans `dossier`, patch appliqué ; raison d'un refus ou "")."""
    copie = Path(dossier).resolve() / "copie"
    for d in COPIES:
        shutil.copytree(racine / d, copie / d, ignore=SANS)
    return copie, _appliquer(patch, copie)


def _couper(ex, test, patch, racine, lancer):
    """(coupure, raison) d'une exigence dont le test passe sur le jeu entier."""
    with tempfile.TemporaryDirectory(prefix="coupure_") as d:
        copie, erreur = copie_coupee(patch, racine, d)
        if erreur:
            return "refusé : le patch ne s'applique plus", erreur[:300]
        rendus, panne = lancer(test, copie / "data/code")
    v = next((v for v in rendus if v["ex"] == ex), None)
    if panne or v is None or v["verdict"] == "non observable":
        # Un test qui casse n'a pas VU la coupure : il serait rouge pour n'importe quelle panne.
        raison = "test planté" if panne else v["mesure"] if v else "aucun verdict rendu"
        return "refusé : la coupure casse le test", f"{test.name}, {raison}"
    if v["verdict"] == "passe":
        return "refusé : reste vert quand on coupe", f"{test.name}, {v['mesure']}"
    return "accepté", f"{test.name} échoue, {v['mesure']}"


def juger_coupures(epic, sprint, tableau, moteur, lancer):
    """[(EX, coupure, raison)] des nouveautés de preuve machine de CE sprint : les patches des
    sprints précédents vieillissent avec le code, on ne les rejoue pas.

    `tableau` : [(exigence, verdict)] du jeu entier ; `lancer(test, moteur)` : celui de `verdict`."""
    racine = Path(moteur).parents[1]

    def juger(ligne):
        e, v = ligne
        patch = (Path(epic) / "coupures" / f"{e['id']}.patch").resolve()
        if "Coupure" in e["champs"]:
            raison = dispense(e, "Coupure")
            return ("dispensé", raison) if raison else ("refusé : dispense sans raison", "")
        if v["verdict"] != "passe":   # déjà rouge sans rien couper : l'échec ne prouverait rien
            return "refusé : ne passe pas sur le jeu entier", f"verdict « {v['verdict']} »"
        if not patch.is_file():
            return "refusé : pas de patch", f"coupures/{patch.name} absent"
        return _couper(e["id"], v["test"], patch, racine, lancer)

    visees = [(e, v) for e, v in tableau
              if e["champs"].get("Sprint", "").strip("`") == sprint
              and e["champs"].get("Genre") == "nouveauté"
              and e["champs"].get("Preuve") == "machine"]
    with ThreadPoolExecutor(max_workers=A_LA_FOIS) as fils:
        return [(e["id"], *r) for (e, _), r in zip(visees, fils.map(juger, visees))]
