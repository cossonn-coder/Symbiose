"""
SYMBIOSE — sim/soif_air.py
Ce que l'AIR DE LA SEMAINE peut boire (sprint « l'air qui sèche » ①, DEC-39).
Conception : `docs/champs/sol/conception_air_qui_seche.md`, §2 points 1 et 2.

📖 Pédagogie — `fields/sous_sol/eau.etp` dit ce que l'air boit une semaine MOYENNE de
l'année : presque rien en janvier, beaucoup en juillet. Mais deux semaines de juillet ne se
valent pas : l'air boit plus quand il fait chaud et quand le ciel est clair. On calcule donc
un TIRAGE (chaleur × soleil, d'après Hargreaves 1985) et on le compare au tirage NORMAL de
cette semaine-là : plus fort que la normale, la terre sèche plus vite, et l'inverse.

LA NORMALE est celle d'un météorologue : la moyenne des trente premières années du ciel de
CETTE graine, lissée sur cinq semaines. Grâce à elle la moyenne de l'année reste `etp` ;
seules les semaines qui sortent de l'ordinaire s'en écartent.

LE VENT compte aussi, mais sur place (`eau.vent_seche`) : derrière une haie la terre garde
son eau. La normale suppose le vent qui arrive en moyenne au sol d'un jardin
(`VENT_AU_SOL`) : à l'abri on boit donc moins que la normale, en plein vent davantage.

Pur : (graine, semaine, temps de la semaine) → mm, aucun état de partie lu.
Couche : `sim`, car il lit le ciel (`weather`, `wind`). `fields` ne l'importe jamais : le
tick lui passe la valeur (`tick_hydrology(soif=…)`).
"""
from __future__ import annotations
from functools import lru_cache
from math import fsum

from calendrier import wiy_de
from fields.sous_sol.eau import RYTHME, etp, vent_seche
from sim.weather import weather_state
from sim.wind import wind_at

T_HARGREAVES = 17.8    # °C ajoutés à l'air dans la formule de Hargreaves
T_PLANCHER = -10.0     # en dessous, l'air ne boit pas moins (et le tirage reste positif)
PART_NUAGES = 0.55     # ce qu'un ciel tout couvert enlève au tirage
ANNEES_NORMALE = 30    # comme une vraie « normale » de météorologue
LISSAGE = 2            # semaines de part et d'autre : cinq en tout
# Part du vent de la masse d'air qui arrive au sol du jardin : 0,24 à 0,43 [dix semaines,
# graines 42, 7, 2026].
VENT_AU_SOL = 0.3


def tirage(t_air: float, nebulosite: float) -> float:
    """Force avec laquelle l'air tire l'eau, sans vent : chaleur × soleil. Sans unité, elle
    ne sert qu'à comparer deux semaines."""
    return (max(T_PLANCHER, t_air) + T_HARGREAVES) * (1.0 - PART_NUAGES * nebulosite)


@lru_cache(maxsize=8)
def normales(graine: int) -> tuple[float, ...]:
    """Tirage normal, vent du jardin compris, de chacune des 52 semaines de l'année.
    Calculé une fois par graine, à la première semaine d'une partie. Il lit le ciel
    NATUREL : un temps imposé (`sim/temps_impose.py`) s'écarte de la normale, il ne la
    déplace pas."""
    par_semaine = [[] for _ in range(52)]
    for semaine in range(1, 52 * ANNEES_NORMALE + 1):
        _, t_air, nuages = weather_state(graine, semaine)
        vent = VENT_AU_SOL * wind_at(graine, semaine).force
        par_semaine[wiy_de(semaine) - 1].append(tirage(t_air, nuages) * vent_seche(vent))
    moyennes = [fsum(annees) / ANNEES_NORMALE for annees in par_semaine]
    voisines = range(-LISSAGE, LISSAGE + 1)
    return tuple(fsum(moyennes[(s + d) % 52] for d in voisines) / len(voisines)
                 for s in range(52))


def soif_de_lair(graine: int, semaine: int, t_air: float, nebulosite: float) -> float:
    """Ce que l'air peut boire cette semaine, en mm, SANS vent (`semaine` absolue, `t_air`
    et `nebulosite` du tick). Chaque lecteur le multiplie par `vent_seche(vent sur place)`."""
    s = wiy_de(semaine)
    return etp(s) * RYTHME * tirage(t_air, nebulosite) / normales(graine)[s - 1]
