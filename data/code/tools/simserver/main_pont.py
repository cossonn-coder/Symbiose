"""
SYMBIOSE — tools/simserver/main_pont.py
Pont de LA MAIN (sprint GESTES DE MAIN ②, D165 sprint B, protocole 0.6.40).
Spec : `docs/joueur/outils/conception_bornes_outils.md` §3.

Le moteur (①, `sim/actions/main_tirer.py` + `main_pincer.py`) fait foi : il borne la
main, résout l'aimant du pincement, oppose la force à la résistance et NOMME ce qui a
cédé. Ici, quatre traductions vers le JSON, rien de plus :

  - `route_tirer` : le geste joueur `tirer` sur une plante, `params.force` ∈ [0, 1]
    (la durée du clic maintenu, validée ici, bornée par le moteur) ; `target.segment`
    optionnel (absent ou collet = on tire la PLANTE, sinon la BRANCHE). La réponse
    porte `nom` (indemne/plie/arrache/deracine/casse_collet) + `refus` (cible/borne/
    vigueur) pour que la vue fasse clignoter en rouge SANS parser le message.
    `params.sonder: true` = LECTURE PURE à l'appui du clic : la résistance relative
    de la cible et le refus `borne` éventuel, sans rien dépenser ni toucher — c'est
    l'« indicateur de résistance de la plante survolée » du kickoff, servi à la
    DEMANDE plutôt que pour chaque plante à chaque snapshot ;
  - `route_pincer` : le pincement AIMANTÉ (la cible peut n'être que la plante ;
    le segment survolé, s'il est donné, sert de point d'aimant) ;
  - `gestes_joueur` / `FAMILLES_MAIN` : la palette ne propose plus que `pincer` et
    `tirer` à la main ; `arracher` / `deraciner` restent ROUTÉS (bancs, automate)
    mais ne sont plus des choix ; `tirer` est ouvert dès que l'un d'eux l'est ;
  - `verbe_effectif` : le verbe RÉEL d'un `tirer` (`arracher` / `deraciner`, celui
    sous lequel le moteur consigne), pour la maîtrise et l'imputation du pont.

Opt-in joueur, hors tick → golden neutre (le golden ne voit pas le pont).
"""
from __future__ import annotations

import math

from sim import actions as A                     # façades `tirer` / `pincer_aimante` (①)
from sim.actions.main_tirer import VERBE_CONSIGNE  # issue → verbe consigné (foi moteur)
from .lames_pont import sans_internes, FAMILLES_JOUEUR

# Verbes de la main RETIRÉS de la palette : `tirer` les sert (la cible décide).
GESTES_MAIN_INTERNES: frozenset[str] = frozenset({"arracher", "deraciner"})

# Bloc statique du snapshot : les bornes de la main, telles quelles (calibrage F5).
BLOC_MAIN: dict = {"bornes_main": dict(A.BORNES_MAIN)}


def _nom_verbe(v) -> str:
    return v.get("verbe") if isinstance(v, dict) else v


def gestes_joueur(verbes: list) -> list:
    """Une liste de verbes exposée au joueur : sans les verbes internes des lames
    (`tailler`) ni ceux de la main (`arracher`/`deraciner`), `tirer` prenant la place
    du premier verbe de main retiré. Accepte la forme pressentis `[{verbe, phrase}]`
    (un pressenti retiré n'est pas remplacé : `tirer` n'est jamais pressenti)."""
    sortie, place = [], None
    for v in sans_internes(verbes):
        if _nom_verbe(v) in GESTES_MAIN_INTERNES:
            if place is None and not isinstance(v, dict):
                place = len(sortie)
            continue
        sortie.append(v)
    if place is not None and "tirer" not in sortie:
        sortie.insert(place, "tirer")
    return sortie


def _familles_main(bloc: dict) -> dict:
    """Rangement du tiroir : `pincer` et `tirer` rejoignent la famille `main` (après
    `glaner`, gestes à mains nues), les verbes de main retirés disparaissent."""
    gestes = {f: [v for v in g if v not in GESTES_MAIN_INTERNES and v != "pincer"]
              for f, g in bloc["gestes"].items()}
    main = gestes["main"]
    i = main.index("glaner") + 1 if "glaner" in main else len(main)
    gestes["main"] = main[:i] + ["pincer", "tirer"] + main[i:]
    return {"ordre": bloc["ordre"], "gestes": gestes}


# Statique → construit UNE fois à l'import (pas de recalcul par snapshot).
FAMILLES_MAIN: dict = _familles_main(FAMILLES_JOUEUR)


def verbe_effectif(verb: str, result: dict) -> str | None:
    """Le verbe sous lequel le pont crédite / impute le geste. `tirer` → le verbe
    consigné par le moteur (`arracher` / `deraciner`), None si rien n'a cédé (indemne,
    plié, refus, sonde : rien à apprendre). Tout autre verbe → lui-même."""
    if verb != "tirer":
        return verb
    return VERBE_CONSIGNE.get(result.get("nom")) if result.get("applied") else None


def _segment_invalide(plant, seg) -> str | None:
    """Message de refus de désignation d'un segment (collet ACCEPTÉ : la main peut
    tirer la plante ou pincer près du pied), None si valide ou absent."""
    if seg is None:
        return None
    # NB : bool est un sous-type d'int en Python → exclu explicitement.
    if not isinstance(seg, int) or isinstance(seg, bool):
        return f"segment non entier : {seg!r}"
    if not 0 <= seg < len(plant.segments):
        return (f"segment hors structure : {seg} "
                f"(plante à {len(plant.segments)} segments)")
    return None


def route_tirer(gs: dict, player: str, plant, eco, target: dict, params: dict,
                bilan) -> dict:
    """`tirer` : désignation + force validées AVANT la façade (refus sans coût), puis
    la façade ① (ou la sonde pure). Réponse = `bilan` + `nom`, `refus`, `cible`
    (`plante` | `branche`), `force`, `resistance` (fraction de la force max : ≥ 1 =
    hors de portée), `segment`, `sonde`."""
    seg = target.get("segment")
    msg = _segment_invalide(plant, seg)
    if msg is not None:
        return bilan(False, 0.0, 0.0, msg)
    if params.get("sonder"):
        cible, r, _ = A.resistance(eco, plant, seg)
        borne = r > A.BORNES_MAIN["force_max"]
        b = bilan(False, 0.0, 0.0, f"trop solide pour la main : {plant.name}"
                  if borne else f"à portée de main : {plant.name}")
        b.update(sonde=True, nom=None, refus="borne" if borne else None, cible=cible,
                 force=None, resistance=r, segment=seg)
        return b
    force = params.get("force")
    if (not isinstance(force, (int, float)) or isinstance(force, bool)
            or not math.isfinite(force)):
        return bilan(False, 0.0, 0.0, f"force non numérique : {force!r}")
    t = A.tirer(gs, player, plant, eco, segment_id=seg, force=force)
    # Coût annoncé = coût RÉELLEMENT facturé (∝ F) ; 0 sur refus `cible`/`borne`.
    b = bilan(t["fait"], t["cout"], 0.0, t["message"])
    b.update(sonde=False, nom=t["nom"], refus=t["refus"], cible=t["cible"],
             force=t["force"], resistance=t["resistance"], segment=t["segment"])
    return b


def route_pincer(gs: dict, player: str, plant, eco, target: dict, bilan) -> dict:
    """`pincer` aimanté : la plante suffit (pointe la plus haute) ; `target.segment`
    éventuel = point d'aimant. Réponse = `bilan` + `nom`, `refus` (borne | vigueur) et
    `segment` = l'apex RÉELLEMENT pincé (None : herbacée sans squelette)."""
    seg = target.get("segment")
    msg = _segment_invalide(plant, seg)
    if msg is not None:
        return bilan(False, 0.0, 0.0, msg)
    p = A.pincer_aimante(gs, player, plant, eco, segment_id=seg)
    b = bilan(p["fait"], p["cout"], 0.0, p["message"])
    b.update(nom=p["nom"], refus=p["refus"], segment=p["segment"])
    return b
