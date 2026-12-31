"""
SYMBIOSE — sim/signes_visibles.py
Le POURPRE se VOIT-il à l'écran ? La règle de la vue (DEC-45), dite en Python à ce seul
endroit, pour que le carnet ne parle jamais d'une couleur que le joueur n'a pas eue sous les
yeux (lire sous terre ①, EX-41).

📖 Pédagogie — pourquoi une copie, alors que la vue sait déjà ? Parce qu'une plante peut
PORTER plusieurs signes et n'a qu'une COULEUR. Le moteur connaît les signes ; c'est la vue qui
choisit la couleur (`visuals/PlantRenderer.Pourpre.cs`, seuils `SeuilTeinte` de
`visuals/PlantRenderer.cs`), et le moteur ne peut pas la lire. Une copie peut dériver :
`tests/test_premieres_fois.py` relit donc les deux fichiers C# et compare.

Lecture pure. Rien ici ne décide d'une couleur : pour changer la règle, changer la vue d'abord.
"""
from __future__ import annotations

# Plus petite intensité dont la teinte change un pixel. Toute cause de cette table a une teinte
# propre, et aucune autre n'en a. Miroir de `SeuilTeinte`.
SEUIL_TEINTE: dict[str, float] = {
    "chlorose": 0.03, "pourpre": 0.005, "asphyxie": 0.075, "secheresse": 0.01,
    "senescence": 0.1, "maladie": 0.075, "ombre": 0.02, "rongeur_racinaire": 0.2,
    "acclimatation": 0.05, "oidium": 0.05,
}
# Les dégâts devant lesquels le pourpre s'efface. Miroir de `DegatsAvantPourpre`.
DEGATS_AVANT_POURPRE = frozenset({"secheresse", "asphyxie", "chlorose", "rongeur_racinaire",
                                  "maladie", "brulure"})
# Saisons où il s'efface aussi devant l'endurcissement. Miroir de `PlanteLue.SaisonFroide`.
SAISONS_FROIDES = ("automne", "hiver")


def pourpre_visible(symptomes: list[dict], saison: str) -> float:
    """L'intensité du pourpre si c'est la couleur que la plante MONTRE, 0 sinon. `symptomes` =
    la liste de `semiologie.leaf_symptoms`, telle que la vue la reçoit : arrondie, la plus
    forte d'abord. `saison` = celle du même snapshot."""
    for s in symptomes:
        cause = s["cause"]
        if (s["intensity"] >= SEUIL_TEINTE.get(cause, 0.0)
                and (cause in DEGATS_AVANT_POURPRE
                     or (cause == "acclimatation" and saison in SAISONS_FROIDES))):
            return 0.0
    # Le plus fort des signes à teinte propre donne la couleur ; à égalité, le premier.
    couleur = next((s for s in symptomes if s["cause"] in SEUIL_TEINTE), None)
    if (couleur is None or couleur["cause"] != "pourpre"
            or couleur["intensity"] < SEUIL_TEINTE["pourpre"]):
        return 0.0
    return couleur["intensity"]
