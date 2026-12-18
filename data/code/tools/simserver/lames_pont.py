"""
SYMBIOSE — tools/simserver/lames_pont.py
Pont des LAMES BORNÉES (sprint LAMES BORNÉES ②, D165, protocole 0.6.39).
Spec : `docs/joueur/outils/conception_bornes_outils.md` §2.

Le moteur (①, `sim/actions/coupe.py`) fait foi : il choisit la lame qui sert, BORNE
le segment (diamètre), facture le travail et NOMME le résultat (« taillé »/« coupé »).
Ici on ne fait que trois traductions vers le JSON :

  - `route_couper` : le geste joueur `couper` sur une plante (segment désigné à la
    souris, validé AVANT la façade → un refus de désignation ne coûte rien). La
    réponse porte un CODE de refus (`refus: "borne"` / `"vigueur"`) + `outil` + la
    cible `segment`, pour que la vue fasse clignoter geste et cible en rouge SANS
    parser le message ;
  - `BLOC_LAMES` : deux tables STATIQUES du snapshot — `gestes_outils` (verbe →
    LISTE des outils qui le servent) et `bornes_outils` (outil → ses bornes), pour
    un futur pré-survol côté vue ;
  - `sans_internes` : retire des listes de gestes exposées les verbes INTERNES (les
    alias du registre, aujourd'hui `tailler`) : le joueur n'a plus que `couper`, le
    moteur nomme. La route `tailler` reste servie (bancs, compat).

Opt-in joueur, hors tick → golden neutre (le golden ne voit pas le pont).
"""
from __future__ import annotations

from sim import actions as A                       # façade `couper` (①, foi métier)
from sim.actions.familles import BLOC_FAMILLES      # rangement du tiroir (donnée pure)
from sim.outils import OUTILS, OUTILS_DU_GESTE, ALIAS_GESTE

# Verbes INTERNES : alias du registre, jamais proposés au joueur (palette, tiroir,
# pressentis). Dérivé du registre, jamais saisi deux fois.
GESTES_INTERNES: frozenset[str] = frozenset(ALIAS_GESTE)


def sans_internes(verbes: list) -> list:
    """La liste de verbes exposée au joueur, sans les verbes internes (ordre gardé).
    Accepte aussi la forme pressentis `[{verbe, phrase}, …]`."""
    return [v for v in verbes
            if (v.get("verbe") if isinstance(v, dict) else v) not in GESTES_INTERNES]


def _familles_joueur(bloc: dict) -> dict:
    """Le bloc `familles` (`{ordre, gestes}`) sans les verbes internes."""
    return {"ordre": bloc["ordre"],
            "gestes": {f: sans_internes(g) for f, g in bloc["gestes"].items()}}


# Tables STATIQUES (ne dépendent ni du joueur ni du monde) → construites UNE fois à
# l'import, le snapshot les réutilise telles quelles (pas de recalcul par snapshot).
# `FAMILLES_JOUEUR` = le rangement du tiroir sans les verbes internes.
FAMILLES_JOUEUR: dict = _familles_joueur(BLOC_FAMILLES)
# `gestes_outils` = {verbe: [outils…]} (ordre du registre, alias exclus) ;
# `bornes_outils` = {outil: {diam_max_cm, [diam_ref_cm]}} (None = sans plafond).
BLOC_LAMES: dict = {
    "gestes_outils": {v: list(o) for v, o in OUTILS_DU_GESTE.items()
                      if v not in GESTES_INTERNES},
    "bornes_outils": {o: dict(s["bornes"]) for o, s in OUTILS.items()
                      if "bornes" in s},
}


def fiche_de_lame(outil: str | None) -> str | None:
    """L'objet de maîtrise de la lame qui a servi (`fiche` du registre), ou None
    (sécateur / pas de lame identifiée → la table statique `OBJETS_TOUCHES` dit
    déjà « sécateur »)."""
    return OUTILS.get(outil, {}).get("fiche") if outil else None


def route_couper(gs: dict, player: str, plant, eco, target: dict, params: dict,
                 bilan) -> dict:
    """`couper` : segment désigné (`target.segment`, optionnel → apex), même
    validation que `tailler` (entier, dans la structure, collet protégé), puis la
    façade ①. Réponse = `bilan` + `refus` (None | "borne" | "vigueur"), `outil`
    (lame qui a servi ou refusé, None hors outils incarnés), `nom` (`tailler` |
    `couper`, ce que le moteur dit avoir fait) et `segment` (cible résolue ou None)."""
    seg = target.get("segment")
    if seg is not None:
        # NB : bool est un sous-type d'int en Python → exclu explicitement.
        if not isinstance(seg, int) or isinstance(seg, bool):
            return bilan(False, 0.0, 0.0, f"segment non entier : {seg!r}")
        if not 0 <= seg < len(plant.segments):
            return bilan(False, 0.0, 0.0,
                         f"segment hors structure : {seg} "
                         f"(plante à {len(plant.segments)} segments)")
        if plant.segments[seg].parent is None:
            return bilan(False, 0.0, 0.0, "le collet est protégé — rien à couper ici")
    b = A.couper(gs, player, plant, eco, segment_id=seg,
                 garder_bois=bool(params.get("garder_bois", False)))
    # Le coût annoncé est celui RÉELLEMENT facturé (travail ∝ diamètre) ; 0 sur
    # refus de borne (rien dépensé). Le message est le NOM dit par le moteur.
    r = bilan(b["fait"], b["cout"], 0.0, b["message"])
    r.update(refus=b["refus"], outil=b["outil"], nom=b["nom"], segment=seg)
    return r
