# SYMBIOSE — tools/jardinier_auto/resume.py
# OUBLIER le vieux détail du journal de l'automate, sans perdre ses totaux (run éternel).
# Le journal (trace.py) gagne des milliers de lignes par an et n'était jamais vidé. Une
# fois par an, les lignes de plus de trois ans en sortent et laissent un BILAN sous
# `game_state["automate_resume"]` :
#     {"annees": {annee: bilan}, "avant": bilan}
#     bilan    = {"impasses": {(cause, facteur, tuile): n}, "objectifs": {id: compte}}
#     compte   = {"gestes": {"<geste> <résultat>": n}, "premiere": semaine|None,
#                 "derniere": semaine|None, "autres": {catégorie: n}}
# `premiere` et `derniere` datent les GESTES. Une ligne sans objectif ni impasse (soin
# courant, conséquence) part sans laisser de compte : personne ne la relit.
#
# Le résumé est borné : dix années séparées, les plus vieilles fondues dans `avant`.
# Comme le journal, il n'est JAMAIS lu par le tick ni par l'automate → golden intact, et
# les mêmes lignes donnent toujours le même résumé (philo #3).

from __future__ import annotations

from .trace import journal

CLE_RESUME = "automate_resume"
DETAIL_SEMAINES = 156   # trois ans gardés ligne à ligne
ANNEES_MAX = 10


def _compte_neuf() -> dict:
    return {"gestes": {}, "premiere": None, "derniere": None, "autres": {}}


def _bilan_neuf() -> dict:
    return {"impasses": {}, "objectifs": {}}


def _additionner(vers: dict, depuis: dict) -> None:
    for cle, n in depuis.items():
        vers[cle] = vers.get(cle, 0) + n


def _fondre_compte(vers: dict, depuis: dict) -> None:
    """Ajoute un compte d'objectif à un autre : les nombres s'additionnent, la fenêtre de
    semaines s'élargit."""
    _additionner(vers["gestes"], depuis["gestes"])
    _additionner(vers["autres"], depuis["autres"])
    for borne, choisir in (("premiere", min), ("derniere", max)):
        connues = [c[borne] for c in (vers, depuis) if c[borne] is not None]
        vers[borne] = choisir(connues, default=None)


def _fondre_bilan(vers: dict, depuis: dict) -> None:
    _additionner(vers["impasses"], depuis["impasses"])
    for oid, compte in depuis["objectifs"].items():
        _fondre_compte(vers["objectifs"].setdefault(oid, _compte_neuf()), compte)


def _compter(bilan: dict, e: dict) -> None:
    """Verse UNE ligne du journal dans un bilan."""
    if e["categorie"] == "impasse":
        _additionner(bilan["impasses"], {(e["cause"], e["facteur_limitant"], e["tile_id"]): 1})
    oid = e["objectif_id"]
    if oid is None:
        return
    compte = _compte_neuf()
    if e["categorie"] == "geste":
        compte["gestes"][f"{e['geste']} {e['resultat']}"] = 1
        compte["premiere"] = compte["derniere"] = e["semaine"]
    else:
        compte["autres"][e["categorie"]] = 1
    _fondre_compte(bilan["objectifs"].setdefault(oid, _compte_neuf()), compte)


def resumer(game_state: dict, semaine: int) -> None:
    """À appeler chaque semaine, après les gestes. N'agit qu'en fin d'année : les années
    sortent donc entières du journal."""
    if semaine % 52:
        return
    limite = semaine - DETAIL_SEMAINES
    lignes = journal(game_state)
    vieilles = [e for e in lignes if e["semaine"] <= limite]
    if not vieilles:
        return
    resume = game_state.setdefault(CLE_RESUME, {"annees": {}, "avant": _bilan_neuf()})
    annees = resume["annees"]
    for e in vieilles:
        # Semaines 1 à 52 = an 1 : l'automate joue après l'incrément (cf. onglet.py).
        _compter(annees.setdefault((e["semaine"] - 1) // 52 + 1, _bilan_neuf()), e)
    lignes[:] = [e for e in lignes if e["semaine"] > limite]   # même liste, des lecteurs la tiennent
    while len(annees) > ANNEES_MAX:
        _fondre_bilan(resume["avant"], annees.pop(min(annees)))


def total(game_state: dict) -> dict:
    """Le résumé toutes années additionnées, un seul bilan. Lecture pure (vide sans résumé)."""
    somme = _bilan_neuf()
    resume = game_state.get(CLE_RESUME)
    if resume is not None:
        for bilan in (resume["avant"], *resume["annees"].values()):
            _fondre_bilan(somme, bilan)
    return somme


def compte_objectif(game_state: dict, obj_id: str) -> dict:
    """Ce que le résumé garde d'un objectif (compte vide s'il n'en sait rien)."""
    return total(game_state)["objectifs"].get(obj_id, _compte_neuf())
