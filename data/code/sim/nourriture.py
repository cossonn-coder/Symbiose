"""
SYMBIOSE — sim/nourriture.py
Ce que NOURRIT un aliment du jardin (D192, `docs/joueur/vigueur/conception_economie_vigueur.md`
§3) : la fiche de chaque espèce fruitière, la feuille, le champignon. Le miel garde son
ratio à lui (`sim/actions/ruche.py`).

Ces valeurs sont celles d'un ventre VIDE : la faim (`sim/corps.py`) les réduit ensuite, une
seule faim pour tous les aliments.

📖 Pourquoi une fiche plutôt que la masse du fruit ? `Fruit.masse` est une masse de LITIÈRE,
provisoire pour les herbacées (une fraise y pèse plus qu'une pomme). Et une noix, grasse,
nourrit plus que sa taille.

Module PUR : aucun import interne, aucun effet de bord.
"""
from __future__ import annotations

from typing import NamedTuple


class Fiche(NamedTuple):
    effort: float    # Vigueur pour cueillir UN fruit (pas encore débitée : D137)
    nourrit: float   # Vigueur rendue par UN fruit mûr, ventre vide


# Par clé de catalogue. Toute espèce `fruitier = True` doit y être (`tests/test_nourriture.py`).
# Nombres PLACEHOLDERS : au banc ③, chaque fruit nourrit plus que son effort selon sa fiche,
# mais pas toujours en jeu (`qi_local` d'un arbre de bord ; `00_etat.md` du sprint D192).
FICHES: dict[str, Fiche] = {
    "pommier":     Fiche(0.20, 2.0),
    "courgette":   Fiche(0.20, 1.2),
    "tomate":      Fiche(0.15, 1.2),
    "figuier":     Fiche(0.08, 0.8),
    "noyer":       Fiche(0.05, 0.6),
    "fraisier":    Fiche(0.05, 0.4),
    "chene":       Fiche(0.03, 0.3),    # gland
    "framboisier": Fiche(0.02, 0.15),
    "noisetier":   Fiche(0.02, 0.15),
    "cerisier":    Fiche(0.02, 0.10),
    "hetre":       Fiche(0.01, 0.08),   # faîne
}
# Espèce sans fruits traçables en jeu (seuls des tests lui en posent) : une petite baie.
SANS_FICHE = Fiche(0.02, 0.10)

FEUILLE = 1.5       # une feuille de plante éclatante (× `vigueur_plante`)
CHAMPIGNON = 4.0    # un champignon comestible bien venu (× densité bornée à 1)


def fiche(cle: str | None) -> Fiche:
    """Fiche d'une espèce par sa clé de catalogue."""
    return FICHES.get(cle, SANS_FICHE)
