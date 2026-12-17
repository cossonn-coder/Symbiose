"""
SYMBIOSE — tests/simserver/panier.py
Section 28 : option d'init « Panier offert (test) » (FINITIONS INVENTAIRE ①, D163 g,
protocole 0.6.38).

Patron `vigueur_infinie` : champ OPTIONNEL de `init`. En monde à appentis (full), il pose
un panier à l'appentis dès l'init → `player.capacite_outils` passe de 2 à 3. Absent → 2
(comportement d'avant). En smoke (aucun appentis, aucun outil-objet) → aucun effet.
"""
from .harness import check, ServerProc


def _capacite(s: ServerProc, **opts):
    s.send(cmd="init", seed=42, **opts)
    return s.send(cmd="snapshot")["snapshot"]["player"].get("capacite_outils")


def test_panier_offert():
    print("[panier offert (test) — finitions inventaire ①, 0.6.38]")
    s = ServerProc()
    sans = _capacite(s, config="full")
    check("full sans option : 2 cases", sans == 2, sans)
    avec = _capacite(s, config="full", panier_offert=True)
    check("full + panier_offert : 3 cases", avec == 3, avec)
    faux = _capacite(s, config="full", panier_offert=False)
    check("full + panier_offert=false : 2 cases", faux == 2, faux)
    smoke = _capacite(s, config="smoke", panier_offert=True)
    check("smoke + panier_offert : aucun effet (pas d'appentis)", smoke in (None, 0, 2), smoke)
    check("quit → exit 0", s.close() == 0)
