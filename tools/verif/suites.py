"""suites — toutes les suites du moteur, d'une seule commande (EX-6).

Lance chaque `data/code/tests/test_*.py` et `tests/bancs/test_*.py` dans son propre processus,
8 à la fois. Une ligne par suite, puis le bilan. Une suite qui ne vérifie rien est « muette » :
elle sort à 0 quoi qu'il arrive, c'est aussi grave qu'une rouge.

Usage, depuis la racine : python3 -B tools/verif/suites.py [mot]
  mot : ne garder que les suites dont le nom le contient (`bancs.` pour les bancs).
Sortie : 0 tout est vert, 1 dès une rouge ou une muette, 2 si aucune suite ne correspond.
"""
import ast
import os
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "data" / "code"
ECARTEES = {"tests.test_epaisseur_500ans": "écarté (Nico)"}   # jamais lancée : pas d'option pour
A_LA_FOIS = 8      # 11 Go de mémoire : au-delà, les mondes `full` ne tiennent plus ensemble
DELAI_S = 600
# 38 sections du pont à la suite, 530 s de calcul à elle seule [2027-01-01] : à 8 de front elle
# dépassait le délai commun sans rien avoir de cassé. Lancée en premier, pour ne pas finir seule.
DELAIS = {"tests.test_sim_server": 1200}
LIGNES_ROUGE = 15  # fin de sortie montrée pour une rouge


def trouver(mot=""):
    """Noms de module des suites, triés."""
    fichiers = [*CODE.glob("tests/test_*.py"), *CODE.glob("tests/bancs/test_*.py")]
    noms = (".".join(f.relative_to(CODE).with_suffix("").parts) for f in fichiers)
    return sorted(n for n in noms if mot in n)


def _fichier(module):
    base = CODE.joinpath(*module.split("."))
    return next((f for f in (base.with_suffix(".py"), base / "__init__.py") if f.is_file()), None)


def _verifie(arbre):
    """Le code contient-il un `assert`, un `raise`, un `check(` ou un `sys.exit` ?"""
    for n in ast.walk(arbre):   # l'arbre, pas le texte : un mot dans un commentaire ne vérifie rien
        if isinstance(n, (ast.Assert, ast.Raise)):
            return True
        if isinstance(n, ast.Call) and ast.unparse(n.func).split(".")[-1] in ("check", "_check"):
            return True
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "sys.exit":
            return True
    return False


def muette(module):
    """Vrai si ni la suite ni les modules de `tests` qu'elle importe ne vérifient quoi que ce soit."""
    a_lire, lus = [module], set()
    while a_lire:
        nom = a_lire.pop()
        fichier = _fichier(nom)
        if nom in lus or fichier is None:
            continue
        lus.add(nom)
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        if _verifie(arbre):
            return False
        for n in ast.walk(arbre):
            if isinstance(n, ast.Import):
                a_lire += [a.name for a in n.names if a.name.startswith("tests.")]
            elif isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "tests":
                a_lire += [n.module, *(f"{n.module}.{a.name}" for a in n.names)]
    return True


def lancer(module):
    """(état, secondes, fin de sortie) d'une suite."""
    if module in ECARTEES:
        return "écartée", 0.0, ECARTEES[module]
    debut, delai = time.monotonic(), DELAIS.get(module, DELAI_S)
    # Sortie dans un fichier et groupe à part : au délai, on tue aussi les serveurs que la suite
    # a lancés, et un petit-fils qui garderait un tuyau ouvert ne bloque pas l'outil.
    with tempfile.TemporaryFile() as sortie:
        p = subprocess.Popen([sys.executable, "-B", "-m", module], cwd=CODE, stdout=sortie,
                             stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             start_new_session=True)
        try:
            code, raison = p.wait(timeout=delai), ""
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            code, raison = p.wait(), f"délai de {delai} s dépassé"
        sortie.seek(0)
        lignes = sortie.read().decode("utf-8", "replace").splitlines()[-LIGNES_ROUGE:]
    duree = time.monotonic() - debut
    if code != 0:
        return "rouge", duree, "\n".join([*lignes, raison or f"sortie {code}"])
    return ("muette", duree, "ne vérifie rien") if muette(module) else ("verte", duree, "")


def main(mot=""):
    suites = trouver(mot)
    if not suites:
        print(f"aucune suite ne contient « {mot} »")
        return 2
    compte = {"verte": 0, "rouge": 0, "muette": 0, "écartée": 0}
    debut = time.monotonic()
    with ThreadPoolExecutor(max_workers=A_LA_FOIS) as fils:
        attendues = {fils.submit(lancer, s): s for s in sorted(suites, key=lambda s: s not in DELAIS)}
        for f in as_completed(attendues):
            etat, duree, detail = f.result()
            compte[etat] += 1
            print(f"{etat:8} {duree:6.1f} s  {attendues[f].removeprefix('tests.')}", flush=True)
            if detail:
                print("\n".join(f"    {ligne}" for ligne in detail.splitlines()), flush=True)
    print(f"Durée totale : {time.monotonic() - debut:.0f} s")
    print(f"Bilan : {compte['verte']} vertes, {compte['rouge']} rouges, "
          f"{compte['muette']} muettes, {compte['écartée']} écartées")
    return 1 if compte["rouge"] or compte["muette"] else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
