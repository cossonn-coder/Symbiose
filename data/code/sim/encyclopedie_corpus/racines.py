"""
SYMBIOSE — sim/encyclopedie_corpus/racines.py
La phrase « racines » de chaque plante (lire sous terre ②, EX-42) : où elles vont, si les
champignons des racines l'aident, si sa touffe court. Ajoutée au niveau 2 de la fiche par
`encyclopedie_corpus/__init__.py`. Conception : `docs/champs/sol/conception_lire_sous_terre.md`,
point 3.

📖 Pédagogie — la phrase est FABRIQUÉE depuis ce que lit le calcul : les trois parts de
l'espèce (`racines_possibles`), sa famille, l'avancée de sa touffe. Personne ne l'écrit à la
main, elle ne peut donc pas dire autre chose que le jeu, et une espèce neuve a la sienne sans
qu'on y pense. Ce sont les parts de l'ESPÈCE : celles d'une plante glissent chaque semaine.

Elle dit où vont les racines, jamais quand la plante a soif (DEC-58) : l'achillée flétrit
avant les arbres, le thym presque jamais, et la place des racines n'explique pas tout.
"""
from __future__ import annotations

from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol.fiches_reseaux import RACINES
from fields.sous_sol.racines_vivantes import racines_possibles

TERRE_PROFONDE = 3       # étages ouverts aux racines : ni roche au milieu, ni au fond

# Arbres au pied desquels le réseau des racines montre ses champignons (familles ou noms).
HOTES_VISIBLES = frozenset(h for esp in REGISTRE_FONGIQUE.values()
                           if esp.reseau == RACINES.nom for h in esp.hotes)

# Espèces remarquables : leur phrase à elles, à la place de la première. Ce qu'elle affirme est
# vérifié contre le calcul (`tests/test_encyclopedie_terre.py`).
A_PART = {
    "achillee": "Aucune plante du jardin n'a ses racines si près de la surface : elles restent "
                "presque toutes dans le haut de la terre.",
    "consoude": "Ses racines sont les plus profondes du jardin : aucune autre plante n'en "
                "envoie autant jusqu'au fond de la terre.",
    "sphaigne": "Elle n'a pas de vraies racines : elle boit par ses tiges, surtout dans le haut "
                "de la terre.",
}
SANS_RACINES = frozenset({"sphaigne"})      # une mousse : rien à dire de ses racines ni du réseau


def ou_vont(parts: tuple) -> str:
    """Où vont les racines, depuis leurs parts (haut, milieu, fond)."""
    haut, _, fond = parts
    if fond == 0.0:
        if haut >= 0.72:
            return ("Ses racines sont courtes : la plupart restent dans le haut de la terre, "
                    "aucune ne va au fond.")
        if haut >= 0.6:
            return ("Ses racines sont surtout dans le haut de la terre, le reste au milieu, et "
                    "aucune ne va au fond.")
        return "Ses racines se partagent entre le haut et le milieu de la terre, aucune ne va au fond."
    if haut >= 0.6:
        return ("Ses racines sont surtout dans le haut de la terre ; quelques-unes seulement "
                "vont jusqu'au fond.")
    if fond < 0.1:
        return ("Près de la moitié de ses racines descendent sous le haut de la terre, mais peu "
                "vont jusqu'au fond.")
    if fond < 0.15:
        return ("La moitié de ses racines descendent sous le haut de la terre, et une partie va "
                "jusqu'au fond.")
    return ("Ses racines sont profondes : plus de la moitié descendent sous le haut de la terre, "
            "et une bonne part va jusqu'au fond.")


def _reseau(espece) -> str:
    if espece.family in RACINES.non_hotes:
        return ("Elles ne nourrissent pas les champignons des racines et n'en reçoivent rien.")
    aide = "Quand le phosphore manque, les champignons des racines l'aident à en trouver"
    if HOTES_VISIBLES & {espece.family, espece.name}:
        return aide + ", et leurs chapeaux sortent parfois à son pied."
    return aide + "."


def _touffe(espece) -> str:
    if espece.vitesse_touffe_cm <= 0.0:
        return ""
    allee = ", et passe sous les allées" if espece.passe_sous_allee else ""
    return f"Sa touffe avance par son bord, au printemps{allee}."


def phrase_racines(cle: str, espece) -> str:
    """Ce que la fiche de l'espèce dit de ses racines, une à trois phrases."""
    phrases = [A_PART.get(cle) or ou_vont(racines_possibles(espece.racines_etages)[TERRE_PROFONDE])]
    if cle not in SANS_RACINES:
        phrases.append(_reseau(espece))
    phrases.append(_touffe(espece))
    return " ".join(p for p in phrases if p)
