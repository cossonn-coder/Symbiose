"""
SYMBIOSE — tools/simserver/mots.py
Des MOTS au lieu des chiffres dans les messages de geste (sprint GESTES LISIBLES ①,
conception §5 ; philo #5 : pas de chiffre en HUD primaire).

Le pont fabrique les phrases de retour d'un geste ; ce module leur prête ses
traductions :
  - `quantite_en_mots` : une masse de matière (paillis, BRF, feuilles, compost) dite
    par paliers exprimés en DOSES de paillis (`PAILLAGE_DOSE`, ce qu'un geste
    `pailler` consomme) — l'unité que le joueur sent : « de quoi couvrir un plot » ;
  - `vigueur_en_mots` : un gain de Vigueur dit en ressenti ;
  - `repas_en_mots` : la même chose pour un aliment, plus le ventre plein (D192) ;
  - `drainage_en_mots` : l'eau qu'un fossé trouve à emporter (l'air qui sèche ③).

Les champs numériques du bilan (`cost`, `gain`, `vigueur`) restent au result pour la
vue : seule la PHRASE change. Lecture pure, aucune règle de jeu ici.
"""
from __future__ import annotations

from fields.ecofields import PAILLAGE_DOSE
from fields.sous_sol import eau_en_trop
from sim.vigueur import ensure_player

# Paliers de quantité, en doses de paillis (borne haute exclue → mot). Le dernier
# mot couvre tout ce qui dépasse. Calibrage F5 (ressenti).
_PALIERS_DOSES = ((0.25, "une pincée"), (0.75, "une poignée"),
                  (2.0, "une brassée"), (5.0, "un panier plein"))
_AU_DELA = "une pleine charretée"

# Paliers de Vigueur à l'échelle d'UNE bouchée (D192), ventre vide : une cerise est un
# frisson, une pomme se sent (~0,2 [1 an, n=2 seeds]), une pomme d'arbre éclatant rend la
# force (2,0, sa fiche).
_PALIERS_VIGUEUR = ((0.1, "à peine un frisson de force"),
                    (1.0, "un peu de force revient"),
                    (3.0, "la force revient"))
_VIGUEUR_AU_DELA = "une vague de force"

# Sous cette faim, le ventre est plein : la bouchée suivante rend moins du tiers.
_FAIM_BASSE = 0.3

# Eau en trop, en mm, sous laquelle un fossé n'a rien à emporter : la terre s'égoutte par
# moitiés, il en traîne toujours une trace (gros trous d'une argile : 26 mm, haut et milieu).
_EGOUTTAGE_MM = 1.0


def quantite_en_mots(q: float) -> str:
    """Une quantité de matière dite en mots (paliers en doses de `PAILLAGE_DOSE`)."""
    doses = q / PAILLAGE_DOSE
    for borne, mot in _PALIERS_DOSES:
        if doses < borne:
            return mot
    return _AU_DELA


def vigueur_en_mots(g: float) -> str:
    """Un gain de Vigueur dit en ressenti. Négatif = un organe toxique mangé
    (D139 caractères vivants ②, `sim/gout.py`) : la force s'en va."""
    if g < 0.0:
        return "le ventre se noue, la force s'en va"
    for borne, mot in _PALIERS_VIGUEUR:
        if g < borne:
            return mot
    return _VIGUEUR_AU_DELA


def repas_en_mots(gs: dict, player: str, g: float) -> str:
    """Ce que le joueur ressent après avoir avalé un aliment qui lui a rendu `g` : la
    force, et le ventre plein s'il n'a presque plus faim. Un poison se dit seul."""
    mots = vigueur_en_mots(g)
    corps = ensure_player(gs, player).get("corps")
    if g >= 0.0 and corps is not None and corps["faim"] < _FAIM_BASSE:
        mots += ", le ventre est plein"
    return mots


def drainage_en_mots(eco, r: int, c: int) -> str:
    """Ce que `drainer` va emporter de la parcelle, à lire AVANT le geste. Le geste passe et
    coûte dans les trois cas : c'est la terre qui répond, pas une règle qui refuse."""
    if eco.eau_surface.at_plot(r, c) > 0.0:
        return "drainé : la flaque s'écoule, le marais recule"
    if eau_en_trop(eco, r, c) >= _EGOUTTAGE_MM:
        return "drainé : l'eau en trop s'en va, l'air revient"
    return "la terre n'avait pas d'eau en trop"
