"""
SYMBIOSE — tools/simserver/reserve_pont.py
La RÉSERVE au pont (récolte gardée ④, D137, protocole 0.6.71) : ce que la vue pose sur les
étagères de l'appentis, et la commande `reserve {verbe, lot}`.

`player.reserve` = liste de CONTENANTS, vide sans récolte :
    {id, espece, organe, etat, niveau, texte, verbes, refus}

📖 Un contenant n'est pas un lot. Le moteur garde un lot par pied et par semaine, parce que
chacun a son âge, sa valeur et ses graines. Le joueur, lui, voit une caisse de pommes. Le
pont réunit donc les lots de même espèce et de même état À L'AFFICHAGE, sans rien fondre au
moteur : cinq cents lots tiennent en quelques dizaines de contenants.

`id` est celui du lot du contenant qui se gâtera le premier ; la vue le renvoie comme `lot`.
  - `manger` et `graines` prennent UNE pièce de ce lot-là ;
  - `secher` et `compost` vident tout le contenant, un lot après l'autre, chacun à son prix,
    et s'arrêtent quand la Vigueur manque.

Lecture pure pour le snapshot (aucune clé créée). Hors tick → golden intact.
"""
from __future__ import annotations

from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import reserve
from sim.actions import reserve_gestes as G
from sim.recolte_fiches import FICHES

from .mots import repas_en_mots
from .recolte_pont import niveau_de, pieces_en_mots

VERBES = (G.MANGER, G.SECHER, G.GRAINES, G.COMPOST)

# L'état tel qu'on le VOIT : un frais dont la fraîcheur baisse déjà est « avancé ».
AVANCE = "avance"
# Dans l'ordre de l'étagère. Mots sans accord : « une pomme » comme « des paniers de noix ».
_ETATS = {reserve.FRAIS: "en pleine fraîcheur", AVANCE: "à manger sans tarder",
          reserve.QUI_SECHE: "en train de sécher", reserve.SECHE: "au sec pour longtemps",
          reserve.GATE: "à porter au compost"}
_RANG = {etat: k for k, etat in enumerate(_ETATS)}


def _etat_vu(lot: dict, semaine: int) -> str:
    avance = lot["etat"] == reserve.FRAIS and reserve.fraicheur(lot, semaine) < 1.0
    return AVANCE if avance else lot["etat"]


def _contenants(gs: dict, player: str) -> dict:
    """(espèce, rang de l'état) → ses lots, celui qui se gâtera le premier en tête."""
    semaine, groupes = gs["week"], {}
    for lot in reserve.lots(gs, player):
        cle = (lot["espece"], _RANG[_etat_vu(lot, semaine)])
        groupes.setdefault(cle, []).append(lot)
    for lots in groupes.values():
        if lots[0]["etat"] != reserve.GATE:      # rien ne presse plus pour un gâté
            lots.sort(key=lambda l: (reserve.reste(l, semaine), l["id"]))
    return groupes


def bloc_reserve(gs: dict, player: str) -> list[dict]:
    """`player.reserve`, par espèce puis par état : l'ordre est stable d'une semaine à
    l'autre, une caisse ne change pas de place parce qu'on en a mangé une pomme."""
    bloc = []
    etats = list(_ETATS)
    for (espece, rang), lots in sorted(_contenants(gs, player).items()):
        nombre, etat = sum(l["nombre"] for l in lots), etats[rang]
        # Tous les lots d'un contenant acceptent les mêmes gestes : la règle ne lit que
        # l'espèce, l'état et le jardin. Le premier répond donc pour tous.
        refus = {v: G.refus(gs, lots[0], v) for v in VERBES}
        cls = PLANT_CATALOGUE.get(espece) or PERENNIAL_CATALOGUE[espece]
        bloc.append({"id": lots[0]["id"], "espece": cls.__name__,
                     "organe": lots[0]["organe"], "etat": etat, "niveau": niveau_de(nombre),
                     "texte": f"{pieces_en_mots(espece, nombre)}, {_ETATS[etat]}",
                     "verbes": [v for v in VERBES if refus[v] is None],
                     "refus": {v: r for v, r in refus.items() if r is not None}})
    return bloc


def _tout_le_contenant(gs: dict, player: str, lot: dict, verbe: str) -> tuple[bool, str]:
    """Sèche ou jette tous les lots du contenant où se trouve `lot`."""
    facade = G.secher if verbe == G.SECHER else G.porter_au_compost
    lots = next(ls for ls in _contenants(gs, player).values() if any(l is lot for l in ls))
    fait, raison = 0, None
    for l in lots:
        nombre = l["nombre"]                      # lu avant : un lot jeté est vidé
        raison = facade(gs, player, l["id"]).refus
        if raison is not None:
            break
        fait += nombre
    if not fait:
        return False, raison
    quoi = pieces_en_mots(lot["espece"], fait)
    message = f"mis à sécher : {quoi}" if verbe == G.SECHER else f"au compost : {quoi}"
    return True, message + (f" ; pour le reste, {raison}" if raison else "")


def _une_piece(gs: dict, player: str, lot: dict, verbe: str) -> tuple[bool, str]:
    un = FICHES[lot["espece"]].un
    if verbe == G.MANGER:
        g = G.manger_reserve(gs, player, lot["id"])
        return g.refus is None, g.refus or f"mangé : {un} — {repas_en_mots(gs, player, g.valeur)}"
    # La chair suit le même chemin que dans la façade : le bac, sinon l'étagère.
    chair = ("sa chair au compost" if G.refus(gs, lot, G.COMPOST) is None
             else "sa chair reste sur l'étagère, faute de bac")
    g = G.extraire_graines(gs, player, lot["id"])
    return g.refus is None, g.refus or f"ouvert : {un}, ses graines à la banque, {chair}"


class ReserveCmdMixin:
    """Commande `reserve` : un geste sur un contenant de l'étagère."""

    def cmd_reserve(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "reserve avant init"}
        verbe, lot_id = msg.get("verbe"), msg.get("lot")
        if verbe not in VERBES:
            return {"ok": False, "error": f"verbe de réserve inconnu : {verbe!r}"}
        if not isinstance(lot_id, int) or isinstance(lot_id, bool):
            return {"ok": False, "error": f"lot non entier : {lot_id!r}"}
        gs = self.engine.game_state
        player = gs["current_player"]
        lot = reserve.trouver(gs, player, lot_id)
        if lot is None:
            return self._reponse_outil(msg, False, G.R_ABSENT)
        geste = _tout_le_contenant if verbe in (G.SECHER, G.COMPOST) else _une_piece
        return self._reponse_outil(msg, *geste(gs, player, lot, verbe))
