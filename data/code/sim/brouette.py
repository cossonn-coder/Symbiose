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
Elle porte aussi de la TERRE (petits correctifs ④ d, `sim/terre_brouette.py`) : chaque
pelletée, même entamée, prend une place de la caisse, donc une place d'inventaire en moins.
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

import math

from fields.ecofields.constants import CREUSER_DELTA
from sim.appentis_lieu import lire as lire_appentis_lieu
from sim.atelier_batiment import lire as lire_atelier, rect_monde
from sim.outils import OUTILS
from sim.outils_usure import (ABRI, ABRI_CLE, APPENTIS, ATELIER, CLE, U_MANCHE,
                              _histoire, _user, bois)

BROUETTE = "brouette"
SUIT = "suit"            # lieu : elle accompagne le joueur

# --- Placeholders de calibrage F5 --------------------------------------------------
BONUS_CAPACITE = 10      # places de la caisse, donc d'inventaire en plus (Nico, 2026-12-31)
FACTEUR_GLANAGE = 2.0    # brassée de bois doublée
EFFORT_CHARGE = 2.0      # fatigue des brancards par glanage ou pelletée chargée (même échelle que `DURETE`)
PORTEE_CM = 400.0        # on traîne une branche jusqu'à la machine, pas plus loin

REFUS_LOURD = "trop lourd à porter, il te faudrait une brouette"


# --- Lecture ------------------------------------------------------------------
def _objs(game_state: dict, player: str) -> dict:
    return (game_state.get(CLE) or {}).get(player) or {}


def sert(game_state: dict, player: str) -> bool:
    """La brouette suit-elle le joueur, brancards entiers ? Lecture pure."""
    obj = _objs(game_state, player).get(BROUETTE)
    return obj is not None and obj["lieu"] == SUIT and obj["pieces"]["manche"] > 0.0


def terre_cm(obj: dict) -> float:
    """Les cm de terre dans la caisse, toutes sortes mêlées."""
    return sum(obj.get("terre", {}).values())


def pelletees(cm: float) -> int:
    """Places que prennent `cm` de terre : une pelletée entamée en prend une entière."""
    return math.ceil(cm / CREUSER_DELTA - 1e-6)


def bonus_capacite(game_state: dict, player: str) -> int:
    if not sert(game_state, player):
        return 0
    return BONUS_CAPACITE - pelletees(terre_cm(_objs(game_state, player)[BROUETTE]))


def places_caisse(game_state: dict, player: str) -> int:
    """Places libres pour ce qui ne va QUE dans la caisse, une machine ou de la terre. Un
    outil, lui, peut aussi rester sur soi : c'est `outils_objets.capacite` qui le compte."""
    objs = _objs(game_state, player)
    machines = sum(places(o) for o, obj in objs.items()
                   if est_machine(o) and obj["lieu"] in ("main", "porte"))
    return BONUS_CAPACITE - pelletees(terre_cm(objs[BROUETTE])) - machines


def machine_tient(game_state: dict, player: str, outil: str) -> bool:
    """La terre laisse-t-elle place à la machine `outil` ? Vrai pour un outil ordinaire."""
    return (not est_machine(outil) or not sert(game_state, player)
            or places_caisse(game_state, player) >= places(outil))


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


# --- La terre dite en mots (philo #5 : jamais de cm à l'écran) -------------------------------
_DU = {"sable": "du sable", "argile": "de l'argile"}      # sinon « de la terre », « de la roche »
_DE = {"argile": "d'argile"}                              # sinon « de sable », « de terre »
_NOMBRES = ("", "une", "deux", "trois", "quatre", "cinq")
_JUSTESSE = 0.05                  # écart toléré entre la part vraie et la part dite


def melange_en_mots(terre: dict) -> str:
    """« deux parts de sable, une de terre » : le plus petit partage, en six parts au plus, qui
    ne ment pas de plus de `_JUSTESSE`. Trop inégal pour cela : on nomme ce qui domine."""
    total = sum(terre.values())
    sortes = sorted(terre, key=lambda s: (-terre[s], s))
    noms = [_DE.get(s, f"de {s}") for s in sortes]
    premiere = _DU.get(sortes[0], f"de la {sortes[0]}")
    if len(sortes) == 1:
        return f"rien que {premiere}"
    for n in range(len(sortes), 7):
        parts = [round(n * terre[s] / total) for s in sortes]
        if sum(parts) == n and min(parts) > 0 and all(
                abs(p / n - terre[s] / total) <= _JUSTESSE for p, s in zip(parts, sortes)):
            premier = f"{_NOMBRES[parts[0]]} part{'s' if parts[0] > 1 else ''} {noms[0]}"
            return ", ".join([premier, *(f"{_NOMBRES[p]} {nom}"
                                         for p, nom in zip(parts[1:], noms[1:]))])
    return f"surtout {premiere}, un peu {' et '.join(noms[1:])}"


def terre_lisible(game_state: dict, player: str) -> dict | None:
    """La charge pour le pont, None s'il n'y a pas de terre. `libre` = places de la caisse."""
    obj = _objs(game_state, player).get(BROUETTE)
    if obj is None or not obj.get("terre"):
        return None
    return {"sortes": {s: round(cm, 1) for s, cm in obj["terre"].items()},
            "pelletees": pelletees(terre_cm(obj)), "libre": places_caisse(game_state, player),
            "mots": melange_en_mots(obj["terre"])}


# --- Écriture -----------------------------------------------------------------
def suivre(game_state: dict, player: str, verbe: str, point) -> None:
    """Après un geste RÉUSSI du joueur : la brouette qui suit se pose au point MONDE du
    geste (point None, geste sur un secteur de lisière → elle ne bouge pas) ; un glanage
    fatigue ses brancards (∝ charge ÷ résistance aux chocs du bois)."""
    obj = _objs(game_state, player).get(BROUETTE)
    if obj is None or obj["lieu"] != SUIT:
        return
    # Brancards cassés, la caisse pleine de terre reste où elle est : on la vide sur place.
    bloquee = (obj["pieces"]["manche"] <= 0.0 and obj.get("terre")
               and obj["x_cm"] is not None)
    if point is not None and not bloquee:
        obj.update(x_cm=round(float(point[0]), 1), y_cm=round(float(point[1]), 1))
    if verbe == "glaner":
        fatiguer(game_state, player)


def fatiguer(game_state: dict, player: str) -> None:
    """Une charge de plus (bois glané, pelletée) use les brancards."""
    obj = _objs(game_state, player)[BROUETTE]
    if obj["pieces"]["manche"] > 0.0:
        _user(obj["pieces"], "manche", U_MANCHE * EFFORT_CHARGE / (0.5 + bois(obj)["chocs"]))
        if obj["pieces"]["manche"] <= 0.0:
            _histoire(game_state, player)["casse"] = True
