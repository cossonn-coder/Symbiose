"""
SYMBIOSE — fields/sous_sol/profils.py
Ce qu'il y a SOUS chaque tuile : la nature de la terre du milieu (20-60 cm) et du
fond (60-200 cm). Conception : `docs/champs/sol/conception_trois_profondeurs.md`.

📖 Pédagogie — le dessus d'une tuile (terre, argile, sable) ne dit pas tout : une
terre franche peut reposer sur de l'argile qui retient l'eau, ou sur de la roche qui
arrête les racines. Un PROFIL est ce triplet `(surface, milieu, fond)`. Il se tire une
fois, à la naissance du jardin, de la graine du monde et du rang de la tuile : même
graine, même jardin ; autre graine, autre terrain. La surface, elle, ne change jamais.

Ajouter un profil = ajouter une ligne à la surface voulue (la somme des parts fait 1).
"""

from __future__ import annotations

from fields.noise import _hash_noise

# surface → fiches (milieu, fond, part) [parts supposées, d'après la conception].
PROFILS = {
    "terre": (
        ("terre",  "terre",  0.35),
        ("terre",  "argile", 0.25),
        ("argile", "argile", 0.12),
        ("terre",  "sable",  0.13),
        ("terre",  "roche",  0.10),
        ("roche",  "roche",  0.05),
    ),
    "argile": (
        ("argile", "argile", 0.45),
        ("argile", "sable",  0.25),
        ("terre",  "terre",  0.15),
        ("argile", "roche",  0.15),
    ),
    "sable": (
        ("sable",  "sable",  0.40),
        ("argile", "argile", 0.25),
        ("sable",  "roche",  0.20),
        ("terre",  "argile", 0.15),
    ),
}

# Canal de tirage réservé, après ceux de la ceinture (91_00x) ; deux grands premiers
# écartent les tuiles voisines, sinon leurs tirages se ressemblent (défaut D92).
_CANAL = 93_001
_PAS_R = 7_919
_PAS_C = 104_729


def etages_a_racines(profil: tuple[str, str, str]) -> int:
    """Combien d'étages portent des racines : ni la roche ni ce qui est dessous."""
    return 1 if profil[1] == "roche" else 2 if profil[2] == "roche" else 3


def tirer_profil(surface: str, rang: int, graine: int) -> tuple[str, str, str]:
    """Profil `(surface, milieu, fond)` de la tuile de rang `rang` dans le monde de
    graine `graine` : la première fiche dont la part cumulée dépasse le tirage."""
    x = _hash_noise(graine, 0, _CANAL + _PAS_R * rang, _PAS_C * rang)
    cumul = 0.0
    for milieu, fond, part in PROFILS[surface]:
        cumul += part
        if x < cumul:
            break
    # Boucle finie sans `break` (tirage au ras de 1) : la dernière fiche.
    return surface, milieu, fond
