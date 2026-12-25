"""
SYMBIOSE — fields/sous_sol/sorties.py
Les SORTIES : quelle semaine, et où, un réseau montre ses champignons (DEC-30).
Conception : `docs/champs/sol/conception_reseaux_fongiques.md`, points 7 et 8.

📖 Pédagogie — un champignon n'est que le fruit d'un réseau. Il sort quand quatre choses
tombent la même semaine, et chaque réseau a sa façon de les demander (`Sortie`, dans
`fiches_reseaux.py`) :
  - la PLUIE, une à trois semaines avant ;
  - la CHALEUR de sa terre ;
  - assez d'EAU encore dans le haut du sol ;
  - une RÉSERVE pleine. Une sortie la vide, et il faut des semaines, ou des mois, pour la
    refaire : le réseau se repose. Elle se compte par coin de 3 m. La BÊCHE la vide aussi,
    là où elle passe et là seulement : la réserve est dans les fils qu'elle coupe. Le reste
    du coin, lui, peut sortir.

LE CÔTÉ. Après la même pluie, un jardin ne sort pas partout à la fois. Celui-ci a trois côtés,
vus de son centre, et chacun sort une semaine sur trois, si une pluie est tombée depuis la
dernière fois. Le délai après la pluie va ainsi de 0 à 2 semaines selon l'endroit.
Un délai tiré au sort coin par coin ne suffisait pas : quand il pleut trois semaines de suite,
tous les délais tombent, et tout le jardin sortait à la fois. Un côté, lui, ne touche jamais
plus de quatre des huit tuiles, quelle que soit la graine : c'est la taille du jardin qui le
dit, pas la chance.

DANS LE TICK, une fois par semaine. La perception (`fields/population/perception.py`) est
appelée plusieurs fois par semaine, elle ne fait que lire `eco.sorties` : si elle décidait,
regarder deux fois viderait deux réserves.

Rien ici ne revient dans la terre ni dans les plantes : le réseau, lui, ne perd rien à sortir.
"""

from __future__ import annotations
from math import atan2, ceil, pi

from calendrier import wiy_de
from constants import PLOT_CM
from fields.fongique import REGISTRE_FONGIQUE, candidates_du_plot, choisir_espece, especes_de_saison
from fields.noise import _hash_noise, stable_str_hash
from .eau import part_reserve
from .fiches_reseaux import FICHES

COIN = 6                  # côté d'un coin, en parcelles de 50 cm
PARCELLES = 4             # au plus par sortie : les plus denses du coin
COTES = 3                 # côtés du jardin, et semaines de pluie que chacun regarde

# Canaux de hash : un par usage ; celui des réserves, plus le rang du réseau.
_SALT_RESERVE, _SALT_COTE, _SALT_PARCELLE = 0x51E7, 0x5AE7, 0x77A1


def _coins(eco):
    """Le premier (r, c) de chaque coin de la tuile."""
    return [(r, c) for r in range(0, eco.rows, COIN) for c in range(0, eco.cols, COIN)]


def _hasard(seed: int, canal: int, eco, coin: tuple) -> float:
    """Le tirage (0 à 1) d'un coin, toujours le même dans un monde donné."""
    return _hash_noise(seed, canal, (stable_str_hash(eco.tile_id) & 0xFFFF) + coin[0], coin[1])


def cote(seed: int, x_cm: float, y_cm: float) -> int:
    """Le côté du jardin (0 à 2) où tombe un point, donné depuis le centre. La graine dit
    seulement où commence le premier."""
    return int((atan2(y_cm, x_cm) / (2 * pi) + _hash_noise(seed, _SALT_COTE, 0, 0)) % 1.0 * COTES)


def _cote_du_coin(eco, seed: int, coin: tuple, origine: tuple) -> int:
    """Celui du milieu du coin ; `origine` : le bord de la tuile, vu du centre (cm)."""
    r, c = coin
    return cote(seed, origine[0] + (c + min(COIN, eco.cols - c) / 2) * PLOT_CM,
                origine[1] + (r + min(COIN, eco.rows - r) / 2) * PLOT_CM)


def _ouvrir(eco, seed: int) -> dict:
    """Semaines de repos qui restent à chaque coin quand le jardin s'ouvre : au hasard, pour
    que les coins ne soient pas prêts tous ensemble ; aucune si la fiche dit `pleine`."""
    return {nom: [0 if fiche.sortie.pleine else
                  ceil((1.0 - _hasard(seed, _SALT_RESERVE + rang, eco, coin)) * fiche.sortie.repos)
                  for coin in _coins(eco)]
            for rang, (nom, fiche) in enumerate(FICHES.items())}


def sortir(eco, seed: int, semaine: int, plu: bool, racines, origine: tuple) -> None:
    """Une semaine de plus pour les réserves d'une tuile, et ce qu'elle montrera :
    `eco.sorties` = [[r, c, espèce]].
      semaine : le numéro de celle que le joueur va VOIR ;
      plu     : a-t-il plu l'une des trois semaines d'avant celle du tick ;
      origine : le premier bord de la tuile, vu du centre du jardin (x, y en cm) ;
      racines : fonction sans argument → {parcelle: labels des racines vivantes}
                (`sim/champignon_role`), appelée seulement s'il y a un coin à regarder."""
    if eco.reserves is None:
        eco.reserves = _ouvrir(eco, seed)
    eco.sorties = []
    if eco.coupes is not None:
        eco.coupes = [[None if n is None else n + 1 for n in rang] for rang in eco.coupes]
    saison = especes_de_saison(wiy_de(semaine))
    for nom, fiche in FICHES.items():
        especes = tuple(k for k in saison if REGISTRE_FONGIQUE[k].reseau == nom)
        repos, quand = eco.reserves[nom], fiche.sortie
        for i, coin in enumerate(_coins(eco)):
            repos[i] = max(0, repos[i] - 1)
            if (repos[i] or not plu or not especes
                    or (semaine + _cote_du_coin(eco, seed, coin, origine)) % COTES):
                continue
            montre = _parcelles(eco, seed, nom, quand, coin, especes, racines())
            if montre:                       # rien à montrer : la réserve attend
                eco.sorties += montre
                repos[i] = quand.repos


def _se_refait(eco, r: int, c: int, quand) -> bool:
    """La bêche est passée ici, et ce réseau n'a pas encore refait sa réserve."""
    depuis = eco.coupes[r][c] if eco.coupes is not None else None
    return depuis is not None and depuis < quand.repos


def _parcelles(eco, seed, nom, quand, coin, especes, racines) -> list:
    """[[r, c, espèce]] : les parcelles les plus denses du coin où le réseau `nom` a de quoi
    sortir, et où une de ses espèces de saison trouve sa niche."""
    pris = {(r, c) for r, c, _ in eco.sorties}      # un autre réseau y sort déjà
    tas = frozenset(s.plot for s in eco.structures)
    trouvees = []
    for r in range(coin[0], min(coin[0] + COIN, eco.rows)):
        for c in range(coin[1], min(coin[1] + COIN, eco.cols)):
            densite = eco.reseau_au_plot(r, c, nom)
            if (densite < quand.densite or (r, c) in pris or _se_refait(eco, r, c, quand)
                    or not quand.chaleur[0] <= eco.temperature_sol.data[r][c] <= quand.chaleur[1]
                    or part_reserve(eco, r, c) < quand.eau):
                continue
            espece = choisir_espece(candidates_du_plot(eco, r, c, racines.get((r, c), ()),
                                                       especes, tas), seed, r, c)
            if espece is not None:
                trouvees.append((-round(densite, 2),
                                 _hash_noise(seed, _SALT_PARCELLE, r, c), r, c, espece))
    return [[r, c, espece] for _, _, r, c, espece in sorted(trouvees)[:PARCELLES]]
