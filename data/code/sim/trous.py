"""
SYMBIOSE — sim/trous.py
Le registre des TROUS : les parcelles que le joueur a creusées (lire sous terre ③, EX-43).

📖 Pédagogie — pourquoi une marque, alors que `creuser` baisse déjà l'altitude ? Parce que
l'altitude ne dit pas QUI l'a baissée : elle naît d'un bruit, et la mare d'ouverture la change
aussi (`sim/mare_initiale.py`). Un creux naturel est une terre fermée ; on ne voit dedans que là
où une bêche l'a ouverte.

Ce n'est pas un effet écologique : aucun champ n'est lu ni écrit ici, et le tick ne lit jamais ce
registre. Rien ne rebouche un trou dans le jeu, donc une marque ne s'efface pas (la trace au sol
de `sim/traces_sol.py`, elle, s'estompe en six semaines : c'est la terre rejetée autour).

État : `game_state["trous"]` = `{tuile: [[r, c], …]}`, prêt pour le JSON, dans l'ordre où ils ont
été creusés. La clé n'existe pas tant que rien n'est creusé.
"""
from __future__ import annotations


def marquer_trou(game_state: dict, eco, r: int, c: int) -> None:
    """Note qu'on vient de creuser ici, une fois par parcelle. Une terre hors du jardin (`eco`
    monté à la main) n'a pas de tuile : rien à noter."""
    tuile = next((t for t, e in game_state.get("eco", {}).items() if e is eco), None)
    if tuile is None or est_un_trou(game_state, tuile, r, c):
        return
    game_state.setdefault("trous", {}).setdefault(tuile, []).append([r, c])


def est_un_trou(game_state: dict, tuile: str, r: int, c: int) -> bool:
    return [r, c] in game_state.get("trous", {}).get(tuile, ())
