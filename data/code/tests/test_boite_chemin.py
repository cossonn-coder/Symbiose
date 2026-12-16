"""
SYMBIOSE — tests/test_boite_chemin.py
Sprint RETOUCHES RIVIÈRE & CHEMIN ① (D157) : le chemin de la boîte aux lettres ne part
JAMAIS d'un bord de falaise.

Couvre (kickoff `sprints/rendu/splatting/sprint_retouches_riviere_chemin/01_bord_chemin.md`) :
  1. Sur 1000 graines avec `generer_ceinture(seed)` : le bord retenu n'est jamais une falaise.
  2. Graines sans falaise : bord identique à l'ancien tirage (aucune boîte ne bouge).
  3. Graines avec falaise sur le bord tiré : glissement au prochain bord non-falaise
     en sens horaire (nord → est → sud → ouest).
  4. Sans clé `ceinture` : bord = ancien tirage.
  5. Bancs `chemin_riviere` (inchangé : rivière au bord du chemin) et `chemin_falaise`
     (témoin : falaise sur le bord tiré, chemin parti sur la rivière voisine).

Usage (depuis data/code/) :
  python3 -m tests.test_boite_chemin
"""
import sys

from world import House
from fields.noise import _hash_noise
from fields.peripherie import NOMS_COTES, generer_ceinture
from sim import catalogue as CA
from sim import boite_aux_lettres as BAL
from bancs import franchissements_lisiere as FL

J = "joueur_1"
N_GRAINES = 1000
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _ancien_cote(seed: int) -> str:
    """Le tirage d'avant D157, recalculé ici à l'identique (référence du test)."""
    return ("nord", "sud", "ouest", "est")[
        int(_hash_noise(seed, 0, BAL._CANAL, 0) * 4) % 4]


def _gs(seed: int, ceinture: bool = True) -> dict:
    gs = {"seed": seed, "house": House(), "tiles": []}
    CA.etat(gs, J)
    if ceinture:
        gs["ceinture"] = generer_ceinture(seed)
    return gs


def _falaises(gs) -> set[str]:
    return {NOMS_COTES[s["cote"]] for s in gs["ceinture"] if s["type"] == "falaise"}


def test_graines():
    print("1-3. Ceinture générée, graines 0..%d" % (N_GRAINES - 1))
    sur_falaise, bouge_sans, mauvais_glissement, avec = 0, 0, 0, 0
    for seed in range(N_GRAINES):
        gs = _gs(seed)
        cote = BAL.geometrie(gs)["cote"]
        falaises, ancien = _falaises(gs), _ancien_cote(seed)
        sur_falaise += cote in falaises
        if ancien not in falaises:
            bouge_sans += cote != ancien
        else:
            avec += 1
            i = NOMS_COTES.index(ancien)
            attendu = next(NOMS_COTES[(i + k) % 4] for k in range(1, 4)
                           if NOMS_COTES[(i + k) % 4] not in falaises)
            mauvais_glissement += cote != attendu
    check("jamais côté falaise", sur_falaise == 0, f"{sur_falaise} fautifs")
    check("graines sans falaise sous le chemin : bord inchangé", bouge_sans == 0,
          f"{bouge_sans} déplacés")
    check("glissement horaire au prochain bord non-falaise", mauvais_glissement == 0,
          f"{avec} graines glissées, {mauvais_glissement} fautives")
    check("le cas glissement est exercé", avec > 0, f"{avec}/{N_GRAINES}")


def test_sans_ceinture():
    print("4. Sans clé `ceinture`")
    ecarts = sum(BAL.geometrie(_gs(s, ceinture=False))["cote"] != _ancien_cote(s)
                 for s in range(N_GRAINES))
    check("bord = ancien tirage", ecarts == 0, f"{ecarts} écarts")


def test_bancs():
    print("5. Bancs franchissements")
    for seed in range(50):
        gs = _gs(seed, ceinture=False)
        FL.post_init_riviere(gs, J)
        geo = BAL.geometrie(gs)
        cote = NOMS_COTES.index(geo["cote"])
        if geo["cote"] != _ancien_cote(seed) or gs["ceinture"][cote]["type"] != "riviere":
            check("chemin_riviere inchangé (rivière au bord du chemin)", False, f"seed {seed}")
            return
        gs = _gs(seed, ceinture=False)
        FL.post_init_falaise(gs, J)
        geo = BAL.geometrie(gs)
        tire = NOMS_COTES.index(_ancien_cote(seed))
        if (gs["ceinture"][tire]["type"] != "falaise"
                or geo["cote"] != NOMS_COTES[(tire + 1) % 4]
                or gs["ceinture"][(tire + 1) % 4]["type"] != "riviere"):
            check("chemin_falaise témoin (falaise tirée, chemin sur la rivière)", False,
                  f"seed {seed}")
            return
    check("chemin_riviere inchangé (rivière au bord du chemin)", True, "50 graines")
    check("chemin_falaise témoin (falaise tirée, chemin sur la rivière)", True, "50 graines")


if __name__ == "__main__":
    test_graines()
    test_sans_ceinture()
    test_bancs()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)
