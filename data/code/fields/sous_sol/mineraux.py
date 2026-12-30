"""
SYMBIOSE — fields/sous_sol/mineraux.py
Les MINÉRAUX sous le haut : azote, phosphore et potassium du milieu (20-60 cm) et du fond
(60-200 cm) d'une tuile. Conception : `docs/champs/sol/conception_nourriture_racines.md`,
points 1 à 3. Le haut (0-20 cm) garde ses champs `n`, `p`, `k`.

📖 Pédagogie — la terre nourrit sur trois étages, et tout y entre par le dessus : le
compost, les feuilles mortes, l'azote du trèfle. L'eau qui descend emporte une part de ce
qui est dissous. Cette part n'est pas perdue tout de suite : elle passe au milieu, où des
racines l'attendent encore, puis au fond, et sort enfin sous les racines. Une longue pluie
appauvrit donc l'herbe, dont les racines sont en haut, avant l'arbre.

  - l'AZOTE part le plus vite ; le POTASSIUM, moins de la moitié ; le PHOSPHORE ne bouge
    presque pas : le peu qui quitte le haut reste au milieu ;
  - la roche rend un peu de tout, de plus en plus lentement en descendant (`RETOUR`), et
    jamais plus que sa part d'équilibre. Un étage enrichi par la pluie n'est pas rabattu ;
  - RIEN NE SE CRÉE : ce que le haut perd, le milieu le reçoit ; ce qui sort par le fond
    est rendu par `descendre`, pour qui veut faire les comptes ;
  - une terre FROIDE tient son phosphore (DEC-28). Il y est, mais il n'avance presque plus
    vers les racines, qui poussent peu et le trouvent mal ; l'azote et le potassium, eux,
    suivent l'eau. Le frein ne joue qu'en haut : la température du dessous n'est pas
    simulée, et elle varie bien moins.

L'ÉTAT tient dans `eco.mineraux[étage][minéral][r][c]`, dans l'unité de `eco.n` : étage 0 =
milieu, 1 = fond ; minéral 0 = N, 1 = P, 2 = K. Un pot en porte un aussi, comme pour
l'eau, mais n'y verse rien et n'y lit rien : il n'a qu'un étage (`eco.en_pot`).

ORDRE DANS LA SEMAINE : l'eau passe d'abord et emporte ce que les étages du bas avaient
déjà (`descendre`, appelé par `eau.semaine_tuile`), puis le haut est lessivé et verse au
milieu (`deposer`), puis la roche rend (`revenir`). Un minéral met donc au moins une
semaine par étage.
"""

from __future__ import annotations
from functools import lru_cache
from math import fsum

from fields.ecofields.nutriments import equilibre_roche, recharge

# Réserve au repos du milieu puis du fond, (N, P, K), en part de l'équilibre du HAUT
# [supposé, essayé dix ans]. L'azote vient de l'humus, donc d'en haut ; le potassium vient
# de la roche, donc d'en bas.
PARTS_DESSOUS = ((0.5, 0.6, 1.0), (0.25, 0.4, 1.2))
# Part de l'écart à cette réserve que la roche rend en une semaine, mêmes places [essai].
RETOUR = ((0.022, 0.009, 0.018), (0.007, 0.003, 0.006))
# Part de (N, P, K) qu'une semaine de pleine descente emporte hors du milieu, ou hors du
# fond. Azote : l'essai. Potassium : la même chose, dans le rapport qu'ils ont en haut
# (`LEACHING`, 0,05 pour 0,12) [supposé]. Phosphore : il ne bouge plus.
DESCENTE = (0.03, 0.0, 0.0125)
# Phosphore du haut et froid de la terre : au-dessus de `TERRE_DOUCE` rien ne freine la
# prise ; elle baisse régulièrement jusqu'à `TERRE_FROIDE`, puis ne descend plus sous
# `PRISE_AU_FROID` [plancher supposé, essayé]. En °C, sur `eco.temperature_sol`.
TERRE_FROIDE, TERRE_DOUCE = 5.0, 13.0
PRISE_AU_FROID = 0.3


@lru_cache(maxsize=None)
def reserves(sol: str, part: float = 1.0) -> tuple:
    """((N, P, K) du milieu, (N, P, K) du fond) au repos sous une terre `sol`. `part` = sa
    richesse, 1 = ordinaire (`cellules.TERRE_HORS_TUILE`) ; dessous, l'écart est moitié
    moindre, comme pour l'eau (`eau.eau_hors_tuile`)."""
    facteur = (1.0 + part) / 2.0
    return tuple(tuple(eq * p * facteur for eq, p in zip(equilibre_roche(sol), parts))
                 for parts in PARTS_DESSOUS)


def ouvrir(sol: str, rows: int, cols: int) -> list:
    """L'état d'une tuile à sa naissance : chaque étage à sa réserve."""
    return [[[[x] * cols for _ in range(rows)] for x in etage] for etage in reserves(sol)]


def descendre(mineraux: list, r: int, c: int, passe: float, sorti: float) -> list:
    """L'eau de la semaine emporte ses minéraux d'un étage : du milieu au fond, et hors du
    fond. `passe` et `sorti` = l'eau qui a fait chacun de ces deux trajets, 1 = une pleine
    descente. Rend [N, P, K] sortis par le fond."""
    passe, sorti = min(1.0, passe), min(1.0, sorti)
    perdus = []
    for milieu, fond, part in zip(*mineraux, DESCENTE):
        perdu, descendu = fond[r][c] * part * sorti, milieu[r][c] * part * passe
        milieu[r][c] -= descendu
        fond[r][c] += descendu - perdu
        perdus.append(perdu)
    return perdus


def deposer(mineraux: list, r: int, c: int, emportes: tuple) -> None:
    """Ce que le lessivage vient d'enlever au haut, (N, P, K), arrive au milieu."""
    for milieu, quantite in zip(mineraux[0], emportes):
        milieu[r][c] += quantite


def revenir(mineraux: list, sol: str) -> None:
    """Une semaine de retour lent de toute la tuile vers les réserves de sa terre."""
    for etage, cibles, taux in zip(mineraux, reserves(sol), RETOUR):
        for grille, eq, t in zip(etage, cibles, taux):
            for ligne in grille:
                ligne[:] = [x if x >= eq else x + t * (eq - x) for x in ligne]    # `recharge`


def remplir(mineraux: list, n: float, p: float, k: float) -> None:
    """Met ces valeurs partout au milieu ET au fond (bancs et tests : une terre également
    riche, ou également vide, de haut en bas)."""
    for etage in mineraux:
        for grille, x in zip(etage, (n, p, k)):
            for ligne in grille:
                ligne[:] = [x] * len(ligne)


# --- Le froid et le phosphore ----------------------------------------------------------
def prise_a_froid(temperature: float) -> float:
    """Part de son phosphore qu'une terre à cette température laisse prendre : 1 dès
    `TERRE_DOUCE`, `PRISE_AU_FROID` à `TERRE_FROIDE` et en dessous."""
    part = (temperature - TERRE_FROIDE) / (TERRE_DOUCE - TERRE_FROIDE)
    return PRISE_AU_FROID + (1.0 - PRISE_AU_FROID) * max(0.0, min(1.0, part))


def prise_moyenne(ecos) -> float:
    """La même, en moyenne sur ces tuiles : celle de la terre hors tuile, qui n'a pas de
    température à elle. Somme exacte : l'ordre des tuiles ne décide rien."""
    prises = [prise_a_froid(t) for eco in ecos for ligne in eco.temperature_sol.data
              for t in ligne]
    return fsum(prises) / len(prises) if prises else 1.0


# --- La terre hors des tuiles ----------------------------------------------------------
def mineraux_hors_tuile(part: float) -> dict:
    """Le milieu et le fond d'une cellule neuve hors tuile, terre ordinaire de richesse
    `part`. Des listes : l'état passe au JSON."""
    milieu, fond = reserves("terre", part)
    return {"npk_milieu": list(milieu), "npk_fond": list(fond)}


def revenir_hors_tuile(h: dict, part: float) -> None:
    """Une semaine de retour lent sous une cellule hors tuile."""
    for cle, cibles, taux in zip(("npk_milieu", "npk_fond"), reserves("terre", part), RETOUR):
        h[cle] = [recharge(x, eq, t) for x, eq, t in zip(h[cle], cibles, taux)]
