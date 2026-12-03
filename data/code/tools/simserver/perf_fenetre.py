"""
SYMBIOSE — tools/simserver/perf_fenetre.py
Ticks PROPRES et ticks CONTAMINÉS : deux classements séparés + la tendance d'un an
(sprint rapport perf ①, D147, décisions R1-R3 de
`docs/meta/outillage/conception_rapport_perf.md`).

📖 Pourquoi ce module. Le rapport du 2026-12-03 montrait 5 pires ticks tous
« contaminés » : la machine était chargée, le moteur attendait le processeur. Un
classement par durée murale SEULE les met forcément en tête (un tick qui attend dure
plus longtemps) et éjecte les ticks propres, les seuls qui disent quelque chose du
MOTEUR. D'où :
  - R1 : une définition unique de « contaminé » (`contamine`) ;
  - R2 : deux classements qui ne se concurrencent pas (`SuiviTicks`) ;
  - R3 : une fenêtre glissante des 52 derniers ticks, pour la tendance récente que
    les extrêmes ne montrent pas (médiane, p95).

Règle d'or du serveur : ADAPTATEUR, pas moteur. Tout ici lit une durée déjà
chronométrée AUTOUR du tick et la sonde déjà relevée (`perf_tick.py`). Golden NEUTRE
par construction : le golden tourne hors serveur.
"""
from __future__ import annotations

import math
from collections import deque
from statistics import median

from .perf import WorstTicks

# --- R1 : classification d'un tick -------------------------------------------
# Seuils [non calibrés] : posés à la conception (2026-12-03), à ajuster au premier
# rapport réel.
#
# ATTENTE_MAX : part de la durée murale où le moteur NE CALCULAIT PAS
# (attente = mur − CPU du processus). Au-delà d'un quart, le tick mesure surtout la
# machine, plus la simulation.
ATTENTE_MAX = 0.25
# CHARGE_MAX_PCT : charge de toute la machine pendant le tick (`charge_machine`).
# Une machine saturée gonfle AUSSI le CPU du moteur (caches, fréquence, cœurs
# partagés), donc l'attente seule ne suffit pas : au rejeu du 2026-11-04 (cité dans
# `perf_tick.py`) la même semaine a pris 9 763 ms puis 1 101 ms [n=2 rejeux].
CHARGE_MAX_PCT = 85

# Fenêtre glissante R3 : 52 ticks = un an de jeu.
FENETRE_TICKS = 52
# K de chaque classement R2 (3 propres détaillés + 3 contaminés en une ligne).
K_CLASSEMENT = 3


def contamine(ms_tick: float, mesure: dict | None) -> bool:
    """Vrai si la machine a faussé ce tick (R1). Fonction PURE.

    `mesure` = sonde du tick (`SondeTick.fin()`). Sans sonde, on ne sait rien →
    propre. `mesure["machine"]` None (plateforme sans compteur, cf.
    `charge_machine.bilan`) → on ne juge QUE l'attente."""
    if mesure is None or ms_tick <= 0.0:
        return False
    attente = ms_tick - mesure.get("cpu_ms", ms_tick)
    if attente > ATTENTE_MAX * ms_tick:
        return True
    machine = mesure.get("machine")
    return machine is not None and machine.get("charge_pct", 0) >= CHARGE_MAX_PCT


# --- R3 : statistiques de la fenêtre ------------------------------------------

def p95(valeurs: list[float]) -> float | None:
    """95ᵉ centile par la méthode du RANG le plus proche : on trie, on prend la
    valeur de rang `ceil(0,95·n)` (rang compté à partir de 1). Simple, sans
    interpolation ni numpy, et toujours une valeur RÉELLEMENT observée. Sur 52
    valeurs : rang 50, soit la 3ᵉ plus longue. None si la liste est vide."""
    if not valeurs:
        return None
    tri = sorted(valeurs)
    return tri[math.ceil(0.95 * len(tri)) - 1]


def _resume(valeurs: list[float]) -> dict:
    """{n, mediane_ms, p95_ms} d'une liste de durées, arrondis d'instrument."""
    if not valeurs:
        return {"n": 0, "mediane_ms": None, "p95_ms": None}
    return {"n": len(valeurs), "mediane_ms": round(median(valeurs), 1),
            "p95_ms": round(p95(valeurs), 1)}


# --- R2 + R3 : le suivi des ticks ----------------------------------------------

class SuiviTicks:
    """Tient, pour toute une session, les deux classements et la fenêtre d'un an.

    - `propres` : K pires ticks propres, dump complet ; un nouveau record absolu
      est écrit sur disque (comme avant D147).
    - `contamines` : K pires ticks contaminés, même dump (la VUE n'en garde qu'une
      ligne) ; jamais écrits sur disque — un record contaminé ne dit rien du moteur.
    - `fenetre` : deque bornée des `(ms_tick, contaminé)` → coût O(1) par tick ; le
      tri n'a lieu qu'au rapport (touche C), jamais dans la boucle de jeu."""

    def __init__(self):
        self.propres = WorstTicks(k=K_CLASSEMENT)
        self.contamines = WorstTicks(k=K_CLASSEMENT, persister=False)
        self.fenetre: deque = deque(maxlen=FENETRE_TICKS)

    def consider(self, ms_tick: float | None, engine,
                 mesure: dict | None = None) -> None:
        """Soumet le tick qui vient de finir. Le classement choisi ne construit un
        dump que si le tick y entre (cf. `WorstTicks.consider`)."""
        if ms_tick is None:
            return
        sale = contamine(ms_tick, mesure)
        self.fenetre.append((ms_tick, sale))
        (self.contamines if sale else self.propres).consider(ms_tick, engine, mesure)

    def stats_fenetre(self) -> dict:
        """Bloc `fenetre` du rapport : toutes semaines, propres seules, nombre de
        contaminés sur la fenêtre."""
        toutes = [ms for ms, _ in self.fenetre]
        propres = [ms for ms, sale in self.fenetre if not sale]
        return {"taille": FENETRE_TICKS,
                "toutes": _resume(toutes),
                "propres": _resume(propres),
                "contamines": len(toutes) - len(propres)}
