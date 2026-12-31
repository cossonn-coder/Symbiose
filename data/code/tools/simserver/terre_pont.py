"""
SYMBIOSE — tools/simserver/terre_pont.py
Quand s'ouvrent les fiches de la TERRE (lire sous terre ②, EX-42) : les quatre réseaux de
champignons (`sim/reseau_encyclo.py`) et le concept « profondeurs » (`sim/concept_corpus.py`).

  - un RÉSEAU s'ouvre au premier de ses champignons survolé, puis gagne un niveau par saison où
    le joueur en revoit un : la règle des bêtes et des champignons (`sim/signes.crediter_saison`).
    Deux portes de plus : celui des racines s'ouvre aussi au premier réseau cassé par la bêche ;
    le parasite, au premier arbre attaqué, et chaque saison où il en attaque un compte aussi. Un
    jardin sans forêt peut attendre plus de deux ans le premier champignon parasite ;
  - les PROFONDEURS s'ouvrent au premier trou creusé ou à la première soif. Chaque trou, et
    chaque soif que le joueur a levée (`sim/maitrise_detection.py`), est une preuve de plus.

HORS TICK, comme tout le pont : le golden n'en sait rien. Aucun hasard.
"""
from __future__ import annotations

from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol.fiches_reseaux import PARASITE, RACINES
from sim import maitrise as M
from sim.actions import observer
from sim.carnet import SEUIL_CARNET
from sim.engine.racines import pression_parasite
from sim.maitrise_detection import CONCEPT_PROFONDEURS
from sim.premieres_fois import RESEAU, SOIF
from sim.reseau_encyclo import cle_reseau
from sim.signes import crediter_saison

# Ce qu'un geste apprend de la terre, en plus de sa technique et de ses outils.
CONCEPTS_DU_GESTE = {"creuser": (CONCEPT_PROFONDEURS,)}


def voir_reseau(gs: dict, player: str, nom: str, semaine: int | None) -> None:
    """Le joueur a sous les yeux un signe du réseau `nom`. `semaine` None : sans crédit."""
    cle = cle_reseau(nom)
    nouveau = observer(gs, player, cle)
    if semaine is not None:
        crediter_saison(gs, player, cle, semaine, decouverte=nouveau)


def voir_champignon(gs: dict, player: str, espece: str, semaine: int | None) -> None:
    voir_reseau(gs, player, REGISTRE_FONGIQUE[espece].reseau, semaine)


def lire_evenement(gs: dict, player: str, kind: str, semaine: int) -> None:
    """Une première fois du carnet ouvre aussi la fiche de la terre dont elle parle."""
    if kind == RESEAU:
        voir_reseau(gs, player, RACINES.nom, semaine)
    elif kind == SOIF:
        observer(gs, player, CONCEPT_PROFONDEURS)


def chercher_arbre_attaque(gs: dict, player: str, semaine: int) -> None:
    """Le parasite ronge-t-il un arbre, cette semaine ? On ne regarde plus une fois la fiche
    complète, et on s'arrête au premier trouvé."""
    if M.palier(gs, player, cle_reseau(PARASITE.nom)) >= SEUIL_CARNET:
        return
    for tile in gs.get("tiles") or ():
        eco = gs["eco"][tile.tile_id]
        if any(p.is_alive and pression_parasite(p, eco) > 0.0 for p in tile.plants):
            voir_reseau(gs, player, PARASITE.nom, semaine)
            return
