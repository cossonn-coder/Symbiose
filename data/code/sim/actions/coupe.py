"""
SYMBIOSE — sim/actions/coupe.py
LA COUPE À LA LAME (sprint LAMES BORNÉES ①, D165).
Spec : `docs/joueur/outils/conception_bornes_outils.md` §1-§2.

Avant : le sécateur ouvrait deux verbes (`couper`, `tailler`) et le joueur choisissait.
Résultat F5 : on coupait un tronc au sécateur. Désormais :
  - le joueur ARME une lame (sécateur, coupe-branches, scie) et clique un segment :
    un seul geste, `couper` ;
  - le moteur BORNE : un segment plus gros que la lame ne le permet est REFUSÉ, sans
    dépense de Vigueur (code `borne`, exploitable au pont et à la vue) ;
  - le coût suit le TRAVAIL : `diam / capacité de la lame`, borné [FAIBLE, TRÈS
    ÉLEVÉ] — travailler à la limite de l'outil coûte cher, le bon outil est économe.
    Puis les allègements existants (maîtrise, usure de la lame) via `cout_action` ;
  - le moteur NOMME ce qui a été fait : segment ≤ `DIAM_TAILLE_CM` → « taillé »,
    au-delà → « coupé ». Le nom est consigné comme action (`tailler`/`couper`).

Philo #2 : la borne est une limite PHYSIQUE de l'outil, jamais un malus sur la plante ;
la réponse (débourrement, rejets de souche, bois au sol) reste émergente — l'effet est
celui de `tailler` (`gestes.appliquer_coupe`), partagé, pas dupliqué.
Philo #6 : aucune règle affichée ; le joueur découvre seul qu'il faut le bon outil.

OPT-IN : sans outils incarnés (bancs, façades) ou sous dispense, aucune lame n'est
identifiée → comportement du sécateur d'avant, SANS borne ni facteur de travail.
Le golden tourne sans joueur → jamais appelé → golden intact. Aucun RNG.

COUCHES : niveau `sim.actions`. Le registre (`sim.outils`) et les objets
(`sim.outils_objets`) importent `sim.actions.deblocage` → import PARESSEUX ici, comme
`couts.cout_action` pour l'usure (sinon cycle au chargement du paquet).
"""
from __future__ import annotations

from sim.vigueur import spend
from .couts import cout_action, _objets_action, COUTS, FAIBLE, TRES_ELEVE
from .deblocage import marquer_action
from .gestes import segment_vise, appliquer_coupe

# Seuil de NOM (= borne du sécateur, placeholder F5) : une coupe fine est une taille.
DIAM_TAILLE_CM = 2.0

# Noms d'outil lisibles dans les messages (jamais l'identifiant technique) :
# (« pour LE … », « AU … »). Sans lame identifiée (opt-in) : le sécateur d'avant.
LAME_LUE = {"secateur": ("le sécateur", "au sécateur"),
            "coupe_branches": ("le coupe-branches", "au coupe-branches"),
            "scie": ("la scie", "à la scie")}


def lame_qui_sert(game_state: dict, player: str) -> str | None:
    """La lame qui sert `couper` (en main d'abord, sinon portée, sinon possédée), ou
    None dans un monde sans outils incarnés ou sous dispense. Lecture pure."""
    from sim import outils_objets as OO   # paresseux : cycle sim.outils ↔ sim.actions
    from sim.outils import outil_servant
    objs = OO.objets(game_state, player)
    if objs is None or OO._dispense(game_state, player):
        return None
    return outil_servant(objs, "couper")


def diametre(plant, seg_id: int | None) -> float:
    """Diamètre (cm) du segment visé ; 0 s'il n'y a rien à couper (collet, sans
    squelette) — une coupe sans bois est le plus léger des travaux."""
    if seg_id is None:
        return 0.0
    return float(plant.segments[seg_id].thickness_cm)


def facteur_travail(lame: str | None, diam: float) -> float:
    """Multiplicateur du coût de base de `couper` : `MODERE·(diam/capacité)` borné
    [FAIBLE, TRÈS ÉLEVÉ], ramené au coût de base. 1.0 sans lame identifiée (opt-in)."""
    if lame is None:
        return 1.0
    from sim.outils import capacite_coupe   # paresseux (cycle, voir en-tête)
    base = COUTS["couper"]
    _, capacite = capacite_coupe(lame)
    return min(max(base * diam / capacite, FAIBLE), TRES_ELEVE) / base


def nom_coupe(diam: float) -> str:
    """Ce que le moteur dit avoir fait : `tailler` (fin) ou `couper` (gros)."""
    return "tailler" if diam <= DIAM_TAILLE_CM else "couper"


def couper(game_state: dict, player: str, plant, eco, *, segment_id: int | None = None,
           cible: str = "apex", garder_bois: bool = False) -> dict:
    """Couper un segment avec la lame tenue. Renvoie un bilan :
    `{fait, nom, refus, outil, cout, diam_cm, message}` :
      - `refus = "borne"`   : segment trop gros pour la lame — AUCUNE dépense ;
      - `refus = "vigueur"` : coût non payé en entier (le solde a été drainé, contrat
                              binaire de `spend`, comme `tailler`) — rien n'est coupé ;
      - `nom` (`tailler`/`couper`) : ce qui a été fait, consigné comme action.
    La maîtrise « taille » est créditée par le pont (objets de `couper`, `OBJETS_TOUCHES`)
    quel que soit le nom — pas de second crédit ici."""
    seg_id = segment_vise(plant, cible, segment_id)
    diam = diametre(plant, seg_id)
    lame = lame_qui_sert(game_state, player)
    pour_la, a_la = LAME_LUE.get(lame, LAME_LUE["secateur"])
    bilan = {"fait": False, "nom": None, "refus": None, "outil": lame,
             "cout": 0.0, "diam_cm": diam, "message": ""}
    if lame is not None:
        from sim.outils import capacite_coupe   # paresseux (cycle, voir en-tête)
        borne, _ = capacite_coupe(lame)
        if borne is not None and diam > borne:
            bilan.update(refus="borne", message=f"trop gros pour {pour_la}")
            return bilan
    cost = (cout_action(game_state, player, "couper", _objets_action("couper", plant))
            * facteur_travail(lame, diam))
    bilan["cout"] = cost
    if spend(game_state, player, cost) < 1.0:
        bilan.update(refus="vigueur", message="Vigueur insuffisante — rien coupé")
        return bilan
    appliquer_coupe(game_state, player, plant, eco, seg_id, garder_bois)
    nom = nom_coupe(diam)
    marquer_action(game_state, player, nom)
    bilan.update(fait=True, nom=nom,
                 message=("taillé" if nom == "tailler" else "coupé")
                 + f" {a_la} : {plant.name}")
    return bilan
