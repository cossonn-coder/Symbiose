"""EX-3, EX-4, EX-5, EX-31 : nos outils de verdict, lancés sur un faux epic jetable."""
import re
import subprocess
import tempfile
from pathlib import Path

from commun import bilan, json_de, juger, outil, resume, tableau
from depot_jetable import couper_effet, depot_jetable
from verdict import graines_visees

MONDE = "sans monde, faux epic jetable"
GRAINES = graines_visees(42)
VERDICT = "tools/verif/verdict.py"
SPRINTS = ["sprint_un", "sprint_deux"]
FAUX_MOTEUR = "data/code"

# Un faux test : il note qu'on l'a lancé, puis rend son verdict.
TETE = '''from pathlib import Path
from verdict import graines_visees, moteur_vise, rendre
moteur = Path(moteur_vise())
with open({marque!r}, "a") as f:
    f.write(Path(__file__).name + "\\n")
effet = (moteur / "effet.txt").read_text().strip()
'''
REGARDE = ('rendre("{ex}", "passe" if effet == "1" else "échoue", "effet " + effet, '
           '{graines}, {monde!r}, {forces!r})\n')
AVEUGLE = 'rendre("{ex}", "passe", "toujours content", {graines}, {monde!r}, {forces!r})\n'


def faux_test(d, corps, ex, graines="(42,)", monde="sans monde", forces="aucune"):
    return (TETE.format(marque=str(Path(d) / "lances.txt"))
            + corps.format(ex=ex, graines=graines, monde=monde, forces=forces))


def exigence(n, sprint="sprint_un"):
    return {"id": f"EX-{n}", "phrase": f"Exigence {n}", "sprint": sprint}


def ligne(sortie, ex):
    """La ligne du tableau qui parle de cette exigence."""
    return next((li for li in tableau(sortie)
                 if re.match(rf"{ex}\b", li.get("Exigence", ""))), {})


def coupure(sortie, ex):
    """Ce que dit de cette exigence le tableau `Exigence, Coupure, Raison` (interface d'EX-3),
    sans la colonne Exigence : sa phrase passerait pour une raison."""
    li = next((li for li in tableau(sortie) if {"Coupure", "Raison"} <= set(li)
               and re.match(rf"{ex}\b", li.get("Exigence", ""))), {})
    return f"{li.get('Coupure', '')} {li.get('Raison', '')}"


def texte(li):
    return " ".join(li.values())


def chaque_graine(essai):
    """Le même essai pour chaque graine : elle ne change que le numéro des exigences."""
    def tous():
        rendus = []
        for g in GRAINES:
            with tempfile.TemporaryDirectory() as d:
                rendus.append(essai(Path(d) / "depot", d, 1 + g % 7))
        rates = [m for ok, m in rendus if not ok]
        return not rates, rates[0] if rates else rendus[0][1]
    return tous


def ex3(depot, d, n):
    bon, sourd = f"EX-{n}", f"EX-{n + 1}"
    epic = depot_jetable(depot, SPRINTS, [exigence(n), exigence(n + 1)],
                         {"ex_bon.py": faux_test(d, REGARDE, bon),
                          "ex_sourd.py": faux_test(d, AVEUGLE, sourd)},
                         {bon: couper_effet(), sourd: couper_effet()})
    code, s = outil(VERDICT, epic, "--sprint", "sprint_un", "--coupures", racine=depot)
    b, m = coupure(s, bon), coupure(s, sourd)
    ok, mesure = bilan({
        "sortie 1": code == 1,
        "le test qui voit la coupure est accepté": "accepté" in b and "refusé" not in b,
        "le test sourd est refusé": "refusé" in m and "accepté" not in m,
        "avec sa raison": len(re.sub(r"EX-\d+|refusé|\W", "", m)) > 8,
        "le faux jeu est rendu intact": (depot / FAUX_MOTEUR / "effet.txt").read_text() == "1"})
    return ok, mesure + ("" if ok else f" ; sortie : {resume(s)}")


def ex4(depot, d, n):
    a, b = f"EX-{n}", f"EX-{n + 1}"
    sains = {"ex_a.py": faux_test(d, REGARDE, a),
             "ex_b.py": faux_test(d, REGARDE, b, forces="temps = gel")}
    epic = depot_jetable(depot, SPRINTS, [exigence(n), exigence(n + 1)], sains)
    code, s = outil(VERDICT, epic, racine=depot)
    la, lb = ligne(s, a), ligne(s, b)
    points = {
        "colonnes Monde, Graines, Valeurs forcées":
            {"Monde", "Graines", "Valeurs forcées"} <= set(la) & set(lb),
        "remplies à chaque ligne": all(li.get(c) for li in (la, lb)
                                       for c in ("Monde", "Graines", "Valeurs forcées")),
        "la valeur forcée est montrée": "temps = gel" in lb.get("Valeurs forcées", ""),
        "sortie 0 quand tout y est": code == 0}
    for quoi, trou in (("monde", {"monde": None}), ("valeurs forcées", {"forces": None})):
        (epic / "verif" / "ex_b.py").write_text(faux_test(d, REGARDE, b, **trou), "utf-8")
        code, s = outil(VERDICT, epic, racine=depot)
        points[f"refusé sans « {quoi} », sortie 1"] = \
            code == 1 and "refusé" in texte(ligne(s, b)) and "refusé" not in texte(ligne(s, a))
    return bilan(points)


def ex5(depot, d, n):
    epic = depot_jetable(depot, SPRINTS, [exigence(n), exigence(n + 1, "sprint_deux")],
                         {"ex_un.py": faux_test(d, REGARDE, f"EX-{n}"),
                          "ex_deux.py": faux_test(d, REGARDE, f"EX-{n + 1}")})
    code, s = outil(VERDICT, epic, "--sprint", "sprint_un", racine=depot)
    marque = Path(d) / "lances.txt"
    lances = marque.read_text().split() if marque.exists() else []
    dit = re.search(r"Fichiers lancés : (.*)", s)
    ok, mesure = bilan({
        "un seul fichier lancé, celui du sprint": lances == ["ex_un.py"],
        "la sortie le dit": bool(dit) and re.findall(r"ex_\w+", dit[1]) == ["ex_un"],
        "sortie 0": code == 0})
    return ok, f"{len(set(lances))} fichier(s) lancé(s) sur 2 ; {mesure}"


def ex31(depot, d, n):
    a, b = f"EX-{n}", f"EX-{n + 1}"
    epic = depot_jetable(depot, SPRINTS, [exigence(n), exigence(n + 1)],
                         {"ex_a.py": faux_test(d, REGARDE, a, graines="graines_visees(42)"),
                          "ex_b.py": faux_test(d, REGARDE, b)})

    def git(*args):
        return subprocess.run(["git", "-C", str(depot), *args], capture_output=True, text=True,
                              check=True).stdout.strip()

    def commit_codeur(nom):
        # Le codeur laisse l'effet à 1, pour que les faux tests passent, et ajoute un fichier.
        (depot / FAUX_MOTEUR / nom).write_text("travail du codeur")
        git("add", "-A")
        git("-c", "commit.gpgsign=false", "commit", "-q", "-m", nom)

    def preparer():
        code, s = outil("tools/verif/preparer.py", epic, "sprint_un", racine=depot)
        return code, json_de(s), s

    premier = git("rev-list", "--max-parents=0", "HEAD")
    commit_codeur("un.txt")
    code, p1, s = preparer()
    if not p1:
        return False, resume(s)
    p2 = preparer()[1]
    suites = [p2.get("graine")]
    for k in range(3):       # trois commits : deux tirages égaux par hasard ne trompent pas
        commit_codeur(f"suite_{k}.txt")
        suites.append(preparer()[1].get("graine"))
    copie = Path(depot, p1.get("depart") or "absent")
    effets = list(copie.rglob("effet.txt")) if copie.is_dir() else []
    g = suites[-1]
    code_v, v = outil(VERDICT, epic, "--sprint", "sprint_un", "--graine-neuve", g, racine=depot)
    la, lb = ligne(v, a), ligne(v, b)
    return bilan({
        "sortie 0": code == 0,
        "copie du jeu de départ présente": [e.read_text() for e in effets] == ["1"],
        "sans le travail du codeur": not list(copie.rglob("un.txt")),
        "son commit est celui de départ":
            len(str(p1.get("commit_depart"))) >= 7
            and premier.startswith(str(p1.get("commit_depart"))),
        "une graine entière, neuve": isinstance(p1.get("graine"), int) and p1["graine"] != 42,
        "même commit, même graine": p1.get("graine") == p2.get("graine"),
        "nouveau commit, autre graine": len(set(suites)) >= 3,
        "le test qui joue la graine neuve passe":
            "passe" in texte(la) and str(g) in la.get("Graines", ""),
        "celui qui l'ignore est refusé": "refusé" in texte(lb) and code_v == 1})


for ex, essai in (("EX-3", ex3), ("EX-4", ex4), ("EX-5", ex5), ("EX-31", ex31)):
    juger(ex, GRAINES, MONDE, "aucune", chaque_graine(essai))
