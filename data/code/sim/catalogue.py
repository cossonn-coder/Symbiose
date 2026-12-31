"""
SYMBIOSE — sim/catalogue.py
COMMANDER au catalogue, recevoir un COLIS (sprint OUTILS INCARNÉS ④, dette D149).
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §5.

Le catalogue, c'est le magazine (`sim/magazine.py`) étendu aux OBJETS : on y
commande les outils qu'on n'a pas au départ et qu'on ne construit pas à
l'Atelier (provenance `catalogue` du registre `sim/outils.py`), et les matériaux
(botte de paille). La Vigueur paie la commande, comme au magazine.

Le chemin d'un objet commandé, en trois temps :
  1. `commander`      : Vigueur payée en entier ou refus → l'objet part `en_route` ;
  2. `livrer_colis`   : au pas hebdomadaire suivant (hook de la boucle, gardé), tout
                        ce qui est en route arrive en COLIS à la boîte aux lettres ;
  3. `prendre_colis`  : clic sur la boîte → on prend TOUS les colis ; l'outil passe
                        en main (celui qu'on tenait part à l'Atelier), les objets de
                        pose vont à l'abri, ceux de l'ÉTABLI (meule, étau…, clé
                        `rangement`) à l'Atelier, la girouette sur la cheminée (rien
                        que son marqueur), la matière va au stock de mulch, la tonne
                        à eau attend d'être posée (`sim/tonne.py`), un jeune arbre
                        attend dans son pot, près de la boîte (`sim/jeune_arbre.py`).
L'outil n'est À SOI (marqueur `posseder_*`, chaîne de déblocage) qu'une fois le
colis pris — pas à la commande.

RACHAT (règle tranchée au ④) : un outil possédé ne se recommande pas, SAUF si son
métal est très rouillé (`metal < SEUIL_RACHAT` : l'arrosoir percé). Le neuf
REMPLACE l'ancien à la prise du colis (l'ancien est jeté).

MONDE SANS OUTILS INCARNÉS (smoke, bancs : pas d'état `outils_objets`) : rien n'est
rangé à l'abri ni ne se construit → le catalogue offre AUSSI les outils `depart` /
`atelier` (comportement d'avant : tout s'obtenait contre Vigueur).

État JSON lisible, par avatar : `game_state["boite"][player]` = {`en_route`: [...],
`colis`: [...], `lues`: [...]} ; un article = {`objet`, `type`: outil|materiau|a_poser|
jeune_arbre}.
`lues` (lettres déjà ouvertes) est tenu par `sim/boite_aux_lettres.py`.

COUCHES : niveau `sim`, au-dessus du tick ; le hook de la boucle l'importe
paresseusement (comme l'usure ②). Aucun RNG. Le golden tourne sans joueur → aucune
clé `boite` → hook jamais appelé → golden intact.
"""
from __future__ import annotations

from sim import maitrise, vigueur
from sim.actions.deblocage import marquer_action, evaluer_deblocages, condition_remplie
from sim.actions.paillage import mulch_stock
from sim import jeune_arbre, tonne
from sim.outils import OUTILS, MATERIAUX, _possede, est_objet, rangement_pret
from sim import outils_objets as OO
from sim.brouette import trop_lourd
from sim.outils_usure import lieu_abri   # ABRI DE JARDIN ① : où arrive un outil hors colis

CLE = "boite"

# Rachat d'un outil au métal très rouillé (arrosoir percé). Placeholder F5 : sous
# le seuil `rouille` lisible (0,75, `sim/outils_usure.py`), là où l'arrosoir ne
# livre plus qu'environ la moitié de sa dose.
SEUIL_RACHAT = 0.25


# --- État -----------------------------------------------------------------------
def etat(game_state: dict, player: str) -> dict:
    """La boîte de l'avatar, créée à la volée (premier usage ou init d'un monde de jeu)."""
    return game_state.setdefault(CLE, {}).setdefault(
        player, {"en_route": [], "colis": [], "lues": []})


def _attendus(game_state: dict, player: str) -> set[str]:
    """Objets déjà commandés : en route ou en colis à la boîte (lecture pure)."""
    b = (game_state.get(CLE) or {}).get(player) or {}
    return {a["objet"] for a in b.get("en_route", []) + b.get("colis", [])}


# --- Offre ----------------------------------------------------------------------
def _rachetable(game_state: dict, player: str, outil: str) -> bool:
    """L'outil possédé dont le métal est très rouillé peut être recommandé."""
    obj = (OO.objets(game_state, player) or {}).get(outil)
    return (obj is not None and obj["lieu"] != "boite"
            and obj["pieces"].get("metal", 1.0) < SEUIL_RACHAT)


def _outil_offert(game_state: dict, player: str, outil: str, spec: dict) -> bool:
    if "requiert" in spec and not condition_remplie(game_state, player, spec["requiert"]):
        return False                    # la girouette attend la fenêtre météo
    if not rangement_pret(game_state, player, spec):
        return False                    # un objet d'établi attend l'Atelier bâti
    if outil in _attendus(game_state, player):
        return False                    # déjà commandé
    if _possede(game_state, player, spec["marqueur"]):
        return _rachetable(game_state, player, outil)
    if spec.get("offre"):
        return True
    # Monde sans outils incarnés : ni kit de départ, ni construction.
    return OO.objets(game_state, player) is None and spec["cout_vigueur"] > 0


def offre_objets(game_state: dict, player: str) -> list[dict]:
    """Les objets à commander, ordre du registre (outils puis matériaux) :
    {objet, type, cout_vigueur, rachat}, puis la tonne à eau et les jeunes arbres. Lecture pure."""
    offre = [{"objet": o, "type": "outil", "cout_vigueur": spec["cout_vigueur"],
              "rachat": _possede(game_state, player, spec["marqueur"])}
             for o, spec in OUTILS.items() if _outil_offert(game_state, player, o, spec)]
    offre += [{"objet": m, "type": "materiau", "cout_vigueur": spec["cout_vigueur"],
               "rachat": False}
              for m, spec in MATERIAUX.items() if spec.get("offre")]
    if tonne.offerte(game_state):       # TONNE À EAU ① : autant qu'on veut
        offre.append({"objet": tonne.OBJET, "type": tonne.TYPE_COLIS,
                      "cout_vigueur": tonne.COUT_COMMANDE, "rachat": False})
    return offre + jeune_arbre.offre(game_state)     # autant qu'on veut, de la même espèce aussi


# --- Commande et livraison --------------------------------------------------------
def commander(game_state: dict, player: str, objet: str) -> tuple[bool, str]:
    """Commande `objet` : gate offre (re-vérifiée) → Vigueur payée en entier (sinon
    refus, patron `acheter_au_magazine`) → l'objet part en route. (fait, message)."""
    article = next((a for a in offre_objets(game_state, player) if a["objet"] == objet),
                   None)
    if article is None:
        return False, f"{objet} : pas au catalogue (ou déjà commandé)"
    nom = jeune_arbre.nom_article(article)
    if vigueur.spend(game_state, player, article["cout_vigueur"], travail=False) < 1.0:
        return False, f"{nom} : trop las pour passer commande"
    etat(game_state, player)["en_route"].append(
        {"objet": objet, "type": article["type"]})
    return True, f"{nom} commandé — le colis arrivera la semaine prochaine"


def livrer_colis(game_state: dict) -> None:
    """HOOK hebdomadaire (boucle, gardé par la clé `boite`) : tout ce qui est en
    route arrive à la boîte. L'outil y existe comme objet (lieu `boite`, à l'abri)."""
    for player, b in game_state.get(CLE, {}).items():
        for article in b["en_route"]:
            if article["type"] == "outil" and est_objet(article["objet"]):
                OO.livrer(game_state, player, article["objet"], "boite")
        b["colis"].extend(b["en_route"])
        b["en_route"] = []


def _recevoir_outil(game_state: dict, player: str, outil: str) -> None:
    spec = OUTILS[outil]
    marquer_action(game_state, player, spec["marqueur"])
    if "fiche" in spec:
        maitrise.decouvrir(game_state, player, spec["fiche"])
    objs = OO.objets(game_state, player)
    if objs is None or not est_objet(outil):
        return                       # pas d'objets (bancs) ; girouette → la cheminée
    if outil in objs and objs[outil]["lieu"] != "boite":
        del objs[outil]              # rachat : le neuf remplace l'ancien
    OO.livrer(game_state, player, outil, "boite")
    obj = objs[outil]
    # INVENTAIRE ① (D153 §2) : l'outil pris va SUR SOI s'il reste de la place, sinon
    # à l'abri — plus de rangement forcé de l'outil tenu.
    rangé = lieu_abri(game_state, outil)   # ABRI DE JARDIN ① : l'abri (la hache : l'appentis)
    # INTÉRIEUR ATELIER ① (D185 §4) : un objet d'établi va à l'Atelier — à l'abri si
    # l'Atelier a été démonté pendant que le colis voyageait.
    if "rangement" in spec and rangement_pret(game_state, player, spec):
        rangé = spec["rangement"]
    # BROUETTE ① : le broyeur trop lourd va tout droit à l'abri si aucune brouette ne suit.
    if (spec["en_main"] and OO.place_pour(game_state, player, outil)
            and not trop_lourd(game_state, player, outil)):
        obj.update(lieu="porte", retour=rangé)
    else:
        obj.update(lieu=rangé, retour=rangé)


def prendre_colis(game_state: dict, player: str) -> tuple[bool, str, list[str]]:
    """Clic sur la boîte : on prend tous les colis, dans l'ordre d'arrivée.
    (fait, message, objets pris). 0 Vigueur (on passait devant)."""
    b = (game_state.get(CLE) or {}).get(player)
    if not b or not b["colis"]:
        return False, "pas de colis dans la boîte", []
    pris = [a["objet"] for a in b["colis"]]
    noms = [jeune_arbre.nom_article(a) for a in b["colis"]]
    for article in b["colis"]:
        if article["type"] == "outil":
            _recevoir_outil(game_state, player, article["objet"])
        elif article["type"] == tonne.TYPE_COLIS:
            tonne.recevoir(game_state, player)
        elif article["type"] == jeune_arbre.TYPE_COLIS:
            jeune_arbre.recevoir(game_state, player, article["objet"])
        else:
            spec = MATERIAUX[article["objet"]]
            mulch_stock(game_state)[spec["nature"]] += spec["dose"]
    b["colis"] = []
    evaluer_deblocages(game_state, player)
    return True, "colis pris : " + ", ".join(noms), pris
