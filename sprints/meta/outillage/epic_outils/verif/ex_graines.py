"""EX-16 et EX-17 : des graines de tomate qu'on a laissées vieillir.

Le joueur n'ouvre la partie qu'avec UNE graine de tomate, et elle lève environ une fois sur cinq
en 12 semaines. On joue donc beaucoup de parties : une graine semée à chacun des lieux, d'abord
fraîche, puis, là où elle a levé, la même graine à 7, 11 et 14 ans. Une levée = une tomate au
point semé, absente de la partie où l'on n'a rien semé.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont, PontErreur
from commun import juger, memo
from verdict import graines_visees, moteur_vise

MOTEUR = moteur_vise()
GRAINES, GRAINES_17 = graines_visees(42, 7, 2026), graines_visees(42)
SEMAINES = 12
LIEUX = [("E", 275, 375), ("E", 525, 775), ("S", 25, 525), ("S", 775, 25), ("N", 775, 525),
         ("N", 25, 25), ("O", 275, 275), ("O", 525, 25), ("NO", 525, 525), ("SO", 25, 525),
         ("SE", 275, 25), ("NE", 25, 525)]


def option_connue():
    """Une valeur mal écrite doit être refusée ; acceptée, c'est que l'option est ignorée."""
    with Pont(MOTEUR) as p:
        try:
            p.init("full", 42, vieillir_graines="n'importe")
            return False
        except PontErreur:
            return True


def semer(g, age, lieu=None):
    """Semaines où une tomate apparaît, par place ; et le refus du geste s'il y en a un."""
    with Pont(MOTEUR) as p:
        p.init("full", g, **({"vieillir_graines": age} if age else {}))
        refus = None
        if lieu:
            tuile, x, y = lieu
            r = p.action("planter", {"tile": tuile, "x_cm": x, "y_cm": y}, species="tomate")
            refus = None if r["applied"] else r["message"]
        vues = {}
        for semaine in range(1, SEMAINES + 1):
            for a in p.semaine()["plants"]:
                if a["species"] == "Tomato":
                    vues.setdefault(f"{a['tile']} {a['x_cm']:.0f} {a['y_cm']:.0f}", semaine)
        return vues, refus


def ex16():
    if not option_connue():
        return None, "l'option d'ouverture qui vieillit les graines n'existe pas"
    with ThreadPoolExecutor() as fils:
        def toutes(demandes):
            return dict(zip(demandes, fils.map(
                lambda d: memo(MOTEUR, ["semer", *d], lambda: semer(*d)), demandes)))
        temoins = {g: v for (g, *_), (v, _) in toutes([(g, 0) for g in GRAINES]).items()}

        def levees(rendus):
            """{(graine, lieu): semaine de levée}, sans les tomates venues d'ailleurs."""
            return {(g, lieu): v[c] for (g, _, lieu), (v, _) in rendus.items()
                    if (c := "{} {} {}".format(*lieu)) in v and c not in temoins[g]}
        fraiches = toutes([(g, 0, lieu) for g in GRAINES for lieu in LIEUX])
        refus = [m for _, m in fraiches.values() if m]
        if refus:
            return None, f"semis refusé : {refus[0]}"
        par_age = {0: levees(fraiches)}
        for age in (7, 11, 14):
            # Une graine de 14 ans peut aussi être refusée au semis : c'est zéro levée.
            par_age[age] = levees(toutes([(g, age, lieu) for g, lieu in par_age[0]]))
    n = {age: len(v) for age, v in par_age.items()}
    if n[0] < 5:
        return None, f"{n[0]} levée(s) seulement à 0 an : rien à comparer"
    tard = {a: sum(par_age[a].get(k, SEMAINES + 1) for k in par_age[0]) / n[0] for a in par_age}
    ok = n[7] == n[0] and (n[11] < n[0] or tard[11] > tard[0]) and n[14] == 0
    return ok, (f"levées à 0, 7, 11, 14 ans : {n[0]}, {n[7]}, {n[11]}, {n[14]} "
                f"[sur {len(GRAINES) * len(LIEUX)} semis, {len(GRAINES)} graines de monde] ; semaine moyenne "
                f"{tard[0]:.1f}, {tard[7]:.1f}, {tard[11]:.1f} (jamais levée = {SEMAINES + 1})")


PERTE = 14      # ans : l'âge où EX-16 veut zéro levée
LOT = re.compile(r"graine|semence|sachet|lot\b|réserve", re.I)


def avertissements(g, age):
    with Pont(MOTEUR) as p:
        debut = p.init("full", g, **({"vieillir_graines": age} if age else {})) and p.snapshot()["week"]
        vues = {}
        for _ in range(52):
            p.semaine()
            for e in p.envoyer("carnet")["entrees"]:
                if "tomate" in e["texte"].lower() and LOT.search(e["texte"]):
                    vues.setdefault(f"{e['semaine']} {e['texte']}", e["semaine"] - debut)
        return vues


def ex17():
    if not option_connue():
        return None, "l'option d'ouverture qui vieillit les graines n'existe pas"
    with ThreadPoolExecutor() as fils:
        vieux, frais = (list(fils.map(lambda g: memo(MOTEUR, ["carnet", g, age],
                                                     lambda: avertissements(g, age)), GRAINES_17))
                        for age in (7, 0))
    neufs = [{t: s for t, s in v.items() if t not in f} for v, f in zip(vieux, frais)]
    restes = [PERTE - 7 - s / 52 for v in neufs for s in v.values()]
    ok = all(len(v) == 1 for v in neufs) and min(restes, default=0) >= 5
    exemple = next((t for v in neufs for t in v), "aucun")
    return ok, (f"{[len(v) for v in neufs]} avertissement(s) en 52 semaines, "
                f"{min(restes, default=0):.1f} ans avant la perte ; « {exemple[:120]} »")


juger("EX-16", GRAINES, "full", "âge de la réserve de graines", ex16)
juger("EX-17", GRAINES_17, "full", "âge de la réserve de graines : 7 ans", ex17)
