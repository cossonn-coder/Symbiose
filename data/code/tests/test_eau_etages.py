"""
SYMBIOSE — tests/test_eau_etages.py
L'eau d'une tuile sur trois étages (`fields/sous_sol/eau.py`, sprint trois profondeurs ②).

  1. ÉCHELLE    — mm ↔ 0-3 : aller et retour exacts, bornes au bon endroit ;
  2. BILAN      — ce qui entre = ce qui sort + ce qui reste, à 0,001 mm près par parcelle,
                  sur des années de vraie météo, et rien ne se perd d'une semaine à l'autre ;
  3. ÉGOUTTAGE  — gorgés quatre semaines, le sable s'égoutte d'abord, l'argile en dernier ;
                  une terre sur roche n'est jamais gorgée toute l'année ;
  4. CIEL       — l'averse se décide sur le NOM de l'événement ; toit, égout, paillis ;
  5. NAPPE      — source, rive poussée, marais d'une tuile à source : le dessous est plein,
                  rien n'y descend ; un marais posé sur l'argile, loin de toute source, s'écoule ;
  6. RIVE       — la rivière ne prend que l'eau en trop (DEC-11) ;
  7. HORS TUILE — la terre des allées suit les tuiles, étage par étage ;
  8. OUVERTURE  — un jardin neuf s'ouvre réserve pleine, un banc garde l'eau demandée ;
  9. ARROSAGE   — versée d'un coup, l'eau remplit le haut, puis descend ; rien ne se perd
                  sans être rendu (trois profondeurs ④).

Usage (depuis data/code/) :
  python3 -m tests.test_eau_etages
"""
import sys

import main
from fields import init_eco
from fields.peripherie import COTES, NORD, secteur_neutre
from fields.sous_sol import eau as E
from sim.weather import weather_at

SOLS = ("terre", "argile", "sable", "roche")
N = 6
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _eco(profil, humidite=1.0, nom="E"):
    """Une tuile nue, en plein soleil."""
    eco = init_eco(nom, N, N, humidite=humidite, soil_type=profil[0], profil=profil)
    eco.lumiere.fill(1.0)
    return eco


def _part(eco, r=2, c=2):
    """Part de réserve du haut (1 = pleine)."""
    bornes = E.bornes_haut(eco, r, c)
    return E.en_mm(eco.humidite.data[r][c], *bornes) / bornes[1]


def test_echelle():
    print("\n[1] mm et échelle 0 à 3")
    pire, reperes = 0.0, True
    for sol in SOLS:
        cc, reserve, trous = bornes = E.bornes_haut(_eco((sol, sol, sol)), 2, 2)
        for i in range(1, 31):
            pire = max(pire, abs(E.en_h(E.en_mm(i / 10, *bornes), *bornes) - i / 10))
        reperes &= (E.en_mm(0.1, *bornes) == 0.0
                    and abs(E.en_mm(cc, *bornes) - reserve) < 1e-9
                    and abs(E.en_mm(3.0, *bornes) - reserve - trous) < 1e-9)
    check("aller et retour exacts, de 0,1 à 3", pire < 1e-12, f"pire écart {pire:.1e}")
    check("0,1 = vide, capacité au champ = réserve pleine, 3 = gros pores pleins", reperes)


def test_bilan():
    print("\n[2] bilan, à 0,001 mm près par parcelle")
    vrai, vus = E.semaine_parcelle, []

    def espion(eau, pluie, *reste):
        apres, flux = vrai(eau, pluie, *reste)
        vus.append((eau, pluie, apres, flux))
        return apres, flux

    pire = perdu = 0.0
    semaines = 0
    E.semaine_parcelle = espion
    try:
        for i, profil in enumerate((s, m, f) for s in SOLS for m in SOLS for f in SOLS):
            eco, avant = _eco(profil, humidite=0.3 + (i % 9) * 0.3, nom=f"B{i}"), None
            for semaine in range(1, 105):
                vus.clear()
                eco.tick_hydrology(semaine=(semaine - 1) % 52 + 1,
                                   evenement=weather_at(i, semaine).kind)
                for k, (entree, pluie, sortie, flux) in enumerate(vus):
                    bu, _, sorti, deborde, amene = flux      # `descendu` reste dans la terre
                    pire = max(pire, abs(sum(entree) + pluie + amene
                                         - bu - sorti - deborde - sum(sortie)))
                    if avant:
                        perdu = max(perdu, max(abs(x - y) for x, y in zip(entree, avant[k])))
                avant = [v[2] for v in vus]
                semaines += 1
    finally:
        E.semaine_parcelle = vrai
    check("entrée = sortie + reste", pire < 1e-3,
          f"pire écart {pire:.1e} mm [n={semaines * N * N} semaines de parcelle, 64 profils]")
    check("l'eau rangée une semaine se retrouve la suivante", perdu < 1e-3, f"{perdu:.1e} mm")


def _semaines_pour_s_egoutter(sol):
    """Quatre semaines gorgé jusqu'en haut, puis le sec : semaines pour rendre 90 % de
    l'eau en trop. En hiver, où l'air ne boit presque rien : c'est la descente qu'on juge."""
    eco = _eco((sol, sol, sol))
    for semaine in range(37, 41):
        eco.humidite.fill(3.0)
        eco.tick_hydrology(semaine=semaine, evenement="Pluie prolongée")
    eco.humidite.fill(3.0)
    for n in range(1, 40):
        eco.tick_hydrology(semaine=40 + n, evenement="Sécheresse")
        if _part(eco) < 1.0 + 0.1 * E.TROUS[sol]:
            return n
    return 99


def test_egouttage():
    print("\n[3] égouttage")
    n = {sol: _semaines_pour_s_egoutter(sol) for sol in ("sable", "terre", "argile")}
    check("gorgés quatre semaines : sable, puis terre, puis argile",
          n["sable"] <= n["terre"] <= n["argile"] and n["argile"] >= n["sable"] + 1,
          f"semaines pour rendre l'eau en trop : {n}")
    pire = 0
    for graine in (42, 7, 2026):
        eco, gorgee = _eco(("terre", "terre", "roche")), []
        for semaine in range(1, 157):
            eco.tick_hydrology(semaine=(semaine - 1) % 52 + 1,
                               evenement=weather_at(graine, semaine).kind)
            gorgee.append(_part(eco) > 1.2)
        pire = max(pire, *(sum(gorgee[a:a + 52]) for a in (0, 52, 104)))
    check("terre sur roche, sol nu : jamais gorgée toute l'année", pire < 26,
          f"{pire} semaines sur 52 au pire [3 ans, graines 42, 7, 2026]")


def test_ciel():
    print("\n[4] ciel, toit, égout, paillis")

    def apres(evenement="Beau temps", pose=lambda eco: None, **kw):
        eco = _eco(("terre",) * 3, humidite=1.6)
        pose(eco)
        eco.tick_hydrology(semaine=14, evenement=evenement, **kw)
        return eco.humidite.data[2][2]

    calme, averse = apres(), apres("Pluie prolongée")
    check("pluie prolongée, orage et neige arrosent pareil",
          averse > calme and averse == apres("Orage") == apres("Neige"),
          f"{calme:.3f} contre {averse:.3f}")
    check("tempête et grêle : la pluie d'une semaine ordinaire",
          calme == apres("Tempête") == apres("Grêle"))
    check("sécheresse : aucune pluie, comme sous un toit un jour d'averse",
          apres("Sécheresse") == apres("Orage", plots_secs={(2, 2)}) < calme)
    check("l'égout d'un toit s'ajoute", apres(apport_plots={(2, 2): 0.08}) > calme)

    def pailler(nature):
        return lambda eco: eco.poser_mulch(2, 2, nature, 1.0)
    check("un paillis garde l'eau, la paille mieux que le BRF",
          apres(pose=pailler("paille")) > apres(pose=pailler("brf")) > calme)
    check("un sol couvert garde l'eau",
          apres(pose=lambda eco: eco.couverture_sol.fill(1.0)) > calme)
    check("un sol à l'ombre garde l'eau",
          apres(pose=lambda eco: eco.lumiere.fill(0.2)) > calme)


def _riviere(ligne_eau):
    ceinture = [secteur_neutre(k) for k in COTES]
    ceinture[NORD].update(type="riviere", ligne_eau=ligne_eau)
    return ceinture


def test_nappe():
    print("\n[5] nappe : le dessous est plein")
    eco = _eco(("terre", "sable", "sable"))
    eco.sources = [(2, 2, 0.1)]
    eco.marais_etat[4][4] = True
    eco.tick_berge(_riviere(40.0))
    poussees = set(eco.nappe_berge)
    eco.tick_hydrology(semaine=14)
    m1, m2 = E.etages_dessous(eco.profil)[2:4]
    pleines = {(r, c) for r in range(N) for c in range(N)
               if (eco.mm_milieu[r][c], eco.mm_fond[r][c]) == (m1, m2)}
    check("source, rive poussée et marais d'une tuile à source, elles seules",
          poussees and pleines == poussees | {(2, 2), (4, 4)}, f"{len(pleines)} parcelles")
    check("rien n'y descend", all(eco.drainage_last.data[r][c] == 0.0 for r, c in pleines))
    sans = _eco(("argile",) * 3)
    sans.marais_etat[4][4] = True
    sans.humidite.fill(3.0)
    sans.tick_hydrology(semaine=43)               # l'hiver : l'air ne boit pas l'excès
    check("sans source, un marais a une terre ordinaire dessous : elle s'écoule comme l'autre",
          sans.mm_milieu[4][4] < E.etages_dessous(sans.profil)[2]
          and sans.drainage_last.data[4][4] > 0.0)
    eco.tick_berge(None)
    check("la rive se tait : la nappe est oubliée", not eco.nappe_berge)


def test_rive():
    print("\n[6] la rivière ne prend que l'eau en trop")
    eco = _eco(("terre",) * 3)
    cc = E.capacite_champ(eco, 0, 2)
    eco.humidite.fill(cc - 0.5)
    eco.tick_berge(_riviere(-80.0))
    check("sous la réserve pleine, elle ne prend rien", eco.humidite.data[0][2] == cc - 0.5)
    eco.humidite.fill(3.0)
    for _ in range(100):
        eco.tick_berge(_riviere(-80.0))
    check("au-dessus, elle tire jusqu'à la réserve pleine, pas plus bas",
          abs(eco.humidite.data[0][2] - cc) < 1e-9 and not eco.nappe_berge,
          f"{eco.humidite.data[0][2]:.3f} pour {cc:.3f}")


def test_hors_tuile():
    print("\n[7] terre hors tuile")
    pleine = E.eau_hors_tuile((1.0, 1.0, 1.0), 1.0)
    check("tuiles pleines : 28, 56 et 196 mm",
          abs(pleine["eau"] - 1.9) < 1e-9 and abs(pleine["mm_milieu"] - 56.0) < 1e-9
          and abs(pleine["mm_fond"] - 196.0) < 1e-9, f"{pleine}")
    seche = E.eau_hors_tuile((1.0, 1.0, 1.0), 0.6)
    check("dessous, l'écart avec les tuiles est moitié moindre",
          abs(seche["mm_milieu"] / 56.0 - 0.8) < 1e-9
          and abs(E.en_mm(seche["eau"], 1.9, 28.0, 16.8) / 28.0 - 0.6) < 1e-9)
    noyee = E.eau_hors_tuile((1.6, 1.6, 1.6), 1.3)
    check("jamais plus que les gros pores pleins",
          noyee["eau"] == 3.0 and abs(noyee["mm_fond"] - 1.6 * 196.0) < 1e-9)
    a, b = _eco(("terre", "argile", "roche"), 0.7), _eco(("sable",) * 3, 2.1, nom="F")
    check("l'ordre des tuiles ne décide rien",
          E.parts_moyennes([a, b]) == E.parts_moyennes([b, a]))


def test_ouverture():
    print("\n[8] ouverture d'un jardin")
    _, ecos, _, _ = main.build_world_full(graine=42)
    parts = [_part(eco, r, c) for eco in ecos.values() if not eco.sources
             for r in range(eco.rows) for c in range(eco.cols)]
    check("réserve pleine partout, hors tuile de la mare",
          max(abs(p - 1.0) for p in parts) < 1e-9, f"{len(parts)} parcelles")
    mare = next(eco for eco in ecos.values() if eco.sources)
    hors = [_part(mare, r, c) for r in range(mare.rows) for c in range(mare.cols)
            if not mare.marais_etat[r][c]]
    check("tuile de la mare : pas plus que la réserve pleine hors du marais",
          max(hors) <= 1.0 + 1e-9 and min(hors) > 0.0, f"{min(hors):.2f} à {max(hors):.2f}")
    _, bancs, _, _ = main.build_world_full(graine=None)
    check("sans graine (banc) : l'eau demandée reste",
          any(abs(_part(eco) - 1.0) > 0.05 for eco in bancs.values()))


def _colonne(eco, r=2, c=2):
    """(haut, milieu, fond, lame) d'une parcelle, en mm."""
    cc, _, trous = bornes = E.bornes_haut(eco, r, c)
    return (E.en_mm(eco.humidite.data[r][c], *bornes), eco.mm_milieu[r][c],
            eco.mm_fond[r][c], eco.eau_surface.data[r][c] / (E.HUM_CAP - cc) * trous)


def test_verser():
    print("\n[9] l'eau versée d'un coup")
    pire = 0.0
    for sol in SOLS:                             # du goutte-à-goutte à la tonne renversée
        for depart in (0.1, 1.0, 2.9):
            for mm in (3.0, 40.0, 150.0, 800.0):
                eco = _eco((sol, "terre", "argile"), depart)
                avant = sum(_colonne(eco))
                file = E.verser(eco, 2, 2, mm)
                pire = max(pire, abs(sum(_colonne(eco)) + file - avant - mm))
    check("bilan exact, toutes terres et toutes doses", pire < 1e-9, f"pire écart {pire:.1e} mm")

    for sol in SOLS[:3]:
        eco = _eco((sol,) * 3, 0.1)
        eco.mm_milieu[2][2] = 0.0
        E.verser(eco, 2, 2, E.DOSE_MM)
        haut, milieu, _, lame = _colonne(eco)
        reserve = E.bornes_haut(eco, 2, 2)[1]
        check(f"{sol} sec : un arrosoir remplit le haut, sans plus, et le reste descend",
              abs(haut - reserve) < 1e-9 and abs(milieu - (E.DOSE_MM - reserve)) < 1e-9
              and lame == 0.0, f"haut {haut:.1f} mm, milieu {milieu:.1f} mm")
    eco = _eco(("terre",) * 3, 0.1)
    E.verser(eco, 2, 2, 5.0)
    check("une petite dose ne mouille que le haut",
          abs(_colonne(eco)[0] - 5.0) < 1e-9 and _colonne(eco)[1] == E.etages_dessous(eco.profil)[0])
    eco = _eco(("terre",) * 3)
    k1, k2, m1, m2 = E.etages_dessous(eco.profil)[:4]
    eco.mm_milieu[2][2], eco.mm_fond[2][2] = m1, m2
    E.verser(eco, 2, 2, E.DOSE_MM)
    haut, _, _, lame = _colonne(eco)
    _, reserve, trous = E.bornes_haut(eco, 2, 2)
    check("dessous plein : l'eau reste dans les gros pores du haut, puis fait une flaque",
          abs(haut - reserve - trous) < 1e-9 and lame > 0.0, f"lame {lame:.1f} mm")
    check("une autre parcelle ne bouge pas", eco.mm_milieu[0][0] == k1 and eco.mm_fond[0][0] == k2
          and eco.humidite.data[0][0] == 1.0)


def lancer():
    test_echelle()
    test_bilan()
    test_egouttage()
    test_ciel()
    test_nappe()
    test_rive()
    test_hors_tuile()
    test_ouverture()
    test_verser()
    ok = sum(1 for _, c in _results if c)
    print(f"\n[test_eau_etages] {ok}/{len(_results)} OK")
    if ok != len(_results):
        print("ÉCHECS : " + ", ".join(n for n, c in _results if not c))
        sys.exit(1)
    print("[test_eau_etages] PASS")


if __name__ == "__main__":
    lancer()
