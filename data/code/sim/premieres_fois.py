"""
SYMBIOSE — sim/premieres_fois.py
Les PREMIÈRES FOIS du carnet (lire sous terre ①, EX-41) : la première plante qui a soif, les
premières feuilles pourpres, le premier réseau de champignons cassé par la bêche. Une seule
note de chaque par joueur, avec l'espèce et le lieu. Conception :
`docs/champs/sol/conception_lire_sous_terre.md`, point 1.
Trois autres viennent de la réserve (récolte gardée ②, D137) : la première récolte gâtée, la
première séchée, la première graine choisie. Leurs textes sont ici, avec les autres ; elles
sont guettées par `sim/reserve.py`.

  - `noter_semaine` : la soif et le pourpre, lus sur les plantes une fois la semaine jouée ;
    puis, sans note, chaque AUTRE espèce vue pourpre : une preuve de plus (DEC-62) ;
  - `noter_beche`   : le réseau cassé, au moment du geste ;
  - la LIGNE DE LOG, écrite et relue ici (patron `sim/fanaison.py`) : `sim/evenements.py` la
    passe au carnet, `sim/maitrise_detection.py` y lit une preuve ;
  - `PREMIERES` : le concept et les deux textes de chaque note, versés dans `sim/carnet.py`.

📖 Pédagogie — la CAUSE est gardée avec la note, le jour même. Au palier de maîtrise, le
carnet réécrit cette vieille note en disant pourquoi ; à ce moment-là la terre a changé, la
plante est peut-être morte, et il n'y a plus rien à mesurer. Même raison pour la durée : ces
notes échappent au repli des vieilles pages (`sim/journal.py`).

HORS TICK : le golden hache le log du moteur, une ligne de plus le ferait bouger. C'est le
pont qui appelle (`tools/simserver/premieres_pont.py`). Aucun hasard ; la seule écriture est
les listes `notees` et `reconnues`, que l'appelant possède.
"""
from __future__ import annotations

import re

from fields.sous_sol import racines_de
from fields.sous_sol.cellules import fenetre_de
from fields.sous_sol.fiches_reseaux import gene_du_reseau
from sim.semiologie import (SOIF_AU_FOND, SOIF_VISIBLE, cause_pourpre, leaf_symptoms, pourpre, secheresse,
                            soif_fond)
from sim.signes_visibles import SEUIL_TEINTE, pourpre_visible

SOIF = "premiere_soif"
POURPRE = "premier_pourpre"
RESEAU = "premier_reseau_casse"
PERTE = "premiere_perte"
SECHAGE_REUSSI = "premier_sechage"
GRAINE_CHOISIE = "premiere_graine_choisie"

_D, _I = "descriptif", "interprétatif"      # les deux registres du carnet
# (événement, cause) → concept qui l'explique, et ses deux textes. Descriptif : ce que je
# vois, sans la cause. Interprétatif : la cause, une fois le concept maîtrisé.
PREMIERES: dict[tuple[str, str], dict] = {
    (SOIF, "haut"): {
        "concept": "eau",
        _D: "Pour la première fois, une plante pique du nez : {e} {l}, feuilles molles et ternes.",
        _I: "Ma première plante assoiffée, {e} {l} : le haut de la terre avait séché, là où "
            "sont ses racines, quand le fond gardait encore de l'eau.",
    },
    (SOIF, "fond"): {
        "concept": "eau",
        _D: "Pour la première fois, une plante pique du nez : {e} {l}, feuilles molles et ternes.",
        _I: "Ma première plante assoiffée, {e} {l} : la terre avait séché jusqu'au fond, ses "
            "racines n'y trouvaient plus assez à boire.",
    },
    (POURPRE, "froid"): {
        "concept": "phosphore",
        _D: "Pour la première fois, des feuilles tournent au pourpre : {e} {l}, sans tache ni "
            "trou.",
        _I: "Mes premières feuilles pourpres, {e} {l} : la terre était trop froide pour lui "
            "donner son phosphore, et ce pourpre-là s'en va quand elle se réchauffe.",
    },
    (POURPRE, "pauvre"): {
        "concept": "phosphore",
        _D: "Pour la première fois, des feuilles tournent au pourpre : {e} {l}, sans tache ni "
            "trou.",
        _I: "Mes premières feuilles pourpres, {e} {l} : cette terre n'avait plus assez de "
            "phosphore pour elle, et le beau temps n'y changerait rien.",
    },
    # DEC-53 : le réseau ne donne que le phosphore qui manque. « Aide à trouver », jamais
    # « nourrit » : une plante rassasiée n'en reçoit rien.
    (RESEAU, "hote"): {
        "concept": "mycorhize",
        _D: "Pour la première fois, ma bêche a tranché des fils blancs dans la terre {l}, parmi "
            "les racines de {e}.",
        _I: "Mon premier réseau cassé {l} : ma bêche a coupé les champignons qui aident {e} à "
            "trouver son phosphore, et ils ne reviendront que lentement, par les bords.",
    },
    (RESEAU, "sans_hote"): {
        "concept": "mycorhize",
        _D: "Pour la première fois, ma bêche a tranché des fils blancs dans la terre {l}.",
        _I: "Mon premier réseau cassé {l} : ma bêche a coupé les champignons qui aident les "
            "racines à trouver leur phosphore, et ils ne reviendront que lentement, par les "
            "bords.",
    },
    # La réserve (récolte gardée ②). « Comestibilité » : ce qui se mange, et jusqu'à quand.
    (PERTE, "garde"): {
        "concept": "comestibilité",
        _D: "Pour la première fois, une récolte s'est gâtée sur l'étagère ({e}, {l}) : elle est "
            "molle et tachée, elle ne se mange plus.",
        _I: "Ma première récolte perdue ({e}, {l}) : une fois cueillie, elle vivait sur ses "
            "réserves ; quand elles s'épuisent, les moisissures s'installent. Chaque récolte a "
            "sa durée, et celle qui est perdue fait encore du compost.",
    },
    (SECHAGE_REUSSI, "sans_eau"): {
        "concept": "comestibilité",
        _D: "Pour la première fois, une récolte a fini de sécher à l'appentis ({e}, {l}) : la "
            "voilà ridée, légère, et elle ne s'abîme plus.",
        _I: "Ma première récolte séchée ({e}, {l}) : sans eau, les moisissures n'y poussent "
            "pas. Elle nourrit un peu moins, mais elle passera l'hiver.",
    },
    (GRAINE_CHOISIE, "fruit"): {
        "concept": "lignée",
        _D: "Pour la première fois, j'ai ouvert un fruit pour garder ses graines ({e}, {l}).",
        _I: "Mes premières graines choisies ({e}, {l}) : elles tiennent de ce pied, et de celui "
            "qui lui a donné son pollen. Garder les graines du fruit qui me plaît, c'est peser "
            "sur la lignée.",
    },
}
KINDS = frozenset(kind for kind, _ in PREMIERES)


# --- La soif et le pourpre, une fois la semaine jouée -------------------------------------
def _soif(plante, eco, saison) -> float:
    """La soif que montre le port de la plante, 0 si elle ne se voit pas. Même détecteur que
    la vue. La note accuse la terre : il faut donc que la terre soit sèche. Une plante peut
    aussi flétrir en terre fraîche, racines rongées ou pourries, vaisseaux rompus ; celle-là
    ne compte pas. Un pot non plus : il n'a ni haut ni fond."""
    if (plante.eau_recue is None or 1.0 - plante.eau_recue <= SOIF_VISIBLE
            or plante.eau_etages[0] >= SOIF_AU_FOND):
        return 0.0
    x = round(secheresse(plante, eco, saison), 3)
    return x if x >= SEUIL_TEINTE["secheresse"] else 0.0


def _pourpre(plante, eco, saison) -> float:
    if pourpre(plante, eco, saison) <= 0.0:
        return 0.0                              # le cas courant : inutile de lire les autres
    return pourpre_visible(leaf_symptoms(plante, eco, saison), saison)


def _dessinees(game_state: dict):
    """(tuile, sol, plante) de chaque plante vivante que l'écran dessine, tuile par tuile."""
    for tile in game_state.get("tiles") or ():
        eco = game_state["eco"][tile.tile_id]
        for plante in tile.plants:
            if plante.is_alive and plante.segments:
                yield tile, eco, plante


def noter_semaine(game_state: dict, notees: list, saison: str, reconnues: list,
                  compris: bool) -> list[str]:
    """Lignes à ajouter au log de la semaine jouée. La plante notée est celle qui montre le
    signe le plus fort : celle que le joueur a le plus de chances d'avoir vue. À égalité, la
    première dans l'ordre des tuiles. `notees` = les premières fois déjà écrites, `reconnues`
    = les espèces déjà vues pourpres ; complétées ici. `saison` = celle du snapshot qui suit.
    Ne coûte plus rien une fois les deux premières fois notées et le pourpre `compris`."""
    lignes = []
    if SOIF not in notees:
        lignes += _premiere_soif(game_state, notees, saison)
    if POURPRE not in notees or not compris:
        lignes += _pourpres(game_state, notees, saison, reconnues, compris)
    return lignes


def _premiere_soif(game_state: dict, notees: list, saison: str) -> list[str]:
    fort, vue = 0.0, None
    for tile, eco, plante in _dessinees(game_state):
        x = _soif(plante, eco, saison)
        if x > fort:
            fort, vue = x, (tile, eco, plante)
    if vue is None:
        return []
    tile, eco, plante = vue
    notees.append(SOIF)
    return [ligne_premiere(tile.tile_id, *plante.position, SOIF,
                           "fond" if soif_fond(plante, eco) else "haut", plante.name)]


def _pourpres(game_state: dict, notees: list, saison: str, reconnues: list,
              compris: bool) -> list[str]:
    """La première note, puis une ligne par espèce vue pourpre pour la première fois.

    📖 Pédagogie (DEC-62) — une plante pourpre ne prouve rien : c'est peut-être sa couleur.
    Le même pourpre sur la menthe, le thym et la carotte, voilà un signe. Chaque espèce neuve
    est donc une preuve ; la même revue dix fois n'apprend rien de plus."""
    premiere = POURPRE not in notees
    fort, vue, neuves = 0.0, None, []
    for tile, eco, plante in _dessinees(game_state):
        if not premiere and plante.name in reconnues:
            continue
        x = _pourpre(plante, eco, saison)
        if x > 0.0 and plante.name not in reconnues:
            reconnues.append(plante.name)
            neuves.append(plante.name)
        if x > fort:
            fort, vue = x, (tile, plante)
    lignes = []
    if premiere and vue:
        tile, plante = vue
        notees.append(POURPRE)
        neuves.remove(plante.name)              # la note est déjà la preuve de cette espèce
        lignes.append(ligne_premiere(tile.tile_id, *plante.position, POURPRE,
                                     cause_pourpre(plante), plante.name))
    return lignes if compris else lignes + [f"  {RECONNU}{nom}" for nom in neuves]


# --- Le réseau cassé, au moment du geste --------------------------------------------------
def noter_beche(tile, eco, r: int, c: int, notees: list) -> list[str]:
    """La ligne du premier réseau cassé, ou rien. À appeler AVANT `becher`, qui vide la
    parcelle ; l'appelant ne la garde que si le geste a eu lieu. Le réseau des RACINES seul :
    ceux du bois et de l'humus n'aident personne à trouver son phosphore, et la note le dirait
    à tort. L'espèce est celle de l'hôte qui a le plus de ses racines dans la parcelle."""
    if RESEAU in notees or eco.reseau_au_plot(r, c, "racines") <= 0.0:
        return []
    fort, hote, ici = 0.0, None, fenetre_de(eco).parcelle(r, c)
    for plante in tile.plants:
        if not plante.is_alive or gene_du_reseau(plante) <= 0.0:
            continue
        part = dict(racines_de(plante, eco)).get(ici, 0.0)
        if part > fort:
            fort, hote = part, plante
    return [ligne_premiere(tile.tile_id, r, c, RESEAU, "hote" if hote else "sans_hote",
                           hote.name if hote else "")]


# --- Ligne de log -------------------------------------------------------------------------
# `  🔎 Première fois [S] @(9, 13) : premier_pourpre, froid, Phacélie`
# Tuile DANS la ligne (écrite hors tick) ; espèce = nom affiché, vide s'il n'y en a pas.
MARQUEUR = "🔎"
# `  🔎 Pourpre reconnu : Menthe` : une preuve de plus, sans note au carnet (DEC-62).
RECONNU = f"{MARQUEUR} Pourpre reconnu : "
_RE = re.compile(r"🔎 Première fois \[([^\]]*)\] @\((\d+), (\d+)\) : ([a-z_]+), ([a-z_]+), (.*)$")


def ligne_premiere(tile_id, r: int, c: int, kind: str, cause: str, nom: str) -> str:
    return f"  {MARQUEUR} Première fois [{tile_id}] @({r}, {c}) : {kind}, {cause}, {nom}"


def lire_premiere(line: str):
    """(tile_id, (r, c), événement, cause, nom affiché) d'une première fois, sinon None."""
    if MARQUEUR not in line:
        return None
    m = _RE.search(line)
    if not m:
        return None
    return (m.group(1), (int(m.group(2)), int(m.group(3))), m.group(4), m.group(5), m.group(6))


def concept_de_ligne(line: str) -> str | None:
    """Le concept dont une ligne d'ici est une preuve ; None pour toute autre ligne."""
    if RECONNU in line:
        return PREMIERES[POURPRE, "froid"]["concept"]
    lu = lire_premiere(line)
    fiche = lu and PREMIERES.get((lu[2], lu[3]))
    return fiche["concept"] if fiche else None
