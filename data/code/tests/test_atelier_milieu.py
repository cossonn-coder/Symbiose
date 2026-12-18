"""
SYMBIOSE — tests/test_atelier_milieu.py
Sprint ATELIER BÂTI ② (D153 §4.1) : ce que le bâtiment fait au MILIEU — ombre, mur
chaud, abri du vent, égout du toit, nichoirs à osmies. Uniquement par les champs.

Couvre (kickoff `sprints/joueur/outils/sprint_atelier_batiment/02_effets_milieu.md`) :
  1. Nul sans Atelier : listes vides, champs bit-identiques.
  2. Ombre : le nord du bâtiment plus sombre que le sud ; chantier = demi-ombre.
  3. Mur chaud : albédo bois → lumière-sol au pied d'une façade éclairée ↑.
  4. Abri : le vent tombe sous le vent du bâtiment.
  5. Égout : plus d'eau au pied de l'avant-toit les semaines d'averse.
  6. Nichoirs : habitat de l'osmie ↑ près des bûches, nul sans.
  7. Intégration (vraie boucle, monde full) : bâti → nichoirs + géométrie ; démontage.

Usage (depuis data/code/) :
  python3 -m tests.test_atelier_milieu
"""
import sys

from fields.abri import compute_abri
from fields.ecofields import EcoFields
from fields.light import LightField
from fields.population.nichoirs import avec_nichoirs
from sim import atelier_batiment as AB
from sim import atelier_milieu as AM
from tests.test_atelier_batiment import J, _perches, _site, _srv
from sim.actions.deblocage import marquer_evenement

_results: list[tuple[str, bool]] = []
N = 20                                           # tuile d'essai 20×20 plots (10 m)
BATI = (350.0, 400.0, 650.0, 600.0)              # 300×200 cm au milieu (MONDE = tuile)


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _lum(batis, saison="ete"):
    lf = LightField(N, N)
    lf.compute([], saison, batis=batis)
    return lf


def test_nul_sans_atelier():
    print("\n[1] nul sans Atelier")
    _, gs = _srv()
    check("occulteurs vides", AM.occulteurs(gs) == ())
    check("obstacles vides", AM.obstacles_abri(gs) == ())
    check("égout None", AM.egout(gs, gs["tiles"][0], 0.05) is None)
    a = LightField(N, N); a.compute([], "ete")
    b = _lum(())
    check("lumière bit-identique avec batis=()", a.data == b.data)


def test_ombre_et_mur():
    print("\n[2-3] ombre et mur chaud")
    plein = _lum((BATI + (250.0, 1.0, 0.0),))
    vide = _lum(())
    nord, sud = plein.at_plot(6, 10), plein.at_plot(13, 10)   # 1 plot hors emprise
    check("nord du bâtiment plus sombre que le sud", nord < sud - 0.05,
          f"nord {nord:.3f} / sud {sud:.3f} [n=1 géométrie, été]")
    check("ombre nulle loin du bâtiment", plein.at_plot(0, 0) == vide.at_plot(0, 0))
    demi = _lum((BATI + (250.0, 0.5, 0.0),))
    check("chantier = demi-ombre", nord < demi.at_plot(6, 10) < vide.at_plot(6, 10))
    chaud = _lum((BATI + (250.0, 1.0, AM.ALBEDO_BOIS),))
    # Façade EST : à moitié à l'ombre l'après-midi → le renvoi du matin se voit.
    # (Au sud, sol nu en plein soleil : déjà plafonné à 1 → visible sous un couvert.)
    check("mur chaud : pied de façade est plus clair avec l'albédo bois",
          chaud.at_plot(10, 13) > plein.at_plot(10, 13),
          f"{plein.at_plot(10, 13):.3f} → {chaud.at_plot(10, 13):.3f}")


def test_abri():
    print("\n[4] abri du vent")
    eco = EcoFields(tile_id="A", rows=N, cols=N)
    obs = (((BATI[0] + BATI[2]) / 2, (BATI[1] + BATI[3]) / 2, 250.0, 180.0),)
    compute_abri(eco, [], None, (0.0, 0.0), 0.0, 1.0)            # vent du nord
    temoin = eco.vent.at_plot(14, 10)
    eco._abri_cache = None
    compute_abri(eco, [], None, (0.0, 0.0), 0.0, 1.0, None, obs)
    check("le vent tombe au sud (sous le vent) du bâtiment",
          eco.vent.at_plot(14, 10) < temoin, f"{temoin:.2f} → {eco.vent.at_plot(14, 10):.2f}")


def test_egout():
    print("\n[5] égout du toit")
    at = {"r0": 8, "c0": 7, "orientation": 0, "etat": "bati", "tile": "E"}
    plots, n_toit = AM._gouttiere(at)
    check("gouttière au sud (6 plots, rangée 12)", plots == [(12, c) for c in range(7, 13)])
    check("toit = 24 plots", n_toit == 24)
    a = EcoFields(tile_id="E", rows=N, cols=N)
    b = EcoFields(tile_id="E", rows=N, cols=N)
    a.tick_hydrology("terre", pluie_event=0.02)
    b.tick_hydrology("terre", pluie_event=0.02, apport_plots={(12, 9): 0.08})
    check("plus d'eau au pied de l'égout", b.humidite.at_plot(12, 9) > a.humidite.at_plot(12, 9))
    check("témoin voisin inchangé", b.humidite.at_plot(15, 9) == a.humidite.at_plot(15, 9))


def test_nichoirs():
    print("\n[6] nichoirs à osmies")
    eco = EcoFields(tile_id="N", rows=N, cols=N)

    class _T:                                                   # tuile minimale
        nichoirs = ()
    t = _T()
    fn = avec_nichoirs(lambda e, ti, p: [[0.1] * N for _ in range(N)])
    check("sans nichoir : habitat de base", fn(eco, t, []) == [[0.1] * N for _ in range(N)])
    t.nichoirs = ((500.0, 600.0),)
    g = fn(eco, t, [])
    check("habitat ↑ près des bûches", g[12][10] > 0.1 + 0.3, f"{g[12][10]:.2f}")
    check("habitat inchangé à > 3 m", g[0][0] == 0.1)


def test_integration():
    print("\n[7] intégration : bâti → effets, démontage → plus rien")
    srv, gs = _srv()
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
    _perches(gs)
    t, eco, x, y, _ = _site(gs)
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("pose", ok, msg)
    occ = AM.occulteurs(gs)
    check("chantier : demi-ombre, sans albédo", len(occ) == 1 and occ[0][5:] == (0.5, 0.0))
    check("chantier : pas de brise-vent", AM.obstacles_abri(gs) == ())
    for _ in range(AB.SEMAINES_CHANTIER):
        srv.engine.tick_semaine()
    check("bâti", AB.lire(gs, J)["etat"] == "bati")
    check("nichoirs posés sur la tuile", len(t.nichoirs) == 1, str(t.nichoirs))
    check("bâti : ombre pleine + albédo", AM.occulteurs(gs)[0][5:] == (1.0, AM.ALBEDO_BOIS))
    check("bâti : un brise-vent", len(AM.obstacles_abri(gs)) == 1)
    eg = AM.egout(gs, t, 0.02)
    check("égout les semaines d'averse", eg is not None and len(eg) >= 1, str(eg and len(eg)))
    check("pas d'égout hors averse", AM.egout(gs, t, 0.0) is None)
    AB.demonter_atelier(gs, J)
    check("démontage : nichoirs retirés", t.nichoirs == ())
    check("démontage : plus d'occulteur", AM.occulteurs(gs) == ())


if __name__ == "__main__":
    for fn in (test_nul_sans_atelier, test_ombre_et_mur, test_abri, test_egout,
               test_nichoirs, test_integration):
        fn()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{'=' * 60}\nRÉSULTAT : {ok}/{len(_results)} vérifications passées\n{'=' * 60}")
    sys.exit(0 if ok == len(_results) else 1)
