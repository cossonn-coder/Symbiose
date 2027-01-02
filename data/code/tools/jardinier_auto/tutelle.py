# SYMBIOSE — tools/jardinier_auto/tutelle.py
# QUI l'automate prend-il en charge ? (§3, Q3 tranché). La tutelle vise les plantes
# CULTIVÉES (semées par le joueur/scénario). Le moteur ne porte AUCUN attribut
# `cultive` sur `PlantInstance` : la distinction cultivé/féral vit dans la détection
# de maîtrise comme un ENSEMBLE DE ZONES `(tile_id, r, c)` (`replante`), alimenté par
# `planter`/succession (`sim.maitrise_detection.marquer_replante`). On s'y RABAT
# plutôt que d'inventer un champ (le kickoff ② l'interdit).
#
# Lecture du set `replante` : le moteur n'expose qu'un accesseur privé
# `_detection`. On le lit ICI (couche tools AU-DESSUS de sim → import légitime),
# derrière une façade — si le moteur publie un jour un getter public, un seul point
# à changer. AUCUNE écriture moteur : `zones_cultivees` est pure lecture.

from __future__ import annotations

from sim import maitrise_detection as MD

JEUNE_ANS = 1.0   # en dessous, une plante est « jeune » : le même seuil que la chronique


def zones_cultivees(game_state: dict, player: str) -> set:
    """L'ensemble des zones `(tile_id, r, c)` déclarées CULTIVÉES par le joueur.
    Copie défensive (le set moteur ne doit pas fuiter/être muté par l'automate)."""
    return set(MD._detection(game_state, player)["replante"])


def sous_tutelle(plant, tile_id: str, cultivees: set) -> bool:
    """La plante est-elle une CULTIVÉE vivante prise en charge ? Vraie ssi elle est
    vivante ET son plot-foyer est dans le set `cultivees`. Une férale (zone hors
    set) n'est JAMAIS soignée — elle peut seulement être la CIBLE d'un désherbage
    (§4). Si `cultivees` est vide (aucune zone déclarée), personne n'est sous
    tutelle : c'est au banc/serveur de déclarer le jardin (`marquer_jardin_cultive`)."""
    if not plant.is_alive:
        return False
    r, c = plant.position
    return (tile_id, r, c) in cultivees


def est_ferale(plant, tile_id: str, cultivees: set) -> bool:
    """Symétrique : une plante vivante dont le plot-foyer n'est PAS cultivé. Sert au
    diagnostic de concurrence férale et au désherbage (§4)."""
    if not plant.is_alive:
        return False
    r, c = plant.position
    return (tile_id, r, c) not in cultivees


def a_arracher(plant, tile_id: str, cultivees: set, posees: set) -> bool:
    """Le désherbage laisse vivre la relève (DEC-23) : une férale s'arrache, sauf un ligneux
    (arbre, mais aussi thym, lavande, lierre…) et sauf le JEUNE, moins d'un an, d'une espèce
    posée au jardin. Passé un an, une herbe venue seule redevient une mauvaise herbe : à
    l'ouverture du monde `full`, tout le catalogue est posé, épargner ces espèces à tout âge
    ne laisserait rien à désherber."""
    if not est_ferale(plant, tile_id, cultivees):
        return False
    if getattr(plant.plant_class, "ligneux", False):
        return False
    return (plant.age_years >= JEUNE_ANS
            or MD._CLE_DE_CLASSE.get(plant.plant_class) not in posees)


def especes_posees(game_state: dict, player: str) -> set:
    """Les espèces posées au jardin (clés du catalogue) ; vide si rien n'a été relevé."""
    return MD.especes_posees(game_state, player) or set()


def relever_especes_posees(engine, player: str) -> None:
    """Retient les espèces du jardin à l'OUVERTURE : plantes vivantes et graines plantées.
    Plus tard, des herbes venues seules s'y mêleraient."""
    for tile in engine.tiles:
        MD.noter_especes_posees(engine.game_state, player, (
            MD._CLE_DE_CLASSE[p.plant_class] for p in tile.plants if p.is_alive))
        MD.noter_especes_posees(engine.game_state, player, (
            g.species for grains in tile.grains_en_attente.values() for g in grains if g.cultive))


def marquer_jardin_cultive(engine, player: str) -> int:
    """DÉCLARE toutes les plantes vivantes courantes comme cultivées (setup de banc
    /serveur, HORS TICK). Au montage d'un monde `full`, les plantes initiales sont
    les SECTORS plantées — le jardin du joueur ; les férales n'arrivent qu'ensuite
    par succession et resteront hors du set. Déterministe (itération sur listes).
    Renvoie le nombre de zones marquées. Réservé aux appelants (banc, sim_server) —
    l'automate lui-même ne marque jamais. Un banc sans pont n'a pas relevé ses espèces
    posées à l'ouverture : on le fait ici."""
    gs = engine.game_state
    if MD.especes_posees(gs, player) is None:
        relever_especes_posees(engine, player)
    n = 0
    for tile in engine.tiles:
        for plant in tile.plants:
            if plant.is_alive:
                r, c = plant.position
                MD.marquer_replante(gs, player, tile.tile_id, r, c)
                n += 1
    return n
