"""
SYMBIOSE — sim/actions/recolte.py
RÉCOLTER : prendre pour de vrai (D137, `docs/joueur/gestes/conception_recolte_gardee.md`
§3.1 et §3.2). Ce qu'on cueille quitte la plante et entre dans la réserve (`sim/reserve.py`).
Cueillir coûte, et ne rend plus de Vigueur : elle revient en mangeant.

  - Une seule question, posée par le joueur comme par l'automate : `disponible(plant, sem)` —
    combien de pièces mûres sur ce pied, et sinon pourquoi aucune.
  - Un clic en prend plus ou moins selon le palier de la technique « récolte ». Le prix, lui,
    est l'effort de la fiche × le nombre pris : la maîtrise fait gagner des clics, pas de la
    Vigueur.

📖 Rien ne se perd : un fruit pris n'est plus là pour tomber, il n'y a donc rien à déposer.
Pour un brin ou un pied, la part qu'on n'emporte pas retourne au sol, en proportion de ce
qui est pris.

Hors tick (geste joueur) → golden intact. Zéro RNG : les graines d'un fruit passent par
l'hérédité ordinaire (`sim/reproduction.py`).
"""
from __future__ import annotations

from typing import NamedTuple

from calendrier import saison_de, wiy_de
from fields.ecofields.constants import BIOMASS_EXPORT
from sim import maitrise, nourriture, reserve
from sim.quatre_feuilles import cueillir, est_quatre_feuilles
from sim.quetes import SEUIL_FLEURI   # « en fleur », comme le lisent les lettres
from sim.recolte_fiches import (BRIN, EFFORT_BRIN, FICHES, FRUIT, MOISSON, PIED, RIEN,
                                FicheRecolte)
from sim.reproduction import child_expression, find_father, graine_fertile, heredite
from sim.seeds import Seed
from sim.vigueur import combien_payables, spend
from sim.vigueur_plante import qi_local, sante
from sim.zoochorie import MUR
from .couts import _cle_espece
from .paillage import crediter_paille
from .taille_herbacee import semaines_rabattu

# Pièces prises par clic selon le palier de « récolte » ; au palier 5, tout le pied.
# Placeholder : c'est un nombre de clics, à juger en jeu (F5).
PAR_CLIC = {0: 1, 1: 1, 2: 3, 3: 10, 4: 30}

GRAINES_PAR_FRUIT = 2
# Une graine de fruit cueilli ne doit être la jumelle ni de sa sœur, ni de celle que le merle
# ou l'automne tirent la même semaine sur la même plante : seed décalé par ce canal réservé.
_SALT_GRAINE = 0x5EC01

QUATRE_FEUILLES = "quatre_feuilles"

# Pourquoi rien n'a été pris (`Prise.refus`) ; le pont en fait des mots.
R_RIEN, R_SANS_FRUIT, R_VERT, R_JEUNE = "rien", "sans_fruit", "vert", "jeune"
R_HIVER, R_PAS_EN_FLEUR, R_REPOUSSE, R_FATIGUE = "hiver", "pas_en_fleur", "repousse", "fatigue"


class Prise(NamedTuple):
    """Ce qu'un geste a cueilli. `nombre` = 0 → rien, sans dépense, et `refus` dit pourquoi."""
    espece: str
    organe: str
    nombre: int = 0
    effort: float = 0.0
    refus: str | None = None


def fiche_de(plant) -> FicheRecolte:
    return FICHES[_cle_espece(plant)]


def tuile_de(game_state: dict, plant):
    """La tuile qui porte cette plante, cherchée par identité ; None si aucune."""
    return next((t for t in game_state.get("tiles") or ()
                 if any(p is plant for p in t.plants)), None)


# --- Ce qui est là ------------------------------------------------------------------
def places_libres(plant, semaine: int) -> list[int]:
    """Les places de brin encore garnies, ou regarnies : un brin repousse à la vitesse d'une
    coupe (`semaines_rabattu`, gène `repousse`)."""
    duree = semaines_rabattu(plant)
    return [k for k in range(fiche_de(plant).brins)
            if k not in plant.brins_pris or semaine - plant.brins_pris[k] >= duree]


def _stade_atteint(plant, f: FicheRecolte) -> bool:
    """L'organe s'est-il formé ? Un brin existe dès son stade. Une racine se remplit PENDANT
    le sien : il faut l'avoir accompli, sinon on tirerait une carotte de quatre semaines."""
    stades = plant.plant_class.growth_stages
    k = next(i for i, s in enumerate(stades) if s.name == f.stade)
    if f.organe == PIED and plant.current_stage == k:
        return plant.age_weeks >= stades[k].duration_weeks
    return plant.current_stage >= k


def disponible(plant, semaine: int) -> tuple[int, str | None]:
    """`(nombre de pièces mûres, None)`, ou `(0, raison du refus)`. Lecture pure."""
    f = fiche_de(plant)
    if f.organe == RIEN:
        return 0, R_RIEN
    if f.organe == FRUIT:
        n = sum(x.nombre for x in plant.fruits if x.maturite >= MUR)
        return (n, None) if n else (0, R_VERT if plant.fruits else R_SANS_FRUIT)
    if not _stade_atteint(plant, f):
        return 0, R_JEUNE
    if f.organe != BRIN:
        return 1, None
    if saison_de(wiy_de(semaine)) == "hiver" and plant.plant_class.winter_strategy == "dormant":
        return 0, R_HIVER                 # une vivace qui dort n'a pas de feuille à donner
    if f.en_fleur and plant.floraison < SEUIL_FLEURI:
        return 0, R_PAS_EN_FLEUR
    n = len(places_libres(plant, semaine))
    return (n, None) if n else (0, R_REPOUSSE)


def devis(game_state: dict, player: str, plant, dispo: int,
          solde: float | None = None) -> tuple[int, float]:
    """`(pièces, Vigueur)` d'un clic sur ce pied, qui en porte `dispo` : ce que permet le
    palier de « récolte », et ce que le solde peut payer. Lu par le geste, et par l'automate
    qui répartit sa Vigueur avant d'agir (`solde` = ce qu'il lui reste à cet instant)."""
    effort = fiche_de(plant).effort
    par_clic = PAR_CLIC.get(maitrise.palier(game_state, player, "récolte"), dispo)
    n = combien_payables(game_state, player, effort, min(dispo, par_clic), solde)
    return n, effort * n


# --- Ce que vaut une pièce ------------------------------------------------------------
def nourrit_fruit(plant, eco, fruit) -> float:
    """Ce que rend UN fruit de cette cohorte, ventre vide : la fiche de l'espèce (D192) ×
    l'état de la plante, sa terre, la maturité et la taille du fruit."""
    return (nourriture.fiche(_cle_espece(plant)).nourrit * sante(plant) * fruit.maturite
            * qi_local(plant, eco) * plant.gene("vigueur") * plant.gene("taille_fruit"))


def nourrit_organe(plant, eco) -> float:
    """Même chose pour un brin, une racine, des grains. Pas de facteur de maturité : le stade
    demandé par la fiche dit déjà que l'organe est prêt."""
    return (fiche_de(plant).nourrit * sante(plant) * qi_local(plant, eco)
            * plant.gene("vigueur"))


# --- Prendre ------------------------------------------------------------------------
def prendre_brins(plant, semaine: int, nombre: int = 1, vise: int | None = None) -> int:
    """Prend jusqu'à `nombre` brins, celui visé d'abord (s'il est là), puis dans l'ordre des
    places. Renvoie combien l'ont été."""
    libres = places_libres(plant, semaine)
    if vise in libres:
        libres.remove(vise)
        libres.insert(0, vise)
    for k in libres[:nombre]:
        plant.brins_pris[k] = semaine
    return len(libres[:nombre])


def _graines(game_state: dict, plant, tile, eco, espece: str) -> list[Seed]:
    """Les graines d'un fruit, tirées maintenant : le père est cherché autour de la mère,
    comme à l'automne. Graine stérile sous ce climat (figuier) → aucune."""
    if not graine_fertile(plant.plant_class):
        return []
    seed, semaine = game_state.get("seed", 42), game_state.get("week", 0)
    pere = find_father(plant, tile.plants, tile, eco, seed, semaine)
    expression = {g: v for g, v in child_expression(plant).items() if abs(v - 1.0) > 1e-9}
    graines = []
    for k in range(GRAINES_PAR_FRUIT):
        genes, F = heredite(plant, pere, seed ^ (_SALT_GRAINE + k), semaine)
        graines.append(Seed(espece, genes, dict(expression), F))
    return graines


def _cueillir_fruits(game_state, plant, tile, eco, espece, n, vise, ranger) -> None:
    graines = _graines(game_state, plant, tile, eco, espece)
    murs = [x for x in plant.fruits if x.maturite >= MUR]
    if vise is not None:                              # la cohorte cliquée passe d'abord
        murs.sort(key=lambda x: x is not plant.fruits[vise])
    for fruit in murs:
        pris = min(n, fruit.nombre)
        if pris == 0:
            break
        ranger(pris, nourrit_fruit(plant, eco, fruit), fruit.masse, graines)
        fruit.nombre -= pris
        n -= pris
    plant.fruits = [x for x in plant.fruits if x.nombre > 0]


def _cueillir_organe(game_state, plant, tile, eco, f, n, vise, ranger) -> None:
    """Un brin, un pied, une moisson. La plante moissonnée ou tirée PART : elle n'est pas
    morte sur place, il n'y a donc ni squelette ni souche (jamais `deposer_mort`)."""
    nourrit = nourrit_organe(plant, eco)
    biomasse = (plant.current_stage + 1.0) * 0.4      # même barème que le tick récolte
    if f.organe == BRIN:
        prendre_brins(plant, game_state.get("week", 0), n, vise)
        biomasse *= n / f.brins
    if f.organe == MOISSON:
        # La paille va au stock de paillis : le sol la reverra quand le joueur paillera.
        crediter_paille(game_state, plant)
        emporte = biomasse * BIOMASS_EXPORT
    else:
        emporte = biomasse - eco.add_necromass(*plant.position, biomasse, harvested=True)
    ranger(n, nourrit, emporte / n, [])
    if f.organe != BRIN:
        tile.remove_plant(plant)


def recolter(game_state: dict, player: str, plant, eco, *,
             fruit_index: int | None = None, brin: int | None = None) -> Prise:
    """Cueille ce que porte `plant`, en commençant par le fruit ou le brin visé, et le met en
    réserve. Un fruit visé vert, ou un brin visé déjà pris, est un refus : on ne glisse pas
    vers un voisin que le joueur n'a pas montré. Aucun refus ne coûte de Vigueur ; un solde
    trop court fait prendre ce qu'on peut payer.

    Le trèfle à quatre feuilles passe AVANT la fiche : un trèfle ordinaire ne donne rien,
    celui-là se cueille une fois et garde son bonus (`sim/quatre_feuilles.py`)."""
    espece, f = _cle_espece(plant), fiche_de(plant)
    if est_quatre_feuilles(plant, game_state.get("seed", 0)):
        if not combien_payables(game_state, player, EFFORT_BRIN, 1):
            return Prise(espece, QUATRE_FEUILLES, refus=R_FATIGUE)
        spend(game_state, player, EFFORT_BRIN)
        cueillir(game_state, player, plant, eco)
        return Prise(espece, QUATRE_FEUILLES, 1, EFFORT_BRIN)

    semaine = game_state.get("week", 0)
    dispo, refus = disponible(plant, semaine)
    if refus is None and f.organe == FRUIT and fruit_index is not None \
            and plant.fruits[fruit_index].maturite < MUR:
        refus = R_VERT
    if refus is None and f.organe == BRIN and brin is not None \
            and brin not in places_libres(plant, semaine):
        refus = R_REPOUSSE
    if refus is not None:
        return Prise(espece, f.organe, refus=refus)
    n, effort = devis(game_state, player, plant, dispo)
    if n == 0:
        return Prise(espece, f.organe, refus=R_FATIGUE)
    spend(game_state, player, effort)

    tile = tuile_de(game_state, plant)
    pied = (tile.tile_id, plant.x_cm, plant.y_cm)

    def ranger(nombre, nourrit, masse, graines):
        reserve.ajouter(game_state, player, {
            "espece": espece, "organe": f.organe, "etat": reserve.FRAIS, "pied": pied,
            "semaine": semaine, "depuis": semaine, "nombre": nombre, "nourrit": nourrit,
            "gout": plant.gene(f"appetence_{f.gout}"), "masse": masse, "graines": graines})

    if f.organe == FRUIT:
        _cueillir_fruits(game_state, plant, tile, eco, espece, n, fruit_index, ranger)
    else:
        _cueillir_organe(game_state, plant, tile, eco, f, n, brin, ranger)
    return Prise(espece, f.organe, n, effort)
