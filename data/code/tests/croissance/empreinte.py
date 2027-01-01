"""
SYMBIOSE — tests/croissance/empreinte.py
L'empreinte (hauteur, couronne, racines) DÉRIVÉE de la structure : la tomate, le pommier, et
le basilic, témoin qui n'a pas de squelette.
"""
from plants import Tomato, Basil, AppleTree, PlantInstance
import sim.growth as G
from tests.croissance.harness import POS, SEED, _fresh, check


# --- 6. Allure d'empreinte (tronçon 2) : la TOMATE migrée lit la structure -----
#
# La tomate est la 1re espèce `procedural_growth` : son empreinte
# (height_at/canopy_radius_at/root_radius_at) est DÉRIVÉE de la structure (§G), plus
# des stades. On valide l'ALLURE en croissance libre (semaine d'été fixe pour
# écarter le ralenti hivernal) : la flèche monte MONOTONIQUEMENT de ~3 cm vers son
# gabarit (~150 cm), la couronne s'élargit dans l'enveloppe, le tout déterministe.
# Au-delà du pic, la plante S'ÉTALE (auxine relâchée avec l'âge, §D.1) — on ne teste
# donc la monotonie QUE sur la phase de montée (jusqu'au pic).

H_GABARIT = 150.0   # Tomato.max_height_cm
FHW       = 18.0    # Tomato.foliage_halfwidth (couronne minimale, flèche droite)
CR_ENV    = FHW + 32.0   # enveloppe de couronne = foliage_halfwidth + max_extent_cm


def _free_growth(plant, n, week=20):
    """Croissance libre déterministe (été fixe, pleine vigueur) ; renvoie les
    trajectoires d'empreinte (hauteur, rayon de couronne)."""
    plant.growth_factor = 1.0
    hs, crs = [], []
    for _ in range(n):
        G.grow_plant(plant, SEED, week)
        hs.append(Tomato.height_at(plant))
        crs.append(Tomato.canopy_radius_at(plant))
    return hs, crs


def test_allure_tomate():
    p = _fresh()
    hs, crs = _free_growth(p, 80)
    peak = max(range(len(hs)), key=lambda i: hs[i])
    # Départ bas (jeune flèche) puis montée jusqu'au gabarit.
    check("allure: départ bas (~3 cm)", hs[0] < 10, f"h0={hs[0]:.1f}")
    check("allure: hauteur monte vers le gabarit (~150 cm)",
          140 <= hs[peak] <= H_GABARIT + 6, f"pic={hs[peak]:.1f}@t{peak+1}")
    check("allure: jamais au-dessus du gabarit", max(hs) <= H_GABARIT + 6,
          f"max={max(hs):.1f}")
    check("allure: montée monotone (jusqu'au pic)",
          all(hs[i] >= hs[i-1] - 1e-9 for i in range(1, peak + 1)))
    # Couronne : non nulle dès le départ (foliage_halfwidth), s'élargit dans l'enveloppe.
    check("allure: couronne non nulle au départ", abs(crs[0] - FHW) < 1e-6,
          f"cr0={crs[0]:.1f}")
    # +overshoot : l'apex latéral se retire APRÈS avoir dépassé max_extent d'un pas
    # d'élongation (la couronne peut donc excéder l'enveloppe nominale de ~1 tick).
    check("allure: couronne dans l'enveloppe", FHW - 1e-6 <= max(crs) <= CR_ENV + G.GROWTH_SPEED,
          f"crmax={max(crs):.1f} (env={CR_ENV:.0f}+{G.GROWTH_SPEED:.0f})")
    check("allure: couronne monotone (jusqu'au pic)",
          all(crs[i] >= crs[i-1] - 1e-9 for i in range(1, peak + 1)))
    # root_radius dérivé (= PROC_ROOT_RATIO · couronne).
    check("allure: rayon racinaire dérivé de la couronne",
          abs(Tomato.root_radius_at(p) - Tomato.canopy_radius_at(p)) < 1e-6)


def test_allure_determinisme():
    p1, p2 = _fresh(), _fresh()
    h1, c1 = _free_growth(p1, 60)
    h2, c2 = _free_growth(p2, 60)
    check("allure: empreinte déterministe (60 ticks)", h1 == h2 and c1 == c2,
          f"hfin {h1[-1]:.1f} vs {h2[-1]:.1f}")


def test_temoin_non_migre():
    """Une espèce NON migrée (Basil) garde l'ancien chemin (empreinte = stades) :
    elle ne pousse plus de structure (FORMES ⑤) et footprint reste None."""
    check("témoin: Tomato migrée (procedural_growth)", Tomato.procedural_growth)
    check("témoin: Basil non migrée", not Basil.procedural_growth)
    b = PlantInstance(plant_class=Basil, position=POS)
    cr_avant = Basil.canopy_radius_at(b)
    b.growth_factor = 1.0
    for k in range(20):
        G.grow_plant(b, SEED, 1 + k)
    check("témoin: sans squelette, le collet seul (FORMES ⑤)", len(b.segments) == 1,
          f"len={len(b.segments)}")
    check("témoin: le collet vieillit (âge du pied)", b.segments[0].age_weeks == 20,
          f"age={b.segments[0].age_weeks}")
    check("témoin: empreinte = stades (inchangée par la structure)",
          Basil.canopy_radius_at(b) == cr_avant, f"cr={Basil.canopy_radius_at(b)}")
    check("témoin: cache d'empreinte jamais peuplé", b.footprint is None)


# --- 8. Allure pommier (tronçon 3bis) : 1re LIGNEUSE migrée ----------------
#
# Le pommier (AppleTree) est la 1re pérenne ligneuse `procedural_growth` : son
# empreinte (height/canopy/root) est DÉRIVÉE de la structure (§G), plus de
# l'age_curve interpolée. Cible d'allure = la fenêtre du golden (10 ans →
# ~350 cm de haut, ~200 cm de couronne ; §E.3 « reproduire l'allure d'abord »).
# On valide en croissance libre sur 520 ticks (cycle saisonnier RÉEL via 1+k,
# growth_factor=1.0) : montée monotone de la flèche vers ~350, couronne qui
# s'élargit (l'étalement `etale` émerge du relâchement d'auxine), bornage.


def _grow_apple(n=520):
    p = PlantInstance(plant_class=AppleTree, position=POS)
    p.growth_factor = 1.0
    hs, crs, lens = [], [], []
    for k in range(n):
        G.grow_plant(p, SEED, 1 + k)            # cycle saisonnier réel (1+k)
        hs.append(AppleTree.height_at(p))
        crs.append(AppleTree.canopy_radius_at(p))
        lens.append(len(p.segments))
    return p, hs, crs, lens


def test_allure_pommier():
    p, hs, crs, lens = _grow_apple()
    h10, cr10 = hs[-1], crs[-1]
    # Montée : départ bas (jeune flèche), an 10 dans ±20 % du gabarit (350 cm).
    check("pommier: départ bas (~30 cm)", hs[0] < 40, f"h0={hs[0]:.1f}")
    check("pommier: hauteur an 10 ≈ 350 (±20 %)", 300 <= h10 <= 420, f"h10={h10:.1f}")
    check("pommier: montée monotone (la flèche ne redescend jamais)",
          all(hs[i] >= hs[i-1] - 1e-9 for i in range(1, len(hs))), f"h10={h10:.1f}")
    # Couronne : non nulle au départ (foliage_halfwidth), s'élargit vers ~200 (±20 %).
    check("pommier: couronne non nulle au départ",
          crs[0] >= AppleTree.foliage_halfwidth - 1e-9, f"cr0={crs[0]:.1f}")
    check("pommier: couronne an 10 ≈ 200 (±20 %)", 160 <= cr10 <= 240, f"cr10={cr10:.1f}")
    check("pommier: couronne s'élargit (cr10 > cr0)", cr10 > crs[0],
          f"{crs[0]:.1f}→{cr10:.1f}")
    # Bornage (run éternel) : len plafonné par max_segments, jamais éteint.
    check("pommier: structure bornée (≤ max_segments)",
          max(lens) <= AppleTree.max_segments, f"max={max(lens)} (cap={AppleTree.max_segments})")
    check("pommier: jamais éteint (≥1, run éternel)", min(lens) >= 1, f"min={min(lens)}")


def test_allure_pommier_determinisme():
    _, h1, c1, _ = _grow_apple(260)
    _, h2, c2, _ = _grow_apple(260)
    check("pommier: empreinte déterministe (260 ticks)", h1 == h2 and c1 == c2,
          f"hfin {h1[-1]:.1f} vs {h2[-1]:.1f}")
