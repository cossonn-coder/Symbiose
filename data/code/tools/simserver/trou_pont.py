"""
SYMBIOSE — tools/simserver/trou_pont.py
Ce que le TROU laisse voir (lire sous terre ③, EX-43, 0.6.64) : de quoi dessiner ses parois.

  - commande `coupe {tile, r, c}` → `{coupe: {…}}`. Sur une parcelle que personne n'a creusée :
    `coupe` null et `refus: "terre_fermee"`, on ne voit pas sous une terre fermée ;
  - `coupe` dans la réponse de `creuser`, quand le geste a réussi dans une tuile : la vue n'a pas
    à redemander. Rien dans la ceinture : `creuser` y vise un secteur, pas une parcelle ;
  - `trous` du snapshot, `{tuile: [[r, c, profondeur_cm, r_tas, c_tas, mare], …]}` : où l'on
    peut demander une coupe, ce qui reste ouvert, la parcelle où la terre a été posée (une voisine,
    ou plus loin), et si la mare a gagné ce trou : il ne se comblera plus. Un trou refermé en sort ; clé absente tant qu'aucun n'est ouvert (`sim/trous.py`).
  - `tas_de_terre` du snapshot, `{tuile: [[r, c, cm], …]}` (0.6.69) : où il reste de la terre
    rejetée, et combien ; c'est là que `porter_terre` peut puiser. Même règle d'absence.

La coupe : `etages`, trois, de haut en bas (0-20, 20-60, 60-200 cm), et `reseaux`, les quatre
réseaux de champignons, de 0 à 1 ; ils ne vivent que dans le haut. Un étage :
  - `terre` : terre, argile, sable ou roche ;
  - `eau` : part de la réserve, 0 = vide, 1 = pleine ; `gorge` : l'eau a pris la place de l'air ;
  - `racines` : les trois plantes les plus présentes À CET ÉTAGE, la plus dense d'abord. Chacune a
    son identité du snapshot (`tile`, `species`, `x_cm`, `y_cm` dans SA tuile, qui peut être la
    voisine), `ligneux`, et sa `densite` : celle de `fields/sous_sol/presence.py` (1 = la moyenne
    de ses parcelles, plus au pied, moins au loin) × la part de ses racines à cet étage.

📖 Pédagogie — tout est déjà dans le moteur ; le pont ne fait que réunir ce que voit UN trou. Les
seuils de l'eau en trop sont ceux des racines (`HUM_EXCES` en haut, `lire_eau` dessous) : la paroi
est dite gorgée quand les plantes le sentent, ni avant ni après.

Lecture : aucun champ n'est modifié, aucune Vigueur dépensée.
"""
from __future__ import annotations

from fields.ecofields.constants import HUM_EXCES
from fields.sous_sol import etages_de, sous_sol_du_monde
from fields.sous_sol.eau import eau_et_air, etages_dessous
from fields.sous_sol.fiches_reseaux import FICHES
from fields.sous_sol.presence import relever
from fields.sous_sol.service import lire_eau
from sim.trous import est_un_trou, trou_en

PLANTES_PAR_ETAGE = 3


def ou_va_la_terre(gs: dict, tuile: str, r: int, c: int) -> str:
    """Après un coup de bêche : la terre est-elle contre le trou, ou a-t-il fallu la porter ?"""
    r_tas, c_tas = trou_en(gs, tuile, r, c)[3:5]
    return ("la terre posée à côté" if abs(r_tas - r) + abs(c_tas - c) == 1
            else "la terre portée un peu plus loin")


def trous_du_snapshot(gs: dict) -> dict:
    """Les trous ouverts, en copie : le registre, lui, change au fil des semaines."""
    return {tuile: [[r, c, round(cm, 1), *reste] for r, c, cm, *reste in liste]
            for tuile, liste in gs["trous"].items()}


def tas_du_snapshot(gs: dict) -> dict:
    """Les tas de terre, en copie."""
    return {tuile: [[r, c, round(cm, 1)] for r, c, cm in liste]
            for tuile, liste in gs["tas_de_terre"].items()}


def _elle_meme(plante):
    """La « lecture » du relevé (`presence.py`) : ici, la plante entière."""
    return plante


def coupe_du_trou(gs: dict, tuile: str, r: int, c: int) -> dict:
    """La terre de la parcelle, étage par étage, telle qu'elle est maintenant."""
    eco = gs["eco"][tuile]
    sol = sous_sol_du_monde(gs)
    cellule = eco.sous_sol.parcelle(r, c)
    racines = _racines_par_etage(gs, cellule, sol.etages(cellule))
    return {"tile": tuile, "r": r, "c": c,
            "etages": [{"terre": terre, "eau": eau, "gorge": gorge, "racines": plantes}
                       for terre, (eau, gorge), plantes
                       in zip(eco.profil, _eau_par_etage(eco, sol, r, c, cellule), racines)],
            "reseaux": {nom: round(eco.reseau_au_plot(r, c, nom), 3) for nom in FICHES}}


def _eau_par_etage(eco, sol, r: int, c: int, cellule: int) -> list[tuple[float, bool]]:
    """(part de la réserve, gorgé ?) du haut, du milieu et du fond."""
    ordinaire, terres_gorgees, _, mm, (cc, reserve, _), _ = lire_eau(sol, cellule)
    reserves = (reserve, *etages_dessous(eco.profil)[:2])
    # Dessous, une terre gorgée n'offre plus rien aux racines ordinaires, et tout aux autres.
    gorges = (eau_et_air(eco.humidite.data[r][c], cc) > HUM_EXCES,
              ordinaire[1] < terres_gorgees[1], ordinaire[2] < terres_gorgees[2])
    return [(round(min(1.0, w / plein), 3), gorge)
            for w, plein, gorge in zip(mm, reserves, gorges)]


def _racines_par_etage(gs: dict, cellule: int, etages: int) -> list[list[dict]]:
    """Les plantes les plus présentes à chaque étage, tuiles voisines comprises. `etages` =
    combien portent des racines ici : la roche les arrête."""
    presentes = [(tile.tile_id, plante, densite) for tile in gs["tiles"]
                 for plante, densite in relever([(gs["eco"][tile.tile_id], tile.plants)],
                                                _elle_meme).get(cellule, ())]
    par_etage = []
    for etage in range(3):
        vues = [{"tile": tuile, "species": p.plant_class.__name__, "x_cm": p.x_cm, "y_cm": p.y_cm,
                 "ligneux": bool(getattr(p.plant_class, "ligneux", False)),
                 "densite": round(densite * etages_de(p)[etages][etage], 3)}
                for tuile, p, densite in presentes]
        vues = [v for v in vues if v["densite"] > 0.0]
        # À densité égale, la place départage : jamais l'ordre des listes du moteur.
        vues.sort(key=lambda v: (-v["densite"], v["tile"], v["x_cm"], v["y_cm"], v["species"]))
        par_etage.append(vues[:PLANTES_PAR_ETAGE])
    return par_etage


class TrouCmdMixin:
    """La commande `coupe`."""

    def cmd_coupe(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "coupe avant init"}
        gs = self.engine.game_state
        tile = next((t for t in gs["tiles"] if t.tile_id == msg.get("tile")), None)
        r, c = msg.get("r"), msg.get("c")
        if (tile is None or type(r) is not int or type(c) is not int
                or not (0 <= r < tile.grid_rows and 0 <= c < tile.grid_cols)):
            return {"ok": False, "error": "coupe : tile + r/c dans la tuile requis"}
        if not est_un_trou(gs, tile.tile_id, r, c):
            return {"ok": True, "coupe": None, "refus": "terre_fermee"}
        return {"ok": True, "coupe": coupe_du_trou(gs, tile.tile_id, r, c)}
