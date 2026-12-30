"""
SYMBIOSE — tests/test_vitesse_semaine.py
Une semaine calculée plus vite (relève des vivaces ⑦, EX-2) rend le MÊME jardin. Une mémoire par
essai, chacune comparée à un calcul refait de zéro, au bit près :
  1. OMBRES     — ombres gardées d'une semaine à l'autre : plante qui pousse, taillée, repiquée,
     arrachée, semée, saison, maison, bâtiment, et longue suite de jardins (listes compactées) ;
  2. GRAINES    — poids des graines du sol vieillis au dépôt suivant, et non chaque semaine ;
  3. TIRAGES    — place des bêtes : une autre partie, une autre bête, une autre tuile ;
  4. COULEURS   — goût d'un butineur pour une fleur : la fleur ou le butineur change ;
  5. FLEURS     — lues une fois par tuile et par passe : une passe plus tard, relues ;
  6. VOISINS    — ceux de la dernière plante : une autre plante, une voisine qui meurt ;
  7. EAU        — la carte d'une tuile égale `part_reserve`, parcelle par parcelle ;
  8. JOURNAL    — lu une fois pour le carnet et la maîtrise : une ligne de plus, il est relu ;
  9. BORD       — le test d'ombre écrit en ligne répond comme `_point_in_capsule`.

Lancement (depuis data/code/) :
  python3 -m tests.test_vitesse_semaine
"""
import math
import sys

from fields.light import LightField, _dans_capsule, _point_in_capsule
from fields.noise import _hash_noise
from fields.population.perception import _tirages
from fields.population.registry import (_fleurs_de_la_tuile, build_pollinator_registry, fleur_de,
                                        fleurs_de)
from fields.seedbank import SPECIES_SEED_VIABILITY_LOSS, SeedBank
from fields.sous_sol.eau import part_reserve, parts_du_haut
from plants import PlantInstance
from plants.catalogue import PLANT_CATALOGUE
from plants.couleurs import preference_couleur
from sim.effects.voisinage import IndexVoisinage
from sim.evenements import evenements
from world import House, Tile
from fields import EcoFields

SAISONS = ("hiver", "printemps", "ete", "automne")
GRAINE = 42


def _check(cond, label):
    print(f"[vitesse] {label} : {'OK' if cond else 'ÉCHEC'}")
    assert cond, label


def _u(i: int, j: int = 0) -> float:
    """Un nombre de [0, 1[, toujours le même pour (i, j)."""
    return _hash_noise(GRAINE, i, j, 7)


class _Plante:
    """Une silhouette : ce que la lumière lit d'une plante, et rien d'autre."""
    is_alive, morte = True, False

    def __init__(self, i, cote_cm=600.0):
        self.x_cm, self.y_cm = _u(i, 1) * cote_cm, _u(i, 2) * cote_cm
        self.current_height = 20.0 + 380.0 * _u(i, 3)
        self.rayon, self.densite = 10.0 + 110.0 * _u(i, 4), 0.3 + 0.6 * _u(i, 5)
        self.plant_class = self

    def canopy_radius_at(self, _):
        return self.rayon

    def foliage_density_at(self, _, saison):
        return 0.0 if saison == "hiver" and self.rayon > 90.0 else self.densite


def _meme_lumiere(garde, plantes, saison, **lieu):
    """La lumière gardée de semaine en semaine égale-t-elle celle d'un champ tout neuf ?"""
    neuf = LightField(12, 12)
    garde.compute(plantes, saison, **lieu)
    neuf.compute(plantes, saison, **lieu)
    return garde.data == neuf.data and garde.received == neuf.received


def test_ombres():
    garde, plantes = LightField(12, 12), [_Plante(i) for i in range(30)]
    maison = House()
    x0, y0, x1, y1 = maison.footprint_bounds
    ici = {"house": maison, "tile_origin": (x0 - 650.0, y0 - 650.0)}
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : premier calcul")
    plantes[3].current_height += 40.0
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : une plante pousse")
    plantes[4].current_height *= 0.3
    plantes[4].rayon *= 0.5
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : une plante est taillée")
    plantes[5].x_cm, plantes[5].y_cm = 40.0, 555.0
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : une plante est repiquée")
    place = plantes[5].x_cm, plantes[5].y_cm
    plantes[5].x_cm += 30.0
    plantes[8].current_height += 25.0                # une ombre neuve, née pendant son absence
    ok = _meme_lumiere(garde, plantes, "ete", **ici)
    plantes[5].x_cm, plantes[5].y_cm = place
    _check(ok and _meme_lumiere(garde, plantes, "ete", **ici), "ombres : elle revient à sa place")
    del plantes[6]
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : une plante est arrachée")
    plantes.insert(2, _Plante(99))
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : une plante lève")
    plantes[7].densite = 0.95
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : un feuillage s'épaissit")
    plantes.reverse()
    _check(_meme_lumiere(garde, plantes, "ete", **ici), "ombres : les plantes changent d'ordre")
    batis = ((x0 - 640.0, y0 - 640.0, x0 - 540.0, y0 - 560.0, 250.0, 1.0, 0.3),)
    _check(_meme_lumiere(garde, plantes, "ete", batis=batis, **ici), "ombres : un abri est bâti")
    _check(_meme_lumiere(garde, plantes, "ete"), "ombres : sans maison")
    _check(all(_meme_lumiere(garde, plantes, s, **ici) for s in SAISONS * 2),
           "ombres : les saisons passent")
    ok = compacte = True
    for semaine in range(60):                       # tout pousse, les vieux points s'entassent
        for p in plantes:
            p.current_height += 1.0
        avant = len(garde._fixe[2].points)
        ok &= _meme_lumiere(garde, plantes, "ete", **ici)
        compacte &= len(garde._fixe[2].points) <= 65 * len(plantes)
        compacte &= semaine < 20 or avant > 0
    _check(ok, "ombres : soixante semaines de pousse")
    _check(compacte, "ombres : les points des plantes disparues sont jetés")


def test_graines():
    """Contre la règle d'avant : chaque semaine, chaque poids est multiplié par la perte."""
    banque, vieux = SeedBank(1, 1), SeedBank(1, 1)
    espece = PLANT_CATALOGUE[sorted(PLANT_CATALOGUE)[0]]

    def semaine_d_avant():
        for rec in vieux.species[0][0].values():
            dorm, perte = rec["genes"].get("dormance_graine"), SPECIES_SEED_VIABILITY_LOSS
            if dorm is not None and dorm.mean != 1.0:
                perte = 1.0 - (1.0 - SPECIES_SEED_VIABILITY_LOSS) / dorm.mean
            rec["density"] *= perte
            for stat in (*rec["genes"].values(), *rec["expression"].values(), rec["F"]):
                stat.weight *= perte

    def etat(b):
        rec = b.species[0][0][espece]
        return (rec["density"], [(g, s.mean, s.var) for g, s in rec["genes"].items()],
                [(g, s.mean, s.var) for g, s in rec["expression"].items()],
                rec["F"].mean, rec["F"].var)

    def poids(b):
        rec = b.species[0][0][espece]
        return [s.weight for s in (*rec["genes"].values(), *rec["expression"].values(), rec["F"])]

    ok, depots = True, {0, 1, 9, 10, 37, 90}
    for i in range(120):
        if i in depots:
            genes = {"dormance_graine": 0.8 + _u(i, 1), "hauteur": 0.9 + 0.2 * _u(i, 2)}
            for b in (banque, vieux):
                b.add_species(0, 0, espece, 0.2 + _u(i), genes, {"hauteur": 1.1}, 0.1 * _u(i, 3))
            ok &= poids(banque) == poids(vieux)
        banque.tick_species_aging()
        semaine_d_avant()
        ok &= etat(banque) == etat(vieux)
    _check(ok, "graines : 120 semaines et six dépôts, comme chaque semaine")
    for b in (banque, vieux):
        b.seed_founder_pool(0, 0, espece, 0.1, 0.5)
    _check(etat(banque) == etat(vieux) and poids(banque) == poids(vieux),
           "graines : un pool fondateur posé sur un vieux")


def test_tirages():
    cas = [(42, 5, 12, 12), (7, 5, 12, 12), (42, 6, 12, 12), (42, 5, 3, 9), (42, 5, 12, 12)]
    _check(all(_tirages(*k) == [[_hash_noise(k[0], k[1], r, c) for c in range(k[3])]
                                for r in range(k[2])] for k in cas),
           "tirages : partie, bête et tuile entrent dans la clé")


def test_couleurs():
    direct = preference_couleur.__wrapped__
    axes = [None, *{cls.axe_couleur for cls in PLANT_CATALOGUE.values()}]
    gouts = {spec.pref_couleur for spec in build_pollinator_registry()} | {None}
    _check(all(preference_couleur(a, x / 10.0, g) == direct(a, x / 10.0, g)
               for _ in range(2) for a in axes for x in range(-10, 21) for g in gouts),
           f"couleurs : {len(axes)} fleurs, {len(gouts)} goûts")


def test_fleurs():
    tuile, eco = Tile("T0", 4, 4), EcoFields("terre", 4, 4)
    especes = [cls for _, cls in sorted(PLANT_CATALOGUE.items()) if cls.nectar > 0.0][:3]
    tuile.plants += [PlantInstance(cls, (1, 1), x_cm=80.0, y_cm=80.0) for cls in especes]
    for p in tuile.plants:
        p.floraison = 0.7
    a, b, c = tuile.plants
    lues = lambda: _fleurs_de_la_tuile(eco, tuile, tuile.plants)
    _check(len(lues()) == 3 and [f[0] for _, f in lues()] == [0.7] * 3, "fleurs : trois ouvertes")
    eco.lectures_faune = {}                          # une passe s'ouvre…
    _check(lues() is lues() and lues() == [(p.foliar_plots, f) for p, f in fleurs_de(tuile.plants)], "fleurs : une lecture par passe")
    eco.lectures_faune = None                        # … et se ferme : le joueur taille, une meurt
    a.floraison, b.vitalite, c.genes = 0.0, 0.0, {**c.genes, "nectar": 1.5}
    _check(lues() == [(c.foliar_plots, fleur_de(c))] and lues()[0][1][2] == especes[2].nectar * 1.5,
           "fleurs : fanée, morte ou changée, la passe d'après le voit")


def test_voisins():
    tuile = Tile("T0", 6, 6)
    espece = PLANT_CATALOGUE[sorted(PLANT_CATALOGUE)[0]]
    for i in range(12):
        tuile.plants.append(PlantInstance(espece, (1 + i % 2, 1), x_cm=60.0 + 40.0 * _u(i, 1),
                                          y_cm=60.0 + 40.0 * _u(i, 2)))
    index, (a, b) = IndexVoisinage(tuile), tuile.plants[:2]
    direct = lambda p: IndexVoisinage(tuile).voisins(p)
    _check(all(index.voisins(p) == direct(p) for p in (a, a, b, a, *tuile.plants)),
           "voisins : chaque plante a les siens")
    index.voisins(a)
    b.vitalite = 0.0
    _check(b in index.voisins(a) and not b.is_alive,
           "voisins : une morte reste rendue, c'est à qui demande de l'écarter")


def test_eau():
    ok = True
    for sol in ("terre", "argile", "sable"):
        eco = EcoFields(sol, 5, 6)
        for r in range(5):
            for c in range(6):
                k = 10 * r + c
                eco.humidite.data[r][c] = 3.0 * _u(k, 1) if k else 0.0
                eco.om_stable.data[r][c] = 8.0 * _u(k, 2)
                eco.epaisseur_sol.data[r][c] = 40.0 * _u(k, 3)
        ok &= parts_du_haut(eco) == [[part_reserve(eco, r, c) for c in range(6)]
                                     for r in range(5)]
    _check(ok, "eau : la carte égale la parcelle")


def test_journal():
    log = ["[T0]", "  🐛 ravageurs"]
    premier = evenements(log)
    _check([(e.kind, e.tile_id) for e in premier] == [("ravageur", "T0")], "journal : une bête lue")
    premier.clear()                                   # qui le reçoit peut le vider ou le trier
    _check(len(evenements(log)) == 1, "journal : chaque lecteur a sa liste")
    log += ["[T1]", "  🐛 ravageurs"]                  # la même liste, allongée hors tick
    _check([e.tile_id for e in evenements(log)] == ["T0", "T1"], "journal : allongé, il est relu")
    log.clear()
    _check(evenements(log) == [], "journal : vidé, il est vide")


def test_bord():
    ok = 0
    for i in range(400):
        x, y, a = 300.0 * _u(i, 1), 300.0 * _u(i, 2), 2.0 * math.pi * _u(i, 3)
        longueur, rayon = 500.0 * _u(i, 4) * (i % 5 > 0), 5.0 + 95.0 * _u(i, 5)
        dx, dy = math.cos(a), math.sin(a)
        points = [(0.0, j, 600.0 * _u(i, 10 + j) - 100.0, 600.0 * _u(i, 60 + j) - 100.0)
                  for j in range(40)]
        points += [(0.0, 40 + j, x + rayon * math.cos(j), y + rayon * math.sin(j))
                   for j in range(20)]              # pile sur le bord
        ok += _dans_capsule(points, x, y, dx, dy, longueur, rayon) == [
            p for p in points if _point_in_capsule(p[2], p[3], x, y, dx, dy, longueur, rayon)]
    _check(ok == 400, "bord : 400 ombres, 60 points chacune, dont 20 sur le bord")


if __name__ == "__main__":
    for essai in (test_ombres, test_graines, test_tirages, test_couleurs, test_fleurs, test_voisins, test_eau,
                  test_journal, test_bord):
        essai()
    print("[vitesse] TOUS LES TESTS PASSENT")
    sys.exit(0)
