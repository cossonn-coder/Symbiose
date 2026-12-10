"""
SYMBIOSE — sim/observation_pluie.py
Le palier 1 du concept `météo` se MÉRITE en observant la pluie et son effet
(sprint FENÊTRE MÉTÉO ③, conception `docs/joueur/interface/conception_fenetre_meteo_rose.md` §3.1).

📖 Pédagogie — deux manières d'avoir « vu la pluie », la première venue gagne :
  (A) PENDANT puis APRÈS : le joueur survole une plante pendant une semaine pluvieuse
      `w`, puis survole encore une plante dans les semaines `w+1 … w+3`. Il a regardé
      le jardin sous la pluie, puis le jardin d'après la pluie.
  (B) AVANT / APRÈS : il survole une plante qui porte le signe visible `secheresse`,
      il pleut, puis il survole la MÊME plante (même lieu) et le signe a disparu. Il a
      vu la pluie relever une plante flétrie.
Les deux mènent à `maitrise.decouvrir(…, "météo")` (palier 0 → 1). Une découverte par
une autre voie (lever une stagnation `froid`, cf. `maitrise_detection`) vaut aussi :
ce module ne bloque rien, il s'arrête dès que le concept est connu.

ÉTAT BORNÉ (jamais un historique) : `game_state["observation_pluie"][player]` =
  - `pluie` : la dernière semaine pluvieuse pendant laquelle une plante a été survolée ;
  - `sec`   : `[lieu…, semaine]` du dernier survol d'une plante assoiffée (un seul).
Dict JSON pur → futur save tel quel. Créé au premier survol UTILE (opt-in).

Couche `sim`, HORS TICK : appelé par le pont au survol (`cmd_observer`). Le moteur ne
l'importe jamais → golden NEUTRE. Zéro RNG : la pluie est une fonction pure de
`(seed, semaine)` (`champignon_role.semaine_pluvieuse`, le prédicat des carpophores).
"""
from __future__ import annotations

from sim import maitrise
from sim.champignon_role import semaine_pluvieuse

CONCEPT = "météo"
SIGNE_SEC = "secheresse"     # clé du signe visible de la soif (`sim/signes_corpus.py`)
DELAI_APRES = 3              # (A) le survol « d'après » tombe dans w+1 … w+DELAI_APRES

_CLE = "observation_pluie"


def _etat(game_state: dict, player: str) -> dict:
    """Tranche du joueur, créée à la volée (seulement quand il y a quelque chose à noter)."""
    return game_state.setdefault(_CLE, {}).setdefault(player, {})


def _pluie_entre(game_state: dict, debut: int, fin: int) -> bool:
    """A-t-il plu une semaine de `]debut, fin]` ? Boucle courte (fonction pure, hash)."""
    return any(semaine_pluvieuse(game_state, w) for w in range(debut + 1, fin + 1))


def noter_survol(game_state: dict, player: str, semaine: int, zone: tuple,
                 signe: str | None) -> bool:
    """Un survol de PLANTE à la semaine `semaine` (la dernière simulée, convention de
    `cmd_observer`), au lieu `zone` (`(tile, r, c)`, `(tile,)` ou `()`), portant le
    signe visible `signe` (ou rien). Renvoie True ssi ce survol vient de faire découvrir
    le concept `météo`. Idempotent : concept déjà connu → rien, aucune écriture."""
    if maitrise.palier(game_state, player, CONCEPT) >= 1:
        return False
    st = (game_state.get(_CLE) or {}).get(player) or {}
    gagne = False
    # (A) un survol pendant la pluie, il y a 1 à DELAI_APRES semaines.
    w = st.get("pluie")
    if w is not None and w < semaine <= w + DELAI_APRES:
        gagne = True
    # (B) la même plante assoiffée, revue sans le signe après une pluie.
    sec = st.get("sec")
    if (sec is not None and signe != SIGNE_SEC and len(zone) == 3
            and tuple(sec[:-1]) == tuple(zone)
            and _pluie_entre(game_state, sec[-1], semaine)):
        gagne = True
    if gagne:
        return maitrise.decouvrir(game_state, player, CONCEPT)
    # Mémoire bornée : la dernière occurrence utile de chaque voie.
    if semaine_pluvieuse(game_state, semaine):
        _etat(game_state, player)["pluie"] = semaine
    if signe == SIGNE_SEC and len(zone) == 3:
        _etat(game_state, player)["sec"] = [*zone, semaine]
    return False
