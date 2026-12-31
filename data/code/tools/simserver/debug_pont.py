"""
SYMBIOSE — tools/simserver/debug_pont.py
Raccourcis DEBUG du pont (retour F5 voix narratives, demande Nico). Permettent de
tester l'AFFICHAGE des voix sans jouer jusqu'à la maîtrise réelle. Étiquetés
« debug » côté vue (touches F8/F9/F10).

GARDE-FOU DE COUCHE : comme tout le pont, ces helpers vivent AU-DESSUS du tick,
opt-in joueur — `engine`/`fields`/`plants` ne les importent JAMAIS. Le golden
tourne le moteur SANS serveur → jamais appelés → golden intact. Ils écrivent
DIRECTEMENT l'état de maîtrise (bypass de la progression monotone § normal) : c'est
assumé, c'est du debug, jamais un chemin de jeu.
"""
from __future__ import annotations

from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from sim import maitrise as M
from sim import maitrise_detection as MD
from sim import pages
from sim.actions import observer
from sim.pages_corpus import PAGES
from sim.signes_corpus import SIGNES
from fields.faune_encyclo import FAUNE_ENCYCLO
from fields.fongique import REGISTRE_FONGIQUE
from sim.encyclopedie_types import CHAMPIGNONS, CONCEPTS
from sim.champignon_manger import pousser_debug
from sim.outils_objets import dispenser   # outils d'office au forçage (outils incarnés ①)

from .champignon_route import carpophores_compacts
from .fenetre_meteo_pont import MARQUEUR_FENETRE, MARQUEUR_ANEMOMETRE, bloc_instruments

from .maitrise_pont import _CLE_DE_CLASSE, _CONCEPT_REPRO_BIPARENTAL

PALIER_DEBUG = 3   # « maîtrise » — le seuil qui ouvre magazine + pages + interprétatif

# Concepts transversaux connus : stagnations canoniques ∪ pollinisation ∪ concepts
# portés par le corpus de pages (pour révéler leurs pages au forçage). Dérivé, non
# dupliqué.
_CONCEPTS = (set(MD.CONCEPT_PAR_STAGNATION.values())
             | {_CONCEPT_REPRO_BIPARENTAL}
             | {PAGES[pid]["concept"] for pid in PAGES}
             | {s["concept"] for s in SIGNES.values()})   # PLANTE ASSEMBLÉE ⑥


def forcer_palier_3(game_state: dict, player: str) -> int:
    """DEBUG : crédite le palier 3 sur toutes les espèces du catalogue + les
    concepts transversaux, et révèle une page « récompense » par concept. Débloque
    d'un coup magazine (offres), carnet interprétatif et pages. Renvoie le nombre
    d'objets crédités."""
    st = M.ensure_player_maitrise(game_state, player)
    # + la faune nommée (⑥) : son nom se révèle au même seuil (info-bulle ⑦) ;
    # + les champignons, par espèce (sol qui respire ⑤ : même règle de nom), et les réseaux ;
    # + tout l'onglet concept : une fiche neuve s'ouvre ici sans qu'on y pense (EX-42).
    objets = (set(PLANT_CATALOGUE) | set(PERENNIAL_CATALOGUE) | _CONCEPTS
              | CONCEPTS | set(FAUNE_ENCYCLO) | CHAMPIGNONS)
    for objet in objets:
        st["objets"][objet] = {"palier": PALIER_DEBUG, "preuves": 0}
    for concept in _CONCEPTS:
        pages.reveler_page(game_state, player, robinet="récompense",
                           contexte={"concept": concept})
    # OUTILS INCARNÉS ① : ce raccourci ouvre des gestes savants d'un coup ; il donne
    # aussi les outils d'office (drapeau explicite), sinon ils resteraient inertes.
    dispenser(game_state, player)
    return len(objets)


def reset_maitrise(game_state: dict, player: str) -> None:
    """DEBUG : remet la maîtrise ET les pages du joueur à zéro (état muet des voix
    depuis le début). Annule `forcer_palier_3`."""
    game_state.setdefault("maitrise", {})[player] = {"objets": {}}
    game_state.setdefault("pages", {})[player] = set()


def observer_toutes_presentes(game_state: dict, player: str) -> int:
    """DEBUG : découvre d'un coup toutes les espèces VIVANTES du terrain (l'ancien
    comportement automatique, désormais à la demande) — pour remplir l'encyclopédie
    sans survoler chaque plante. Renvoie le nombre de nouvelles découvertes."""
    n = 0
    for tile in game_state.get("tiles", []):
        for p in tile.plants:
            if not p.is_alive:
                continue
            cle = _CLE_DE_CLASSE.get(p.plant_class)
            if cle and observer(game_state, player, cle):
                n += 1
    return n


def ouvrir_instruments_meteo(game_state: dict, player: str) -> dict:
    """DEBUG (fenêtre météo ③) : pose d'un coup les marqueurs de la fenêtre météo, de
    la girouette et de l'anémomètre — pour voir les trois instruments au F5 sans
    attendre la pluie ni la lettre. Renvoie les trois booléens du bloc joueur."""
    from sim.actions.deblocage import marquer_action, marquer_evenement
    from sim.outils import OUTILS
    marquer_evenement(game_state, player, MARQUEUR_FENETRE)
    marquer_evenement(game_state, player, MARQUEUR_ANEMOMETRE)
    marquer_action(game_state, player, OUTILS["girouette"]["marqueur"])
    return bloc_instruments(game_state, player)


def pousser_carpophore(game_state: dict, tile_id, r, c, espece: str = "psilocybe") -> dict:
    """DEBUG (D112 ②) : fait pousser un carpophore `espece` au plot `(r, c)` de la
    tuile, pour la semaine affichée, par la mémoire de perception de
    `sim/champignon_manger` → info-bulle, cueillette, vision et overdose comme en
    jeu. Réponse : `{ok, carpophores}` (bloc complet, format du snapshot, pour que
    la vue l'affiche sans attendre la semaine suivante) ou `{ok: False, error}`."""
    tile = next((t for t in game_state["tiles"] if t.tile_id == tile_id), None)
    if tile is None:
        return {"ok": False, "error": f"tuile introuvable : {tile_id!r}"}
    if espece not in REGISTRE_FONGIQUE:
        return {"ok": False, "error": f"espèce fongique inconnue : {espece!r}"}
    eco = game_state["eco"][tile_id]
    if (not all(isinstance(v, int) and not isinstance(v, bool) for v in (r, c))
            or not (0 <= r < eco.rows and 0 <= c < eco.cols)):
        return {"ok": False, "error": f"plot hors tuile : {(r, c)!r}"}
    pousser_debug(game_state, tile_id, r, c, espece)
    return {"ok": True, "espece": espece,
            "carpophores": {t.tile_id: carpophores_compacts(game_state, t)
                            for t in game_state["tiles"]}}
