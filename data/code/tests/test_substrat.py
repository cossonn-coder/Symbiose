"""
SYMBIOSE — tests/test_substrat.py
Tests ciblés du tronçon ① du sprint pots/bacs : le registre data-driven des
substrats (`world/substrat.py`) + le hook `drainage_override` de `tick_hydrology`.

Tronçon DATA PURE : aucun conteneur, aucune boucle touchée. Ces tests vérifient
seulement (a) le contenu du registre conforme à la CONCEPTION §2, (b) que les
tissus de pré-charge sont CONNUS du moteur, (c) l'accès `get_substrat`, et (d) que
`drainage_override` change bien le drainage d'un `EcoFields` jouet (le défaut
`None` laissant le comportement historique).

Le golden ÉCOLOGIQUE reste l'autorité du déterminisme ; ici on exerce la donnée
et le hook hors golden.

Usage (depuis data/code/) :
  python3 -m tests.test_substrat
"""
import sys

from fields import init_eco, DRAINAGE
from fields.ecofields import TISSU, FAIM_N_TISSUS
from world import SUBSTRATS, get_substrat, SubstratRecette

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "OK " if cond else "XX "
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


# --- A. Présence des 6 recettes ---
CLES_ATTENDUES = {"terreau", "compost", "drainant_mineral",
                  "lasagnes", "terre_jardin", "mycelium_use"}
check("6 clés exactes", set(SUBSTRATS) == CLES_ATTENDUES,
      detail=str(sorted(SUBSTRATS)))
check("toutes des SubstratRecette",
      all(isinstance(r, SubstratRecette) for r in SUBSTRATS.values()))


# --- B. Valeurs EXACTES du tableau §2 ---
def vals(r):
    return (r.drainage, r.structure_init, r.ph_init, r.npk_init,
            r.microbiome_init, r.litiere_precharge, r.herite_tuile)


ATTENDU = {
    "terreau":          (0.990, 0.85, 6.5, (1.2, 1.0, 1.0), 0.6, (), False),
    "compost":          (0.992, 0.90, 7.0, (2.2, 1.5, 1.8), 1.5, (), False),
    "drainant_mineral": (0.975, 0.95, 6.8, (0.2, 0.2, 0.2), 0.1, (), False),
    "lasagnes":         (0.988, 0.70, 6.5, (0.5, 0.4, 0.4), 0.8,
                         (("feuille", 2.0), ("herbace", 1.0), ("bois", 0.8)), False),
    "terre_jardin":     (0.993, 0.70, 6.5, (1.0, 1.0, 1.0), 0.5, (), True),
    "mycelium_use":     (0.985, 0.80, 6.5, (0.3, 0.3, 0.3), 0.5,
                         (("substrat", 2.0),), False),
}
for cle, attendu in ATTENDU.items():
    check(f"valeurs {cle}", vals(SUBSTRATS[cle]) == attendu,
          detail="" if vals(SUBSTRATS[cle]) == attendu else f"got {vals(SUBSTRATS[cle])}")

check("terre_jardin a herite_tuile=True", SUBSTRATS["terre_jardin"].herite_tuile)


# --- C. Tissus de pré-charge CONNUS du moteur ---
connus = frozenset(TISSU.keys()) | FAIM_N_TISSUS
for cle, rec in SUBSTRATS.items():
    for tissu, _m in rec.litiere_precharge:
        check(f"tissu {tissu!r} ({cle}) connu", tissu in connus,
              detail=f"connus={sorted(connus)}")


# --- D. get_substrat ---
check("get_substrat('compost') == registre",
      get_substrat("compost") is SUBSTRATS["compost"])
try:
    get_substrat("inexistant_xyz")
    check("get_substrat lève sur clé inconnue", False, detail="pas d'exception")
except KeyError:
    check("get_substrat lève sur clé inconnue", True)


# --- E. drainage_override change bien le drainage (EcoFields jouet) ---
# Deux mini-sols identiques, humidité de départ élevée pour voir le drainage agir :
# l'un au drainage de la terre (0.993), l'autre plus DRAINANT (0.90) → l'humidité
# finale doit être PLUS BASSE. MÊME tile_id : l'humus de fond est HÉTÉROGÈNE par
# `tile_id` (D56), et la rétention d'épaisseur le LIT.
HUM0 = 2.0
eco_ref = init_eco("jouet", 1, 1, humidite=HUM0)
eco_ovr = init_eco("jouet", 1, 1, humidite=HUM0)
eco_ref.tick_hydrology(drainage_override=DRAINAGE)
eco_ovr.tick_hydrology(drainage_override=0.90)    # substrat plus drainant
h_ref = eco_ref.humidite.data[0][0]
h_ovr = eco_ovr.humidite.data[0][0]
check("override 0.90 assèche davantage que le drainage de la terre", h_ovr < h_ref,
      detail=f"h_ref={h_ref:.4f} h_ovr={h_ovr:.4f}")

# L'override choisit aussi le CALCUL. L'ancienne attente (« override=DRAINAGE ≡ défaut »)
# est tombée avec trois profondeurs ② : sans override c'est une TUILE, dont l'excès
# descend dans l'étage du dessous ; un pot n'en a qu'un et n'y touche pas.
eco_tuile = init_eco("jouet", 1, 1, humidite=HUM0)
plein = eco_tuile.mm_milieu[0][0]
eco_tuile.tick_hydrology(semaine=40)              # hiver : l'air ne boit presque rien
check("sans override (tuile) : l'eau en trop descend dans le milieu",
      eco_tuile.mm_milieu[0][0] > plein, detail=f"{plein:.2f} → {eco_tuile.mm_milieu[0][0]:.2f} mm")
check("avec override (pot) : un seul étage, le dessous ne bouge pas",
      eco_ref.mm_milieu[0][0] == eco_ovr.mm_milieu[0][0] == plein)


# --- Bilan ---
fails = [n for n, ok in _results if not ok]
if fails:
    print(f"\n[test_substrat] FAIL — {len(fails)}/{len(_results)} rouges : {fails}")
    sys.exit(1)
print(f"\n[test_substrat] PASS — {len(_results)}/{len(_results)} OK")
