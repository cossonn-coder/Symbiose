"""
SYMBIOSE — tools/simserver/reseaux_pont.py
Les RÉSEAUX DE CHAMPIGNONS au pont (sprint RÉSEAUX FONGIQUES ④, 0.6.56) : où vit chacun
sous terre, et ce qu'un coup de bêche en tranche.

  - champs `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite` de la commande
    `fields` : la densité de chaque réseau, parcelle par parcelle, de 0 (rien) à 1 (plein) ;
  - `reseau_coupe` dans la réponse de `becher` : la part de fils blancs que la bêche vient de
    trancher, de 0 à 1 ; 0 quand le geste est refusé.
  Le réseau d'un champignon visible est le 9ᵉ champ de `carpophores` (`champignon_route.py`).

📖 Pédagogie — pourquoi envoyer ce que la bêche a coupé, alors que `reseau_*` dit déjà ce qui
vit sous terre ? Parce qu'après le geste il n'y a plus rien à lire : la parcelle est à zéro,
qu'elle ait été pleine ou vide. La vue ne peut donc montrer les fils blancs de la motte
retournée que si le geste lui dit ce qu'il vient de détruire. Le parasite n'y compte pas : ses
cordons sont noirs.

`reseau_bois` et l'ancien champ `mycelium` sont la même chose ; `mycelium` reste, la vue le lit.

Lecture : aucun réseau n'est modifié ici.
"""
from __future__ import annotations

from fields.sous_sol.fiches_reseaux import FICHES
from fields.sous_sol.reseaux import part_coupee

# Nom du champ → la clé du réseau. Lu dans les fiches : un cinquième réseau viendrait tout seul.
CHAMPS_RESEAUX = {f"reseau_{nom}": nom for nom in FICHES}


def carte_reseau(eco, champ: str, decimales: int) -> list[list[float]]:
    """Un des `CHAMPS_RESEAUX` sur toute la tuile, rang par rang."""
    nom = CHAMPS_RESEAUX[champ]
    return [[round(eco.reseau_au_plot(r, c, nom), decimales) for c in range(eco.cols)]
            for r in range(eco.rows)]


def coupe_a_venir(eco, r: int, c: int) -> float:
    """Ce que la bêche trancherait ici. À lire AVANT le geste : après, la parcelle est vide."""
    return round(part_coupee(eco, r, c), 4)
