# SYMBIOSE — tools/comparer_parties.py
# Comparer DEUX JEUX DE PARTIES, avant et après un réglage (sprint rapports courts ②).
#
# But : savoir ce qu'un changement a fait au jardin, sur plusieurs graines à la fois. On lit
# les bruts de parties déjà jouées (`partie.json`), au PC ou sur la VM, sans rien rejouer.
#
# 📖 Pourquoi plusieurs graines ? Un jardin n'est qu'un tirage : d'une graine à l'autre, le
# nombre de plantes varie souvent plus que ce qu'un réglage y change. Un écart plus petit que
# l'étendue des graines ne prouve rien. L'outil COMPTE, il ne juge pas : c'est à qui le lit de
# faire ce rapprochement, d'où l'étendue collée à chaque moyenne.
#
# Le même calcul que la page (`sous_sol_page.series`) : les deux ne peuvent pas se contredire.
#
# Usage (depuis data/code/) :
#   python3 -m tools.comparer_parties --avant A.json [...] --apres B.json [...]
# Un brut = {"chronique": …, "sous_sol": …} : les deux `brut` de `perf_report`, tels quels.
# Sortie : du Markdown, à l'écran.

from __future__ import annotations
import argparse
import json
from collections import Counter
from pathlib import Path

from tools.simserver.chronique import _nom
from tools.simserver.sous_sol_page import (MESURES, SAISONS, annees_montrees, cent, par_annee,
                                           repere, series)


def lire(chemin: Path) -> dict:
    try:
        partie = json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError:               # la page ou le détail, à la place du brut
        partie = {}
    if not {"chronique", "sous_sol"} <= set(partie):
        raise SystemExit(f"{chemin} : pas un brut de partie (clés `chronique` et `sous_sol`)")
    return partie


def resume(valeurs: list, part: bool) -> str:
    """Moyenne et étendue, ou la valeur seule avec [n=1]. Une partie sans objet (None) ne
    compte pas : le nombre de parties est alors dit."""
    ecrire = cent if part else (lambda x: f"{x:.3g}".replace(".", ",") if x < 1000
                                else str(round(x)))
    la = [v for v in valeurs if v is not None]
    if not la:
        return "-"
    moyenne = ecrire(sum(la) / len(la))
    if len(la) == 1:
        return f"{moyenne} [n=1]"
    manque = f", n={len(la)}" if len(la) < len(valeurs) else ""
    return f"{moyenne} [{ecrire(min(la))} à {ecrire(max(la))}{manque}]"


def table(tete: list[str], lignes: list[list[str]]) -> list[str]:
    return ["", *(f"| {' | '.join(l)} |" for l in (tete, ["---"] * len(tete), *lignes))]


def conditions(avant: list[dict], apres: list[dict]) -> list[str]:
    """Ce qui a présidé aux deux jeux de parties, et ce qui n'y est pas pareil. Une valeur
    commune à tout un jeu ne s'écrit qu'une fois ; les graines se disent toutes."""
    lignes = []
    for nom, cle in (("graine", "graine"), ("monde", "monde"), ("commit", "commit"),
                     ("semaines jouées", "semaines"),
                     ("dont avec l'automate", "semaines_automate"),
                     ("semaine de départ", "semaine_depart")):
        jeux = [sorted(p["sous_sol"]["conditions"][cle] for p in jeu) for jeu in (avant, apres)]
        if cle != "graine":
            jeux = [list(dict.fromkeys(jeu)) for jeu in jeux]
        lignes.append([nom, *(", ".join(map(str, jeu)) for jeu in jeux),
                       "pareil" if jeux[0] == jeux[1] else "DIFFÉRENT"])
    return table(["condition", "avant", "après", ""], lignes)


def _chronique(partie: dict, an: int) -> dict:
    """Les comptes de la chronique, de l'ouverture à la fin de l'année `an`."""
    annees = [b for b in partie["chronique"]["annees"] if b["an"] <= an]
    causes: Counter = Counter()
    for b in annees:
        for cs in b["morts"].values():
            causes.update(cs)
    jeunes = sum(n for b in annees for cs in b["morts_jeunes"].values() for n in cs.values())
    return {"levées": sum(n for b in annees for n in b["levees"].values()),
            "morts": causes.total(), "dont moins d'un an": jeunes,
            **{f"morts : {cause}": n for cause, n in causes.items()}}


def _face_a_face(avant: list[dict], apres: list[dict], part: bool = False) -> list[list[str]]:
    """Une ligne par clé vue dans un jeu ou dans l'autre ; absente d'une partie = 0."""
    cles = dict.fromkeys(k for d in (*avant, *apres) for k in d)
    return [[k, *(resume([d.get(k, 0) for d in jeu], part) for jeu in (avant, apres))]
            for k in cles]


def _par_terre(partie: dict, an: int) -> dict:
    """{« sable, eau du haut » : part}, tuiles de même surface ensemble, hors mare."""
    sous_sol, somme = partie["sous_sol"], {}
    terres = sous_sol["conditions"]["tuiles"]
    for nom, t in repere(par_annee(sous_sol)[an])["tuiles"].items():
        if terres[nom]["mare"]:
            continue
        sol, n = terres[nom]["terre"][0], terres[nom]["parcelles"]
        for quoi, combien, de in (
                *((f"eau, {e}", x * n, n) for e, x in zip(("haut", "milieu", "fond"), t["eau"])),
                ("ont soif", t["soif"], t["plantes"]),
                ("étouffent", t["etouffent"], t["plantes"])):
            total = somme.setdefault(f"{sol} : {quoi}", [0.0, 0])
            total[0] += combien
            total[1] += de
    par_sol = sorted(somme.items(), key=lambda kv: kv[0].split(" : ")[0])
    return {k: x / n if n else None for k, (x, n) in par_sol}


def comparer(avant: list[dict], apres: list[dict]) -> str:
    toutes = [*avant, *apres]
    valeurs = [[series(p["sous_sol"]) for p in jeu] for jeu in (avant, apres)]
    # Une année compte si toutes les parties en ont joué l'été, ou ce qui en tient lieu.
    ans = sorted(set.intersection(*(
        {an for an, saisons in par_annee(p["sous_sol"]).items() if "ete" in saisons}
        for p in toutes)))
    lignes = [f"# Avant : {len(avant)} partie(s). Après : {len(apres)} partie(s).",
              "Moyenne des parties, puis entre crochets la plus petite et la plus grande.",
              *conditions(avant, apres)]
    if not ans:
        return "\n".join([*lignes, "", "Aucun été commun à toutes ces parties."])
    montrees, fin = annees_montrees(ans), ans[-1]
    lignes += ["", f"## Année par année, jugée sur l'{SAISONS['ete']}"]
    lignes += table(["mesure", *(f"an {an}, {quand}" for an in montrees
                                 for quand in ("avant", "après"))],
                    [[nom.strip(), *(resume([s[an][cle] for s in jeu], part)
                                     for an in montrees for jeu in valeurs)]
                     for cle, nom, part, _ in MESURES])
    lignes += ["", f"## Par terre de surface, été de l'an {fin}, hors mare, en %"]
    lignes += table(["terre", "avant", "après"], _face_a_face(
        *([_par_terre(p, fin) for p in jeu] for jeu in (avant, apres)), part=True))
    lignes += ["", f"## Par espèce, été de l'an {fin} : pieds, puis pieds de moins d'un an"]
    releves = [[repere(par_annee(p["sous_sol"])[fin])["releve"] for p in jeu]
               for jeu in (avant, apres)]
    pieds, jeunes = ([[{_nom(e): l[i] for e, l in r.items()} for r in jeu] for jeu in releves]
                     for i in (0, 1))
    lignes += table(["espèce", "pieds avant", "pieds après", "jeunes avant", "jeunes après"],
                    [[*p, *j[1:]] for p, j in sorted(zip(_face_a_face(*pieds),
                                                         _face_a_face(*jeunes)))])
    # La chronique clôt ses comptes à la fin de l'hiver : la dernière année finie par toutes.
    close = min((p["chronique"]["annees"] or [{"an": 0}])[-1]["an"] for p in toutes)
    lignes += ["", f"## Levées et morts, de l'ouverture à la fin de l'an {close}"]
    lignes += table(["", "avant", "après"], _face_a_face(
        *([_chronique(p, close) for p in jeu] for jeu in (avant, apres))))
    return "\n".join(lignes)


def main() -> int:
    ap = argparse.ArgumentParser(description="Compare deux jeux de parties, avant et après.")
    ap.add_argument("--avant", type=Path, nargs="+", required=True, help="bruts `partie.json`")
    ap.add_argument("--apres", type=Path, nargs="+", required=True, help="idem")
    args = ap.parse_args()
    print(comparer(*([lire(c) for c in jeu] for jeu in (args.avant, args.apres))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
