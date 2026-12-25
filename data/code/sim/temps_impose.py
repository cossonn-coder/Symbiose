"""
SYMBIOSE — sim/temps_impose.py
Le TEMPS IMPOSÉ à une partie : « sec des semaines 12 à 24, puis pluie » (trois
profondeurs ⑤). Un instrument de mesure, absent du jeu ordinaire : sans l'option
d'`init`, aucune météo ne change.

📖 Pédagogie — la météo est une fonction pure de (graine, semaine) : personne ne la
garde, chacun la recalcule (le tick, le vent, la fenêtre météo, la tonne à eau, le
pont…). Imposer un temps, c'est répondre à sa place, à TOUS ces lecteurs : un seul
oublié, et la fenêtre annonce une averse qui ne tombera pas. D'où une seule porte,
`temps_impose(partie, semaine)`, et trois façons de la passer :
  - `weather_state(…, temps_force(partie, semaine))` : la semaine elle-même ;
  - `wind_at(…, temps_impose(partie, semaine))` : son vent ;
  - `weather_signs`, `forecast`, `ciel_semaine` (…, impose=annonce(partie)) : les
    semaines à venir.

QUELLE SEMAINE ? L'option parle comme l'écran : la clé "12" est le temps que MONTRE le
snapshot de la semaine 12, donc celui de la semaine que le moteur vient de simuler, la 11.
`lire_option` fait ce décalage une fois ; ensuite tout le monde compte en semaines du moteur.
"""
from __future__ import annotations
from functools import partial

from calendrier import wiy_de
from sim.weather import WeatherEvent

# Sec, pluie et vent restent sous le seuil des coups durs (`sim/ciel.SEUIL_SEVERE`, 0,8) : un
# mois de pluie imposée n'annonce pas « l'hiver de tous les dangers ». Le gel et la canicule
# sont AU-DESSUS, exprès : le gel doit geler les feuilles (relève des vivaces ③ ; à 1,0 avant,
# soit −9 °C, il ne brûlait presque rien). À 1,6, soit −14 °C, un fraisier sur terre claire perd
# tout et son voisin paillé garde une bonne part des siennes ; à 2,0 l'un et l'autre perdent
# tout, on ne voit plus ce que vaut la paille. La canicule doit chauffer (7 °C de plus que la
# normale ; celles du jeu en donnent 5,7 en moyenne [132 canicules, 6 graines]). Conséquence :
# deux semaines de suite de l'un ou de l'autre passent le seuil du grand danger
# (`sim/ciel.COMPOSE_SEUIL`, 1,8), et le ciel l'annonce en se plombant. Le beau temps n'a ni
# force ni signe : c'est l'absence d'événement, imposée pour que rien d'autre ne tombe cette
# semaine-là.
GENRES = {
    "sec":      WeatherEvent("Sécheresse", 0.5, 1, "global"),
    "pluie":    WeatherEvent("Pluie prolongée", 0.5, 1, "global"),
    "gel":      WeatherEvent("Gelée tardive", 1.6, 1, "global"),
    "beau":     WeatherEvent("Beau temps", 0.0, 1, "global"),
    "canicule": WeatherEvent("Canicule", 1.0, 1, "global"),
    "vent":     WeatherEvent("Tempête", 0.5, 1, "global"),
}
_SEMAINES = frozenset(str(s) for s in range(1, 53))


def lire_option(option) -> dict[int, str]:
    """`{"12": "sec", "25": "pluie"}` (semaine de l'année affichée → genre, tous les ans)
    → `{semaine de l'année simulée: genre}`, à poser dans `game_state["temps_impose"]`.
    Vide si l'option est absente ; `ValueError` en clair si elle est mal écrite."""
    if option is not None and not isinstance(option, dict):
        raise ValueError(f"temps_impose doit être un dictionnaire (reçu {option!r})")
    lu = {}
    for affichee, genre in (option or {}).items():
        if str(affichee) not in _SEMAINES or genre not in GENRES:
            raise ValueError(f"temps_impose : {affichee!r} → {genre!r} ; attendu une semaine "
                             f"de 1 à 52 et {' | '.join(GENRES)}")
        lu[wiy_de(int(affichee) + 51)] = genre          # la semaine d'avant, 1 → 52
    return lu


def temps_impose(game_state: dict, week: int) -> WeatherEvent | None:
    """L'événement que la partie impose à la semaine ABSOLUE `week`, None sinon."""
    genre = game_state.get("temps_impose", {}).get(wiy_de(week))
    return GENRES[genre] if genre else None


def temps_force(game_state: dict, week: int) -> WeatherEvent | bool:
    """Le 3ᵉ argument de `weather_state` : le temps imposé, sinon le drapeau du banc
    `pluie_continue` (absent du jeu → False → la météo du ciel)."""
    return temps_impose(game_state, week) or game_state.get("pluie_forcee", False)


def annonce(game_state: dict):
    """La même porte pour qui lit plusieurs semaines d'avance : `semaine → événement`."""
    return partial(temps_impose, game_state)
