"""
SYMBIOSE — sim/conservation.py
Les graines gardées VIEILLISSENT (outils, les limites ② ; DEC-13, DEC-21). Conception :
`docs/perf/run_eternel/conception_memoire_bornee.md`.

    pleine force ──(D ans, `conservation_ans` de l'espèce)──► faiblit ──(D ans)──► disparaît

  - `force`          : ce qu'il reste à une graine, de 1 à 0. `planter` la pose sur le grain,
                       et la levée en multiplie l'indice de niche : une graine faible attend
                       plus longtemps en terre ;
  - `passer_semaine` : une fois par semaine, date les nouvelles, retire les mortes, et prévient
                       quand une espèce commence à faiblir, donc D ans avant la perte ;
  - `faibles`        : combien de graines ont commencé à faiblir, pour la vue ;
  - la LIGNE DE LOG et les deux textes du carnet (patron `sim/arbre_venu_seul.py`) ;
  - `lire_option`, `vieillir` : l'option d'ouverture `vieillir_graines`, un outil d'essai.

📖 Pédagogie — seule la SEMAINE D'ENTRÉE est écrite sur une graine ; son âge et sa force se
lisent. Rien à mettre à jour chaque semaine sur vingt mille graines. Et comme `add` ajoute au
bout, un lot est rangé de la plus vieille à la plus jeune : les mortes sont toutes au début, les
nouvelles toutes à la fin. On part de chaque bout et on s'arrête à la première qui ne change pas.

HORS TICK : c'est le pont qui appelle (`tools/simserver/commands.py`). Aucun hasard.
"""
from __future__ import annotations

import re
from bisect import bisect_left

from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE

_SEMAINES_AN = 52

KIND = "graines_faibles"
CONCEPT = "lignée"          # garder et ressemer ses graines : `sim/lignee.py`
# « ({e}) » et non « graines de {e} » : pas d'élision à faire devant ail, ortie ou armoise.
CARNET: dict[str, str] = {
    "descriptif": "Mes graines gardées ({e}) ne sont plus toutes jeunes. Elles lèveront moins "
                  "bien si j'attends encore.",
    "interprétatif": "Mes graines gardées ({e}) faiblissent : même au sec, une graine vit tout "
                     "bas et use ses réserves. Les semer maintenant, puis garder celles de la "
                     "récolte, c'est ainsi qu'une lignée dure.",
}


# Semaines de pleine force par espèce ; None = ne vieillit pas (arbres).
_DUREE = {cle: cls.conservation_ans and cls.conservation_ans * _SEMAINES_AN
          for cle, cls in {**PERENNIAL_CATALOGUE, **PLANT_CATALOGUE}.items()}


def force(graine, semaine: int) -> float:
    """1 jusqu'à D ans, puis en ligne droite jusqu'à 0 à 2 × D. Une graine sans date vient
    d'entrer en banque."""
    duree = _DUREE.get(graine.species)
    if duree is None or graine.semaine is None:
        return 1.0
    return min(1.0, max(0.0, 2.0 - (semaine - graine.semaine) / duree))


def faibles(bank, semaine: int) -> dict[str, int]:
    """{espèce: graines qui ont commencé à faiblir}, sans les espèces qui n'en ont pas."""
    comptes = {}
    for espece, lot in bank.lots.items():
        duree = _DUREE.get(espece)
        if duree is None:
            continue
        n = bisect_left(lot, semaine - duree,
                        key=lambda g: semaine if g.semaine is None else g.semaine)
        if n:
            comptes[espece] = n
    return comptes


def _retirer_mortes(lot: list, duree: int | None, semaine: int) -> None:
    """Le lot est daté."""
    if duree is None:
        return
    n, fin = 0, semaine - 2 * duree
    while n < len(lot) and lot[n].semaine <= fin:
        n += 1
    del lot[:n]


def passer_semaine(bank, semaine: int, prevenues: dict) -> list[str]:
    """Lignes à ajouter au log de la semaine qui vient d'être jouée. `semaine` = celle qui
    s'ouvre : on juge l'âge qu'auront les graines quand le joueur les reverra, comme
    `sim/reserve.py`. Les nouvelles, elles, sont entrées la semaine d'avant. `prevenues` =
    {espèce déjà signalée: semaine de la note}, tenu ici ; l'espèce en sort quand elle n'a plus
    de graine faible."""
    lignes = []
    for espece, lot in (bank.lots if bank is not None else {}).items():
        for graine in reversed(lot):
            if graine.semaine is not None:
                break
            graine.semaine = semaine - 1
        duree = _DUREE.get(espece)
        faible = duree is not None and lot and lot[0].semaine < semaine - duree
        if faible:
            _retirer_mortes(lot, duree, semaine)
            faible = lot and lot[0].semaine < semaine - duree
        if not faible:
            prevenues.pop(espece, None)
        elif espece not in prevenues:
            prevenues[espece] = semaine - 1
            lignes.append(ligne_faibles(espece))
    return lignes


# --- Option d'ouverture `vieillir_graines` -------------------------------------------------
def lire_option(option) -> int:
    """Années de vieillissement, 0 si l'option est absente ; `ValueError` si elle est mal
    écrite. `bool` à part : en Python, `True` est un entier."""
    if option is None:
        return 0
    if isinstance(option, bool) or not isinstance(option, int) or option < 0:
        raise ValueError(f"vieillir_graines doit être un nombre entier d'années, 0 ou plus "
                         f"(reçu {option!r})")
    return option


def vieillir(bank, ans: int, semaine: int) -> None:
    """Toute la banque prend cet âge ; ce qui en meurt la quitte aussitôt."""
    for espece, lot in bank.lots.items():
        for graine in lot:
            graine.semaine = semaine - ans * _SEMAINES_AN
        _retirer_mortes(lot, _DUREE.get(espece), semaine)


# --- Ligne de log -------------------------------------------------------------------------
# `  🏺 Graines qui faiblissent : tomate` (clé du catalogue ; pas de lieu, elles sont en banque)
MARQUEUR = "🏺"
_RE = re.compile(r"🏺 Graines qui faiblissent : ([a-z_]+)$")


def ligne_faibles(espece: str) -> str:
    return f"  {MARQUEUR} Graines qui faiblissent : {espece}"


def lire_faibles(line: str) -> str | None:
    """L'espèce d'une ligne de graines qui faiblissent, sinon None."""
    m = _RE.search(line) if MARQUEUR in line else None
    return m.group(1) if m else None
