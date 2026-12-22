"""
SYMBIOSE — sim/brouette.py
LA BROUETTE ET CE QU'ELLE POUSSE (sprint BROUETTE ①, D153 §5).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §5.

La brouette est un outil-objet du registre (`sim/outils.py`, clé `suit`), construite à
l'Atelier (`sim/atelier_construire.py`). Elle ne se PORTE pas : elle n'occupe aucune
place et n'est jamais « en main ». Son lieu propre est `suit` : elle accompagne le
jardinier, posée à terre au point de son dernier geste (`suivre`). On la prend
(`outils_objets.saisir`), on la laisse (`poser`), on la rentre (`ranger`).

📖 Pourquoi `suit` plutôt que « posée près » (= même tuile que le dernier geste) : un
état EXPLICITE. La capacité ne change alors que quand le joueur le décide, jamais parce
qu'un clic est tombé de l'autre côté d'une allée, les bras pleins.

Tant qu'elle suit et que ses brancards tiennent (`sert`) :
  - l'inventaire gagne `BONUS_CAPACITE` places ;
  - une machine POUSSÉE (clé `pousse` du registre : le broyeur) se transporte ;
  - la brassée de bois glané double (`facteur_glanage`, cumulable avec le panier).
Sans elle, le broyeur reste où il est ; on s'en sert SUR PLACE (`a_portee`).

Elle est en bois et dort dehors avec son maître : ses brancards (pièce `manche`)
pourrissent à l'humidité comme tout outil laissé au jardin (`tick_usure_outils`, rien
de neuf) et fatiguent à chaque glanage. Cassés → elle ne sert plus, et se répare comme
un manche. Aucun effet sur une plante (philo #2).

OPT-IN : sans outils incarnés tout est NEUTRE (0, 1.0, False, aucune écriture) → golden
intact. Zéro RNG. COUCHES : niveau `sim`, hors tick ; n'importe pas `sim.outils_objets`
(qui l'importe) ; `sim.actions.paillage` l'importe paresseusement.
"""
from __future__ import annotations

from sim.appentis_lieu import lire as lire_appentis_lieu
from sim.atelier_batiment import lire as lire_atelier, rect_monde
from sim.outils import OUTILS
from sim.outils_usure import (ABRI, ABRI_CLE, APPENTIS, ATELIER, CLE, U_MANCHE,
                              _histoire, _user, bois)

BROUETTE = "brouette"
SUIT = "suit"            # lieu : elle accompagne le joueur

# --- Placeholders de calibrage F5 --------------------------------------------------
BONUS_CAPACITE = 3       # places d'inventaire en plus
FACTEUR_GLANAGE = 2.0    # brassée de bois doublée
EFFORT_CHARGE = 2.0      # fatigue des brancards par glanage (même échelle que `DURETE`)
PORTEE_CM = 400.0        # on traîne une branche jusqu'à la machine, pas plus loin

REFUS_LOURD = "trop lourd à porter, il te faudrait une brouette"


# --- Lecture ------------------------------------------------------------------
def _objs(game_state: dict, player: str) -> dict:
    return (game_state.get(CLE) or {}).get(player) or {}


def sert(game_state: dict, player: str) -> bool:
    """La brouette suit-elle le joueur, brancards entiers ? Lecture pure."""
    obj = _objs(game_state, player).get(BROUETTE)
    return obj is not None and obj["lieu"] == SUIT and obj["pieces"]["manche"] > 0.0


def bonus_capacite(game_state: dict, player: str) -> int:
    return BONUS_CAPACITE if sert(game_state, player) else 0


def facteur_glanage(game_state: dict, player: str) -> float:
    return FACTEUR_GLANAGE if sert(game_state, player) else 1.0


def places(outil: str) -> int:
    """Places d'inventaire qu'occupe `outil` (1, sauf mention du registre)."""
    return OUTILS[outil].get("places", 1)


def est_machine(outil: str | None) -> bool:
    """`outil` se pousse-t-il au lieu de se porter (clé `pousse` du registre) ?"""
    return outil is not None and bool(OUTILS[outil].get("pousse"))


def trop_lourd(game_state: dict, player: str, outil: str) -> bool:
    """`outil` est-il une machine à pousser, sans brouette qui suive ? Lecture pure."""
    return est_machine(outil) and not sert(game_state, player)


def _emprise(game_state: dict, player: str, obj: dict) -> tuple | None:
    """Rectangle MONDE (x0, y0, x1, y1) où se trouve l'objet : son point au jardin, ou le
    bâtiment qui l'abrite. None s'il n'est nulle part au sol (porté, colis)."""
    if obj["lieu"] == "jardin":
        return obj["x_cm"], obj["y_cm"], obj["x_cm"], obj["y_cm"]
    if obj["lieu"] == ATELIER:
        at = lire_atelier(game_state, player)
        g = rect_monde(game_state, at) if at else None
    else:
        g = {APPENTIS: lire_appentis_lieu(game_state),
             ABRI: game_state.get(ABRI_CLE)}.get(obj["lieu"])
    return (g["x0_cm"], g["y0_cm"], g["x1_cm"], g["y1_cm"]) if g else None


def a_portee(game_state: dict, player: str, outil: str, point) -> bool:
    """Peut-on se servir SUR PLACE de la machine `outil` pour un travail au point MONDE
    `point` ? Oui à moins de `PORTEE_CM` d'elle (ou du bâtiment où elle dort)."""
    obj = _objs(game_state, player).get(outil)
    r = _emprise(game_state, player, obj) if obj is not None and point is not None else None
    if r is None:
        return False
    dx = max(r[0] - point[0], 0.0, point[0] - r[2])
    dy = max(r[1] - point[1], 0.0, point[1] - r[3])
    return dx * dx + dy * dy <= PORTEE_CM * PORTEE_CM


# --- Écriture -----------------------------------------------------------------
def suivre(game_state: dict, player: str, verbe: str, point) -> None:
    """Après un geste RÉUSSI du joueur : la brouette qui suit se pose au point MONDE du
    geste (point None, geste sur un secteur de lisière → elle ne bouge pas) ; un glanage
    fatigue ses brancards (∝ charge ÷ résistance aux chocs du bois)."""
    obj = _objs(game_state, player).get(BROUETTE)
    if obj is None or obj["lieu"] != SUIT:
        return
    if point is not None:
        obj.update(x_cm=round(float(point[0]), 1), y_cm=round(float(point[1]), 1))
    if verbe == "glaner" and obj["pieces"]["manche"] > 0.0:
        _user(obj["pieces"], "manche", U_MANCHE * EFFORT_CHARGE / (0.5 + bois(obj)["chocs"]))
        if obj["pieces"]["manche"] <= 0.0:
            _histoire(game_state, player)["casse"] = True
