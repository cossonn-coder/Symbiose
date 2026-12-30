"""
SYMBIOSE — tools/simserver/chronique_resume.py
Le RÉSUMÉ D'UNE PAGE de la chronique (sprint rapports courts ①) : 5 Ko au plus pour 160 ans
de jeu, là où le détail (`Chronique.texte`) en fait plus de 200.

Fonction PURE des données brutes (`Chronique.brut()`) : le même résumé se refait plus tard,
à partir du seul fichier JSON d'une partie, sans la rejouer. Aucun comptage ici, seulement
des additions et une mise en page.

Ce qui le garde court : une ligne tous les dix ans, les allers-retours d'une espèce comptés
au lieu d'être listés, trois causes de mort au plus par espèce d'arbre.
"""
from __future__ import annotations

from collections import Counter

from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.physiologie import forme_de_vie

from .chronique import PAS_TABLEAU, _age_texte, _an, _nom

# Un arbre, au sens du moteur : ligneux à courbe d'âge. Thym et framboisier n'en sont pas.
ARBRES = frozenset(cle for d in (PLANT_CATALOGUE, PERENNIAL_CATALOGUE)
                   for cle, cls in d.items() if forme_de_vie(cls) == "arbre")
CAUSES_PAR_ARBRE = 3


def resumer(brut: dict, lancement: dict) -> str:
    """Le texte. `lancement` = {commit, date} (`lancement.py`)."""
    annees = list(brut["annees"])
    if brut["en_cours"]:
        annees.append(brut["en_cours"])
    tete = f"[résumé] commit {lancement['commit']}, lancé le {lancement['date']}"
    if not annees:
        return tete + "\n(aucune semaine jouée)"
    return "\n".join([f"{tete}, jusqu'à l'an {annees[-1]['an']}",
                      *_par_decennie(annees), *_especes(brut["registre"]),
                      *_morts(annees), *_arbres(annees)])


def _par_decennie(annees: list[dict]) -> list[str]:
    """Première année, une tous les dix ans, dernière (celle en cours s'il y en a une)."""
    lignes = ["Année : plantes / espèces / arbres · trois premières"]
    for i, b in enumerate(annees):
        if b["an"] % PAS_TABLEAU and i not in (0, len(annees) - 1):
            continue
        vivants = b["vivants"]
        premieres = sorted(vivants.items(), key=lambda en: (-en[1], en[0]))[:3]
        lignes.append(
            f"  {b['an']}{' (en cours)' if b.get('semaine') else ''} : "
            f"{sum(vivants.values())} / {len(vivants)} / "
            f"{sum(n for e, n in vivants.items() if e in ARBRES)} · "
            + (", ".join(f"{_nom(e)} {n}" for e, n in premieres) or "-"))
    return lignes


def _especes(registre: list[dict]) -> list[str]:
    """Le registre dit chaque disparition et chaque retour ; ici, le DERNIER état de chaque
    espèce, et le nombre de ses retours."""
    dernier: dict[str, dict] = {}
    retours: Counter = Counter()
    for r in registre:
        dernier[r["espece"]] = r
        if r["quoi"] == "retour":
            retours[r["espece"]] += 1
    par_an: dict[int, list[str]] = {}
    for esp, r in dernier.items():
        if r["quoi"] == "disparition":
            fois = f" ×{retours[esp]}" if retours[esp] else ""
            par_an.setdefault(_an(r["semaine"]), []).append(
                f"{_nom(esp)} {r['cause']} {_age_texte(r['age_ans'])}{fois}")
    n = sum(len(v) for v in par_an.values())
    lignes = [f"Espèces éteintes à ce jour : {n} (année : cause et âge du dernier pied ; "
              "×3 = revenue 3 fois avant)"]
    lignes += [f"  {an} : " + " · ".join(par_an[an]) for an in sorted(par_an)]
    eclipses = sorted(((-k, e) for e, k in retours.items()
                       if dernier[e]["quoi"] == "retour"))
    lignes.append("Espèces vivantes, mais à éclipses (allers-retours) : "
                  + (" · ".join(f"{_nom(e)} {-k}" for k, e in eclipses) or "-"))
    return lignes


def _somme(annees: list[dict], cle: str, especes=None) -> Counter:
    """Morts par cause, toutes années. `cle` = `morts` ou `morts_jeunes`."""
    total: Counter = Counter()
    for b in annees:
        for esp, causes in b[cle].items():
            if especes is None or esp in especes:
                total.update(causes)
    return total


def _causes(annees: list[dict], especes=None) -> tuple[str, str]:
    """(total, détail) : « 190, dont 120 de moins d'un an » et « ombre 40 (30) · … »."""
    morts, jeunes = (_somme(annees, c, especes) for c in ("morts", "morts_jeunes"))
    detail = " · ".join(f"{c} {n}" + (f" ({jeunes[c]})" if jeunes[c] else "")
                        for c, n in sorted(morts.items(), key=lambda cn: (-cn[1], cn[0])))
    return f"{morts.total()}, dont {jeunes.total()} de moins d'un an", detail or "-"


def _morts(annees: list[dict]) -> list[str]:
    total, detail = _causes(annees)
    return [f"Morts, toutes années : {total} (entre parenthèses)", f"  {detail}"]


def _arbres(annees: list[dict]) -> list[str]:
    levees: Counter = Counter()
    for b in annees:
        levees.update({e: n for e, n in b["levees"].items() if e in ARBRES})
    total, detail = _causes(annees, ARBRES)
    lignes = [f"Arbres : {levees.total()} levées, morts {total}", f"  {detail}",
              "  par espèce, levées / morts : trois premières causes"]
    for esp in sorted(ARBRES, key=_nom):
        morts = _somme(annees, "morts", {esp})
        if not levees[esp] and not morts:
            continue
        causes = sorted(morts.items(), key=lambda cn: (-cn[1], cn[0]))
        tetes = ", ".join(f"{c} {n}" for c, n in causes[:CAUSES_PAR_ARBRE])
        lignes.append(f"  {_nom(esp)} {levees[esp]} / {morts.total()} : {tetes or '-'}")
    return lignes
