"""
SYMBIOSE — sim/trous.py
Le registre des TROUS que le joueur a creusés (lire sous terre ③, EX-43), et leur EFFONDREMENT
(petits correctifs ④). Conception : `docs/champs/sol/conception_trou_de_beche.md`.

📖 Pédagogie — pourquoi une marque, alors que `creuser` baisse déjà l'altitude ? Parce que
l'altitude ne dit pas QUI l'a baissée : elle naît d'un bruit, et la mare d'ouverture la change
aussi (`sim/mare_initiale.py`). Un creux naturel est une terre fermée, aux bords tassés depuis
toujours : on ne voit pas dedans, et il ne s'effondre pas.

État : `game_state["trous"]` = `{tuile: [[r, c, profondeur_cm, r_tas, c_tas, mare], …]}`, prêt
pour le JSON, dans l'ordre où ils ont été creusés. `profondeur_cm` = ce qui reste ouvert ; le tas =
la parcelle où la dernière pelletée a été posée ; `mare` = la mare l'a gagné. La clé n'existe pas
tant qu'aucun trou n'est ouvert. Où il RESTE de la terre, et combien : `sim/tas_de_terre.py`.

Un trou que la mare a gagné (`sim/mare_agrandie.py`) en fait partie : il ne s'effondre plus.

L'EFFONDREMENT : chaque semaine MOUILLÉE (de l'eau dans le trou, ou une averse), les parcelles
plus hautes qui le bordent y glissent, chacune au prorata de son dénivelé, moins l'herbe la tient.
Ce que le trou gagne, elles le perdent, les tas aussi : la terre de la tuile ne change pas. Le tick n'appelle
`tick_trous` que si la clé existe : un monde où personne n'a creusé (le golden) n'en sait rien.
"""
from __future__ import annotations

import re

from fields.ecofields.constants import SEUIL_FLAQUE
from sim.mare_agrandie import COTES, gagner, partager, sous_l_eau
from sim.tas_de_terre import FERME_CM, oter

# Profondeur que des berges NUES comblent en une semaine mouillée, en cm [calé sur les mesures
# du tronçon 04, `sprints/meta/sprint_petits_correctifs/00_etat.md`].
GLISSE_CM = 0.5
# Part de ce glissement qu'une berge entièrement couverte (`couverture_sol` = 1) retient.
TENUE_COUVERT = 0.9


# --- Registre ----------------------------------------------------------------------------
def trou_en(game_state: dict, tuile: str, r: int, c: int) -> list | None:
    """L'entrée du registre à cette parcelle, None sur une terre fermée."""
    return next((t for t in game_state.get("trous", {}).get(tuile, ())
                 if t[0] == r and t[1] == c), None)


def est_un_trou(game_state: dict, tuile: str, r: int, c: int) -> bool:
    return trou_en(game_state, tuile, r, c) is not None


def marquer_trou(game_state: dict, tuile: str, r: int, c: int, retire_cm: float,
                 tas: tuple[int, int]) -> None:
    """Note un coup de bêche : un trou neuf, ou `retire_cm` de plus à celui qui est là."""
    trou = trou_en(game_state, tuile, r, c)
    if trou is None:
        game_state.setdefault("trous", {}).setdefault(tuile, []).append(
            [r, c, retire_cm, *tas, False])
    else:
        trou[2:5] = [trou[2] + retire_cm, *tas]


def combler(game_state: dict, tuile: str, r: int, c: int, cm: float) -> float:
    """`cm` de terre viennent d'être versés ici (altitude déjà montée) : le trou s'en trouve
    moins profond, ou refermé. Rend ce qui dépasse le sol d'origine ; tout, sans trou."""
    trou = trou_en(game_state, tuile, r, c)
    if trou is None:
        return cm
    dedans = min(cm, trou[2])
    trou[2] -= dedans
    # Remonté au-dessus de l'eau, ou refermé, il ne fait plus partie de la mare.
    trou[5] = (trou[5] and trou[2] >= FERME_CM
               and sous_l_eau(game_state["eco"][tuile], game_state["trous"][tuile], (r, c)))
    _oublier_refermes(game_state)
    return cm - dedans


def _oublier_refermes(game_state: dict) -> None:
    """Un trou refermé sort du registre ; le dernier emporte la clé."""
    ouverts = {tuile: reste for tuile, liste in game_state["trous"].items()
               if (reste := [t for t in liste if not _referme(t)])}
    if ouverts:
        game_state["trous"] = ouverts
    else:
        del game_state["trous"]


# --- Effondrement ------------------------------------------------------------------------
def tick_trous(game_state: dict, averse: bool) -> list[str]:
    """Une semaine de tous les trous, une fois l'eau de la semaine passée. `averse` = il est
    tombé une vraie pluie. Rend une ligne de log par trou refermé."""
    log, trous = [], game_state["trous"]
    for tuile, liste in trous.items():
        eco = game_state["eco"][tuile]
        partager(eco, liste)
        for (r, c), cm in _glisser(eco, liste, averse, gagner(eco, liste)).items():
            if cm < 0.0:
                oter(game_state, tuile, r, c, -cm)     # la berge était un tas : il s'use
        log += [ligne_referme(tuile, t[0], t[1]) for t in liste if _referme(t)]
    _oublier_refermes(game_state)
    return log


def _referme(trou: list) -> bool:
    return trou[2] < FERME_CM and not trou[5]


def _glisser(eco, liste: list, averse: bool, mare: set) -> dict[tuple[int, int], float]:
    """La terre qui tombe cette semaine dans les trous d'une tuile. Les parcelles de la `mare`
    n'en reçoivent ni n'en donnent. Rend ce que chaque parcelle a gagné ou perdu, en cm.

    📖 Tout est calculé sur l'état du DÉBUT, puis appliqué d'un coup : l'ordre des trous ne
    décide rien. Une berge peut être elle-même un trou, moins profond : elle se creuse alors
    de ce qu'elle donne, sinon deux trous voisins perdraient de la profondeur en route."""
    alt = eco.altitude
    glisse: dict[tuple[int, int], float] = {}
    for r, c, profondeur, *_ in liste:
        if (r, c) in mare or not (averse or eco.eau_surface.at_plot(r, c) > SEUIL_FLAQUE):
            continue
        deniveles = {}
        for dr, dc in COTES:
            berge = r + dr, c + dc
            if not (0 <= berge[0] < eco.rows and 0 <= berge[1] < eco.cols) or berge in mare:
                continue
            if (d := alt.at_plot(*berge) - alt.at_plot(r, c)) > 0.0:
                deniveles[berge] = d
        if not deniveles:
            continue
        pente = sum(deniveles.values())
        # Au plus la moitié du dénivelé : une berge ne passe jamais sous le trou qu'elle comble.
        apports = {b: min(d / 2.0, GLISSE_CM * d / pente
                          * (1.0 - TENUE_COUVERT * eco.couverture_sol.at_plot(*b)))
                   for b, d in deniveles.items()}
        total = sum(apports.values())
        part = min(1.0, profondeur / total)     # jamais plus que ce qui est ouvert
        for berge, cm in apports.items():
            glisse[berge] = glisse.get(berge, 0.0) - cm * part
            glisse[r, c] = glisse.get((r, c), 0.0) + cm * part
    for parcelle, cm in glisse.items():
        alt.add(*parcelle, cm)
    for trou in liste:
        trou[2] -= glisse.get((trou[0], trou[1]), 0.0)
    return glisse


# --- Voix : la ligne de log, écrite et relue ici, et les deux textes du carnet -------------
KIND = "trou_referme"
CONCEPT = "eau"
CARNET: dict[str, str] = {
    "descriptif": "Le trou que j'avais creusé {l} n'est plus là : la terre est revenue à niveau.",
    "interprétatif": "L'eau a refermé mon trou {l} : à chaque pluie, un peu des bords glissait "
                     "au fond, le tas d'abord. Des berges couvertes de plantes auraient tenu "
                     "plus longtemps.",
}
_RE = re.compile(r"🕳 Trou refermé \[([^\]]*)\] @\((\d+), (\d+)\)$")


def ligne_referme(tuile: str, r: int, c: int) -> str:
    """Tuile DANS la ligne : elle est écrite après les journaux des tuiles."""
    return f"  🕳 Trou refermé [{tuile}] @({r}, {c})"


def lire_referme(ligne: str) -> tuple[str, tuple[int, int]] | None:
    m = _RE.search(ligne)
    return (m.group(1), (int(m.group(2)), int(m.group(3)))) if m else None
