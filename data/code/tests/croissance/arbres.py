"""
SYMBIOSE — tests/croissance/arbres.py
Les arbres passés à la croissance procédurale (D91) : bouleau pleureur et son levier
gravitropique, cinq feuillus étalés, puis aulne, figuier et sapin.
"""
import math

from plants import AppleTree, Fig
from plants.perennials import (CherryTree, HornbeamTree, BeechTree,
                               WalnutTree, OakTree, Alder, FirTree, BirchTree)
from tests.croissance.harness import _grow_tree, check


def test_bouleau_d91_migre():
    """Le Bouleau était le TÉMOIN ligneux NON migré (D91 T1/T2) ; T3 le migre en
    croissance procédurale (levier gravitropique). On vérifie qu'il est DÉSORMAIS
    migré, que son empreinte est DÉRIVÉE de la structure (footprint peuplé, plus
    l'age_curve), qu'il pousse en flèche montante bornée/déterministe, et le port
    PLEUREUR (Betula pendula) : au moins un rameau distal dont l'extrémité RETOMBE
    sous son insertion — sans casser la flèche montante. HORS golden."""
    check("bouleau: AppleTree migré", AppleTree.procedural_growth)
    check("bouleau: migré en T3 (procedural_growth)", BirchTree.procedural_growth)
    p, hs, lens = _grow_tree(BirchTree)
    check("bouleau: a poussé (an 10 >> semis)", hs[-1] > 400.0, f"h10={hs[-1]:.1f}")
    check("bouleau: flèche montante monotone (leader dressé)",
          all(hs[i] >= hs[i-1] - 1e-9 for i in range(1, len(hs))), f"h10={hs[-1]:.1f}")
    check("bouleau: structure bornée (≤ max_segments)",
          max(lens) <= BirchTree.max_segments, f"max={max(lens)} (cap={BirchTree.max_segments})")
    check("bouleau: jamais éteint (≥1, run éternel)", min(lens) >= 1, f"min={min(lens)}")
    check("bouleau: empreinte dérivée de la structure (footprint peuplé)",
          p.footprint is not None)
    # Port pleureur : ≥1 rameau distal dont l'extrémité (dz = dir_z·length) est SOUS
    # son insertion → retombée gravitropique. Le tronc/leader, lui, monte (h10 élevé).
    droop = [s for s in p.segments
             if s.parent is not None and s.dir[2] * s.length_cm < -1e-6]
    check("bouleau: rameaux distaux qui RETOMBENT (port pleureur)",
          len(droop) >= 1, f"n_droop={len(droop)}")
    p2, h2, _ = _grow_tree(BirchTree, 260)
    p3, h3, _ = _grow_tree(BirchTree, 260)
    check("bouleau: empreinte déterministe (260 ticks)",
          h2 == h3 and p2.segments == p3.segments, f"hfin {h2[-1]:.1f} vs {h3[-1]:.1f}")


def test_gravitropic_droop_helper():
    """Levier gravitropique (D91 ③) — contrat du helper `_gravitropic_droop` :
    gain=0 OU off_axis=0 (sur l'axe du tronc) → direction INCHANGÉE (flèche dressée,
    golden bit-identique) ; gain>0 & off_axis>0 → la composante verticale DIMINUE
    (incline vers le bas) et le vecteur reste UNITAIRE (renormalisé). NB : le
    discriminant est l'éloignement à l'axe (off_axis), pas la profondeur (cf. helper)."""
    from sim.growth.geometrie import _gravitropic_droop
    d = (1.0, 0.0, 0.0)                          # rameau horizontal
    check("droop: gain=0 → inchangé", _gravitropic_droop(d, 0.5, 0.0) == d)
    check("droop: off_axis=0 → inchangé (flèche sur l'axe)",
          _gravitropic_droop(d, 0.0, 1.0) == d)
    nd = _gravitropic_droop(d, 1.0, 0.8)
    check("droop: incline vers le bas (z résultat < z entrée)", nd[2] < d[2] - 1e-9,
          f"nz={nd[2]:.3f}")
    norm = math.sqrt(nd[0] ** 2 + nd[1] ** 2 + nd[2] ** 2)
    check("droop: résultat normalisé (‖nd‖ = 1)", abs(norm - 1.0) < 1e-9, f"|nd|={norm:.6f}")


# --- 8ter. Feuillus étalés migrés (D91 ①) : 5 nouvelles ligneuses procédurales --
#
# Cerisier, charme, hêtre, noyer, chêne passent de l'age_curve tabulée à la
# croissance procédurale en segments (comme le pommier). On valide, en croissance
# libre sur ~520 ticks (an 10, cycle saisonnier réel) : (a) chaque espèce est bien
# migrée ; (b) elle POUSSE (hauteur an 10 >> semis) et reste MONOTONE (la couronne
# ne s'effondre pas, le cap segments ne rabote pas la flèche) ; (c) structure bornée
# (≤ max_segments, jamais éteinte) ; (d) déterminisme (zéro RNG, philo #3). Les
# valeurs de calibrage précises sont des placeholders → F5 (T4) : on teste l'ALLURE
# (ordre de grandeur, montée saine), pas des seuils fins. HORS golden (aucune de ces
# espèces n'est dans le smoke).

_FEUILLUS_D91 = [CherryTree, HornbeamTree, BeechTree, WalnutTree, OakTree]


def test_feuillus_d91_migres():
    for cls in _FEUILLUS_D91:
        check(f"{cls.name}: migré (procedural_growth)", cls.procedural_growth)
        p, hs, lens = _grow_tree(cls)
        check(f"{cls.name}: a poussé (an 10 >> semis)", hs[-1] > 200.0,
              f"h10={hs[-1]:.1f}")
        check(f"{cls.name}: montée monotone (flèche ne redescend jamais)",
              all(hs[i] >= hs[i-1] - 1e-9 for i in range(1, len(hs))),
              f"h10={hs[-1]:.1f}")
        check(f"{cls.name}: structure bornée (≤ max_segments)",
              max(lens) <= cls.max_segments, f"max={max(lens)} (cap={cls.max_segments})")
        check(f"{cls.name}: jamais éteinte (≥1, run éternel)", min(lens) >= 1,
              f"min={min(lens)}")


def test_feuillus_d91_determinisme():
    for cls in (CherryTree, OakTree):          # échantillon (kickoff : au moins ces 2)
        p1, h1, _ = _grow_tree(cls, 260)
        p2, h2, _ = _grow_tree(cls, 260)
        check(f"{cls.name}: empreinte déterministe (260 ticks)",
              h1 == h2 and p1.segments == p2.segments,
              f"hfin {h1[-1]:.1f} vs {h2[-1]:.1f}")


# --- 8quater. Cas atypiques migrés (D91 ②) : aulne / figuier / sapin ----------
#
# Trois ports PARTICULIERS passent à la croissance procédurale :
#   • Aulne  — `etale` élancé, pionnier HAUT (h10 ~700) : rôle hydro D61 à préserver ;
#   • Figuier — `buissonnant`, BAS & LARGE, mono-collet (dominance modérée) ;
#   • Sapin  — `fleche` conique conifère, ÉTROIT (cr le plus faible), survie hydrique.
# Mêmes contrats d'allure que les feuillus (migré, pousse, monotone, borné, déterministe).
# En plus : (a) l'aulne enrichit toujours le N local (`family_effects` inchangés — la
# migration morphologique ne touche pas le rôle écologique) ; (b) le sapin reste ÉTROIT
# (flèche : couronne ≈ foliage_halfwidth, bien < un feuillu étalé). HORS golden.

_ATYPIQUES_D91 = [Alder, Fig, FirTree]


def test_atypiques_d91_migres():
    for cls in _ATYPIQUES_D91:
        check(f"{cls.name}: migré (procedural_growth)", cls.procedural_growth)
        p, hs, lens = _grow_tree(cls)
        check(f"{cls.name}: a poussé (an 10 >> semis)", hs[-1] > 200.0,
              f"h10={hs[-1]:.1f}")
        check(f"{cls.name}: montée monotone (flèche ne redescend jamais)",
              all(hs[i] >= hs[i-1] - 1e-9 for i in range(1, len(hs))),
              f"h10={hs[-1]:.1f}")
        check(f"{cls.name}: structure bornée (≤ max_segments)",
              max(lens) <= cls.max_segments, f"max={max(lens)} (cap={cls.max_segments})")
        check(f"{cls.name}: jamais éteinte (≥1, run éternel)", min(lens) >= 1,
              f"min={min(lens)}")


def test_atypiques_d91_determinisme():
    for cls in (Alder, FirTree):
        p1, h1, _ = _grow_tree(cls, 260)
        p2, h2, _ = _grow_tree(cls, 260)
        check(f"{cls.name}: empreinte déterministe (260 ticks)",
              h1 == h2 and p1.segments == p2.segments,
              f"hfin {h1[-1]:.1f} vs {h2[-1]:.1f}")


def test_sapin_fleche_etroit():
    """Le sapin garde un port `fleche` conique : couronne ÉTROITE (≈ foliage_halfwidth,
    la flèche n'ajoute quasi pas de spread latéral), nettement plus serrée qu'un feuillu
    étalé de même âge (le chêne). Vérifie que le port conifère émerge du couple
    dominance haute + release long."""
    check("sapin: port fleche déclaré", FirTree.port_archetype == "fleche")
    fir = _grow_tree(FirTree)[0]
    oak = _grow_tree(OakTree)[0]
    cr_fir = FirTree.canopy_radius_at(fir)
    cr_oak = OakTree.canopy_radius_at(oak)
    check("sapin: couronne étroite (< feuillu étalé du même âge)", cr_fir < cr_oak,
          f"sapin cr={cr_fir:.1f} < chêne cr={cr_oak:.1f}")
    # AUTOMNE VISIBLE ② : à l'an 10 le sapin a ses premiers étages, la couronne n'est
    # plus le seul foliage_halfwidth. Le contrat devient la cible de sa fiche (130).
    check("sapin: couronne étroite de sa fiche (~130 à l'an 10)",
          cr_fir <= 150.0, f"cr={cr_fir:.1f}")


def test_aulne_role_hydro_preserve():
    """Migration MORPHOLOGIQUE seulement : le rôle écologique D61 de l'aulne est
    intact. `family_effects` injecte toujours du N en local (fixation Frankia) et la
    tolérance à l'asphyxie hélophyte est conservée — indépendants de la structure."""
    fx = Alder.family_effects
    check("aulne: family_effects conservés (1 effet)", len(fx) == 1, f"n={len(fx)}")
    e = fx[0]
    check("aulne: injecte toujours du N local (fixation Frankia)",
          e["action"] == "inject_field" and e["variable"] == "n" and e["cible"] == "local",
          f"{e['action']}/{e.get('variable')}/{e.get('cible')}")
    check("aulne: tolérance asphyxie hélophyte préservée",
          Alder.asphyxie_tolerance_base == 3.0, f"tol={Alder.asphyxie_tolerance_base}")
