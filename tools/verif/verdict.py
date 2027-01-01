#!/usr/bin/env python3
"""verdict — rendre un verdict (côté test), les rassembler (côté `/verifier`).

Un test `verif/ex_*.py` vérifie une ou plusieurs exigences et appelle `rendre` pour
chacune ; `rendre` écrit une ligne JSON, que la commande ci-dessous rassemble en tableau :

    python3 tools/verif/verdict.py <dossier-epic> [--sprint S] [--moteur DOSSIER] [--base]
                                   [--graine-neuve N] [--coupures]

`--base` = ligne de base, avant le code : une nouveauté doit ÉCHOUER (sinon elle existe
déjà, ou le test ne mesure rien), une non-régression doit PASSER.
`--sprint` ne lance que les fichiers qui citent une exigence due (celles du sprint et des précédents).
`--graine-neuve` : chaque nouveauté doit aussi être jugée sur cette graine (`preparer.py`).
`--coupures` : chaque nouveauté du sprint est rejouée sans son effet (`coupure.py`).
Un verdict `refusé` ne vaut rien tel quel : le test ne dit pas ses conditions, ou n'a pas joué la
graine neuve.
Sortie 0 si tout est comme attendu, 1 sinon.
"""
import argparse
import ast
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True   # avant les imports voisins : pas de cache dans le dépôt
from client_pont import MOTEUR   # noqa: E402
from controle import _docstrings   # noqa: E402
from coupure import juger_coupures   # noqa: E402
from exigences import dispense, ids, jusqu_a, lire_epic   # noqa: E402

VERDICTS = ("passe", "échoue", "non observable")


def moteur_vise():
    """Le dossier moteur à tester : `--moteur` d'un test lancé seul, sinon le jeu."""
    p = argparse.ArgumentParser()
    p.add_argument("--moteur", default=str(MOTEUR))
    return p.parse_args().moteur


def racine_visee():
    """La racine du dépôt visé : un test y trouve l'outil à lancer,
    `racine_visee() / "tools/verif/verdict.py"`."""
    return Path(moteur_vise()).resolve().parents[1]


def graines_visees(*graines):
    """Les graines de l'exigence, plus la graine neuve de la vérification s'il y en a une."""
    neuve = os.environ.get("SYMBIOSE_GRAINE_NEUVE")
    return graines + (int(neuve),) if neuve and int(neuve) not in graines else graines


def rendre(ex, verdict, mesure, graines, monde=None, forces=None):
    """Un verdict, avec sa mesure et ses graines : jamais « passe » sans mesure.

    `monde` : le monde joué (« full », « sans monde »…). `forces` : les valeurs que le test a
    imposées au jeu, « aucune » sinon. Toujours passer les deux."""
    if verdict not in VERDICTS:
        raise ValueError(f"{ex} : verdict inconnu {verdict!r}, attendu {VERDICTS}")
    if not str(mesure).strip() or not list(graines):
        raise ValueError(f"{ex} : verdict sans mesure ou sans graine")
    print(json.dumps({"ex": ex, "verdict": verdict, "mesure": str(mesure),
                      "graines": list(graines), "monde": monde, "forces": forces},
                     ensure_ascii=False), flush=True)


def _lancer(test, moteur):
    """Verdicts d'un test, et son message s'il a planté."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": str(Path(__file__).resolve().parent)}
    r = subprocess.run([sys.executable, str(test), "--moteur", str(moteur)],
                       capture_output=True, text=True, env=env)
    lignes = [json.loads(li) for li in r.stdout.splitlines() if li.startswith('{"ex"')]
    return lignes, "" if r.returncode == 0 else f"{test.name} a planté : {r.stderr[-600:]}"


def _cites(test):
    """Les exigences citées dans les chaînes d'un test, docstrings exclues, sans l'exécuter."""
    try:
        arbre = ast.parse(test.read_text("utf-8"))
    except SyntaxError:
        return set()   # lancé quand même : il plantera, et ça se verra
    docs = _docstrings(arbre)
    return {ex for n in ast.walk(arbre) if isinstance(n, ast.Constant)
            and isinstance(n.value, str) and id(n) not in docs for ex in ids(n.value, "EX")}


def _refus(e, v, graine):
    """Pourquoi ce verdict de machine ne vaut rien tel quel, ou None."""
    for nom, cle in (("monde", "monde"), ("valeurs forcées", "forces")):
        if not v[cle] or not str(v[cle]).strip():
            return f"sans {nom}"
    if graine is not None and e["champs"].get("Genre") == "nouveauté" \
            and e["champs"].get("Preuve") == "machine" and graine not in v["graines"] \
            and not dispense(e, "Graine neuve"):
        return f"pas jugé sur la graine neuve {graine}"
    return None


def rassembler(epic, moteur, sprint=None, base=False, graine=None):
    """(lignes du tableau, alertes, tests lancés). Une alerte = quelque chose à reprendre."""
    _, exigences, sprints = lire_epic(epic)
    if sprint:
        exigences = jusqu_a(exigences, sprints, sprint)
    dues = {e["id"] for e in exigences}
    rendus, alertes, tests = {}, [], []
    for t in sorted((Path(epic) / "verif").glob("ex_*.py")):
        cites = _cites(t)
        if not cites:
            alertes.append(f"{t.name} : aucune exigence lisible, lancé au cas où")
        if not cites or cites & dues:
            tests.append(t)
    with ThreadPoolExecutor() as fils:
        for t, (lignes, panne) in zip(tests, fils.map(lambda t: _lancer(t, moteur), tests)):
            if panne:
                alertes.append(panne)
            for v in lignes:
                if v["ex"] not in dues:
                    continue
                if v["ex"] in rendus:
                    alertes.append(f"{v['ex']} : deux verdicts pour une exigence")
                rendus[v["ex"]] = {**v, "test": t}   # la coupure relance ce fichier-là
    tableau = []
    for e in exigences:
        preuve, genre = e["champs"].get("Preuve"), e["champs"].get("Genre")
        if preuve == "Nico":
            v = {"verdict": "à jouer par Nico", "mesure": "", "graines": []}
        elif e["id"] in rendus:
            v = rendus[e["id"]]
            if raison := _refus(e, v, graine):
                alertes.append(f"{e['id']} : refusé, {raison} (le test rendait « {v['verdict']} »)")
                v = {**v, "verdict": "refusé"}
        elif preuve == "image":
            # Une image se REGARDE : c'est le testeur qui rend ce verdict, à la main.
            v = {"verdict": "à juger sur image", "mesure": "", "graines": []}
        else:
            v = {"verdict": "aucun", "mesure": "", "graines": []}
            alertes.append(f"{e['id']} : aucun verdict rendu")
        attendu = "échoue" if base and genre == "nouveauté" else "passe"
        # Une donnée que le sprint doit encore ajouter ne peut pas se lire avant le code.
        if attendu == "échoue" and "à ajouter au pont" in e["champs"].get("Où", "") \
                and v["verdict"] == "non observable":
            attendu = "non observable"
        if v["verdict"] in VERDICTS and v["verdict"] != attendu:
            alertes.append(f"{e['id']} ({genre}) : {v['verdict']}, attendu {attendu}")
        tableau.append((e, v))
    return tableau, alertes, tests


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("epic")
    p.add_argument("--sprint")
    p.add_argument("--moteur", default=str(MOTEUR))
    p.add_argument("--base", action="store_true")
    p.add_argument("--graine-neuve", type=int)
    p.add_argument("--coupures", action="store_true")
    a = p.parse_args()
    if a.coupures and (a.base or not a.sprint):
        p.error("--coupures va avec --sprint, après le code (sans --base)")
    if a.graine_neuve is not None:
        os.environ["SYMBIOSE_GRAINE_NEUVE"] = str(a.graine_neuve)   # lue par `graines_visees`
    moteur = Path(a.moteur).resolve()
    tableau, alertes, tests = rassembler(a.epic, moteur, a.sprint, a.base, a.graine_neuve)
    print(f"Fichiers lancés : {', '.join(t.name for t in tests) or 'aucun'}\n")
    # Les colonnes neuves à la fin : `page_epic.py` lit les premières par leur rang.
    print("| Exigence | Genre | Verdict | Mesure | Graines | Monde | Valeurs forcées |\n"
          "|---|---|---|---|---|---|---|")
    for e, v in tableau:
        print(f"| {e['id']} — {e['phrase']} | {e['champs'].get('Genre')} | {v['verdict']} "
              f"| {v['mesure']} | {', '.join(map(str, v['graines']))} "
              f"| {v.get('monde') or ''} | {v.get('forces') or ''} |")
    if a.coupures:
        print("\n| Exigence | Coupure | Raison |\n|---|---|---|")
        for ex, coupure, raison in juger_coupures(a.epic, a.sprint, tableau, moteur, _lancer):
            print(f"| {ex} | {coupure} | {raison} |")
            if coupure.startswith("refusé"):
                alertes.append(f"{ex} : coupure {coupure} ({raison})")
    print("\n" + ("\n".join(f"- À reprendre : {x}" for x in alertes) or "Tout est comme attendu."))
    return 1 if alertes else 0


if __name__ == "__main__":
    sys.exit(main())
