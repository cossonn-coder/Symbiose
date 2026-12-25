"""
SYMBIOSE — tests/test_racines_donnent.py
TOUT SUIT LES MÊMES RACINES (sprint sous-sol commun ③) : ce que les racines donnent à la
terre, ce qu'elles y ressentent et qui les ronge passe aussi sous l'allée.
Conception : `docs/champs/sol/conception_sous_sol_commun.md`, point 5.

  A. En face   : une fixatrice et des exsudats enrichissent la parcelle d'en face.
  B. Dose      : le total donné ne change pas, seule sa place ; perdu sous l'allée.
  C. Présence  : pivot, signature, terre lassée, campagnol voient la plante d'en face.
  D. Ressenti  : allélopathie, parasite, Qi, chlorose lisent la terre d'en face.
  E. Ordre     : une année, tuiles à l'envers : même jardin, au bit près.
  F. Attente   : un effet de floraison ne touche la terre qu'après toutes les tuiles.
  G. Hors tick : champignons et voix connaissent les racines d'en face.

Lancement (depuis data/code/) :  python3 -m tests.test_racines_donnent
"""
import sys
from math import fsum

import tests.test_sous_sol as base
from fields.ecofields.allelopathie import allelopathie_sentie
from fields.ecofields.autotoxicite import emetteurs_par_plot, espece_emettrice
from fields.ecofields.nutriments import equilibre_roche
from fields.ecofields.sol import signature_microbiome
from fields.ecofields.structure import racine_pivot
from fields.peripherie import NORD
from fields.population.resources import _racine_grid, appetence_racinaire
from fields.sous_sol import (Depots, figer, jardin_du_monde, racines_de, relever,
                             sous_sol_du_monde)
from fields.sous_sol.cellules import TERRE_HORS_TUILE
from plants import Bean, Clover, Comfrey, Sunflower, Tomato, WalnutTree
from plants.species.adventices import MedicagoLupulina
from sim import voix_etres as VE
from sim.champignon_role import racines_du_jardin, racines_par_plot
from sim.effects import resolve_plant_turn
from sim.effects.resolution import resolve
from sim.engine.racines import pression_parasite
from sim.semiologie import ph_racines
from sim.vigueur_plante import qi_local
from tests.test_sous_sol import _monde, _pommier, check

# Deux tuiles 6×6 : collées (la racine passe directement) ou séparées d'une allée de 50 cm.
COLLEES, ALLEE = [(0, 0), (300, 0)], [(0, 0), (350, 0)]


def _eco(eng, i):
    return eng._eco(eng.tiles[i])


def test_en_face():
    print("\n[A] en face")
    gains = {}
    for plante in (False, True):
        eng, _ = _monde(COLLEES, [(0, Bean, 3, 5)] if plante else [])
        avant = _eco(eng, 1).n.at_plot(3, 0)
        journaux = [[], []]
        eng._effets_hebdo(journaux)
        gains[plante] = _eco(eng, 1).n.at_plot(3, 0) - avant
    check("un haricot au bord enrichit la parcelle d'en face",
          gains[False] == 0.0 and gains[True] > 0.0, f"N +{gains[True]:.5f}")
    check("la ligne de journal va à la tuile qui reçoit", bool(journaux[1])
          and all(l.startswith("  ~ ") for l in journaux[1]), f"{journaux[1]}")

    for nom, origines in (("collée", COLLEES), ("au-delà de l'allée", ALLEE)):
        eng, _ = _monde(origines)
        p = _pommier(eng, 0, 3, 5)
        p.part_racinaire = 0.3
        avant = _eco(eng, 1).microbiome.at_plot(3, 0)
        eng._exsuder([[], []])
        check(f"les sucres d'un pommier nourrissent la vie du sol, tuile {nom}",
              _eco(eng, 1).microbiome.at_plot(3, 0) > avant)


def test_dose():
    print("\n[B] dose")
    eng, (p,) = _monde(COLLEES, [(0, Bean, 3, 5)])
    effet = next(e for e in p.plant_class.get_all_effects(p.plant_class, p.current_stage)
                 if e.get("variable") == "n")
    libre = {k: v for k, v in effet.items() if k != "sature_a"}
    au_bord = resolve(libre, p, eng.tiles[0], eng.game_state, "weekly")
    seul, (q,) = _monde([(0, 0)], [(0, Bean, 3, 3)])
    q.genes = p.genes
    au_centre = resolve(libre, q, seul.tiles[0], seul.game_state, "weekly")
    check("au bord ou au centre : même azote en tout",
          abs(fsum(m.amount for m in au_bord) - fsum(m.amount for m in au_centre)) < 1e-12,
          f"{fsum(m.amount for m in au_bord):.5f}")
    pied = next(m for m in au_centre if (m.row, m.col) == (3, 3))
    check("la parcelle du pied reçoit le plus",
          all(m.amount < pied.amount for m in au_centre if m is not pied))

    # Sous l'allée : N gardé, allélopathie perdue (aucun champ pour la recevoir).
    eng, (t, h) = _monde(ALLEE, [(0, Sunflower, 3, 5), (0, Bean, 1, 5)])
    sol = sous_sol_du_monde(eng.game_state)
    sous_allee = fsum(w for n, w in racines_de(t, _eco(eng, 0)) if n >= len(sol.lieux))
    racines_de(h, _eco(eng, 0))                          # crée ses cellules hors tuile
    avant_n = {(x["ligne"], x["colonne"]): x["n"] for x in sol.hors}
    lot = [m for m in resolve_plant_turn(t, eng.tiles[0], eng.game_state, "weekly")[0]
           if m.variable == "allelopathie"]
    entier = t.plant_class.allelopathie_emission
    check("l'allélopathie sous l'allée est perdue, le reste entier",
          0.0 < sous_allee < 1.0 and all(m.tile_id == "T0" for m in lot)
          and abs(fsum(m.amount for m in lot) / entier - (1.0 - sous_allee)) < 1e-9,
          f"{sous_allee:.0%} perdus")
    eng._ecrire_apports(resolve_plant_turn(h, eng.tiles[0], eng.game_state, "weekly")[0],
                        [[], []])
    check("l'azote sous l'allée y reste",
          any(x["n"] > avant_n[(x["ligne"], x["colonne"])] for x in sol.hors))

    # Une écriture par cellule : la butée ne dépend pas de l'ordre des dépôts.
    fins = []
    for ordre in (1, -1):
        eng, _ = _monde([(0, 0)])
        eco = _eco(eng, 0)
        eco.n.data[2][2] = 2.9
        d = Depots(sous_sol_du_monde(eng.game_state))
        for q in [0.3, -0.2, 0.1][::ordre]:
            d.ajouter(eco.sous_sol.parcelle(2, 2), "n", q)
        d.ecrire()
        fins.append(eco.n.at_plot(2, 2))
    check("butée : l'ordre des dépôts ne décide rien", fins[0] == fins[1] == 3.0)


def test_presence():
    print("\n[C] présence")
    eng, (m, t) = _monde(COLLEES, [(0, MedicagoLupulina, 3, 5), (0, Sunflower, 1, 5)])
    figer(eng.game_state, racine_pivot, signature_microbiome, espece_emettrice,
          appetence_racinaire)
    ecos = [_eco(eng, 0), _eco(eng, 1)]
    en_face = ecos[1].sous_sol.parcelle(3, 0)
    releves = ecos[1].sous_sol.sous_sol.releves
    check("un pivot décompacte aussi la parcelle d'en face", en_face in releves[racine_pivot])
    check("la terre d'en face garde l'espèce qui la lasse",
          emetteurs_par_plot(ecos[1], [])[(1, 0)] is Sunflower)
    grille = _racine_grid(ecos[1], eng.tiles[1], [])
    check("le campagnol d'en face trouve ces racines", grille[3][0] > 0.0)
    check("rien au-delà des racines", grille[3][3] == 0.0)
    figer(eng.game_state)
    check("hors du tick, plus rien de figé : une tuile seule ne voit que ses plantes",
          emetteurs_par_plot(ecos[1], []) == {})

    releve = relever([(ecos[0], [m])], racine_pivot)
    densites = [d for vus in releve.values() for _, d in vus]
    check("densité : 1 en moyenne, plus au pied",
          abs(fsum(densites) / len(densites) - 1.0) < 1e-12
          and max(densites) == releve[ecos[0].sous_sol.parcelle(3, 5)][0][1])
    m.reserves = 0.0
    check("une plante morte ne compte plus", relever([(ecos[0], [m])], racine_pivot) == {})


def test_ressenti():
    print("\n[D] ressenti")
    lectures = {
        "allélopathie": ("allelopathie", 1.0, allelopathie_sentie),
        "parasite": ("parasite", 0.8, pression_parasite),
        "pH (chlorose)": ("ph", 8.5, ph_racines),
        "Qi": ("microbiome", 3.0, qi_local),
    }
    for nom, (champ, valeur, lire) in lectures.items():
        eng, _ = _monde(ALLEE)
        p = _pommier(eng, 0, 3, 5)
        p.reserves *= 0.3                       # affaibli : un parasite n'attaque que ceux-là
        avant = lire(p, _eco(eng, 0))
        en_face = _eco(eng, 1)
        if champ in en_face.reseaux:
            en_face.reseaux[champ] = [[valeur] * en_face.cols for _ in range(en_face.rows)]
        else:
            en_face.get_field(champ).fill(valeur)
        apres = lire(p, _eco(eng, 0))
        check(f"{nom} : la terre d'en face compte", apres > avant, f"{avant:.3f} → {apres:.3f}")
    # Hors tuile, pas de 0 fantôme (D195) : un pH uniforme reste ce pH.
    eng, _ = _monde([(0, 0)])
    p = _pommier(eng, 0, 0, 0)
    _eco(eng, 0).ph.fill(6.5)
    check("racines sous l'allée : aucun pH nul dans la moyenne",
          6.0 < ph_racines(p, _eco(eng, 0)) < 7.0, f"{ph_racines(p, _eco(eng, 0)):.2f}")
    eng._prelever([[]], "ete", 14)
    check("ressenti gardé = mesuré juste après le service",
          p.terre_sentie == (allelopathie_sentie(p, _eco(eng, 0)),
                             pression_parasite(p, _eco(eng, 0))))


CHAMPS = ("humidite", "microbiome", "n", "p", "k", "ph", "structure_sol", "mycelium",
          "allelopathie", "autotox", "soil_memory", "om_active", "om_stable")


def _tout(eng):
    """État complet : plantes, champs, faune, terre hors tuile."""
    etat = {t.tile_id: ([(p.name, p.position, p.reserves, p.growth_factor, p.feuillage,
                          p.nutrition_sentie, p.terre_sentie, p.root_herbivory_memory,
                          p.eau_recue, p.phosphore_memoire)
                         for p in t.plants],
                        [eng._eco(t).get_field(nom).data for nom in CHAMPS]
                        + [eng._eco(t).mm_milieu, eng._eco(t).mm_fond, eng._eco(t).mineraux,
                           eng._eco(t).reseaux],
                        {nom: g.data for nom, g in eng._eco(t).populations.items()})
            for t in eng.tiles}
    etat["hors"] = sorted((h["ligne"], h["colonne"], h["eau"], h["mm_milieu"], h["mm_fond"],
                           h["n"], h["p"], h["k"], h["npk_milieu"], h["npk_fond"])
                          for h in eng.game_state["sous_sol"]["hors"])
    return etat


def test_ordre():
    print("\n[E] ordre des tuiles")
    # Fixatrices, allélopathiques et pivots aux bords ; deux tuiles collées, la troisième
    # derrière une allée. Le noyer, vivace, lasse la terre d'une saison à l'autre ; loin du
    # pommier, qui boit toute l'eau à son pied et l'y ferait mourir de soif (trois
    # profondeurs ③ ; avant, il poussait à 50 cm du tronc).
    plantes = [(0, Bean, 3, 5), (0, WalnutTree, 1, 5), (0, MedicagoLupulina, 4, 5),
               (1, Sunflower, 3, 0), (1, Clover, 1, 0), (1, Comfrey, 5, 0),
               (2, Tomato, 0, 3), (2, Bean, 0, 1), (2, MedicagoLupulina, 0, 5)]
    mondes = []
    for envers in (False, True):
        eng, _ = _monde([(0, 0), (300, 0), (0, 350)], plantes, sols=("terre", "argile", "sable"))
        _pommier(eng, 0, 5, 5)
        if envers:
            eng.game_state["tiles"].reverse()
        mondes.append(eng)
    endroit, envers = mondes
    ecart, lassee = None, 0.0
    for semaine in range(1, 53):                # quatre fins de saison : mémoire du sol comprise
        endroit.tick_semaine()
        envers.tick_semaine()
        if _tout(endroit) != _tout(envers):
            ecart = semaine
            break
        lassee = max(lassee, _eco(endroit, 1).autotox.at_plot(1, 0))
    check("une année, tuiles à l'envers : même jardin, au bit près", ecart is None,
          "" if ecart is None else f"premier écart semaine {ecart}")
    check("… et le noyer y a lassé la terre d'en face", lassee > 0.0, f"{lassee:.3f}")


def test_attente():
    print("\n[F] attente")
    # Aucune espèce n'a aujourd'hui d'effet « local » de floraison : on en pose un.
    eng, (p,) = _monde(COLLEES, [(0, Bean, 3, 5)])
    en_face = _eco(eng, 1)
    effet = {"type": "floraison", "action": "inject_field", "variable": "n",
             "amount": 0.5, "cible": "local"}
    p.plant_class = type("BeanFleuri", (Bean,), {
        "get_all_effects": staticmethod(lambda cls, stade: [effet])})
    avant = en_face.n.at_plot(3, 0)
    apports, _ = resolve_plant_turn(p, eng.tiles[0], eng.game_state, "floraison")
    vers = [m for m in apports if m.tile_id == "T1"]
    check("l'apport vise la voisine et n'est pas encore écrit",
          bool(vers) and en_face.n.at_plot(3, 0) == avant, f"{vers}")
    eng._ecrire_apports(apports, [[], []])
    check("il l'est quand le tick le décide", en_face.n.at_plot(3, 0) > avant)


def test_hors_tick():
    print("\n[G] hors du tick")
    eng, (h, t) = _monde(COLLEES, [(0, Sunflower, 3, 5), (1, Tomato, 3, 0)])
    racines = racines_du_jardin(eng.game_state)
    check("un champignon d'en face trouve ses racines d'hôte",
          Sunflower.name in racines["T1"].get((3, 0), ()))
    seule, (s,) = _monde([(0, 0)], [(0, Sunflower, 3, 3)])
    check("tuile seule : mêmes labels que l'ancienne lecture",
          racines_du_jardin(seule.game_state)["T0"] == racines_par_plot([s]))
    ctx = VE.contexte_tuile(eng.tiles[1], VE.racines_voisines(jardin_du_monde(eng.game_state)))
    check("la voix connaît le rival d'en face",
          VE._concurrents(t, _eco(eng, 1), ctx["par_cellule"]) == [h])


    # Un banc pose sa ceinture après le moteur : une voix lue avant la première semaine
    # crée des cellules, qui doivent naître en terre de forêt.
    eng, _ = _monde([(0, 0)])
    _pommier(eng, 0, 0, 3)
    eng.game_state["ceinture"] = [{"cote": NORD, "type": "foret"}]
    VE.racines_voisines(jardin_du_monde(eng.game_state))
    au_nord = [h["n"] for h in eng.game_state["sous_sol"]["hors"] if h["cote"] == NORD]
    attendu = equilibre_roche("terre")[0] * TERRE_HORS_TUILE["foret"][1]
    check("ceinture posée après le moteur : la terre du bord est la sienne",
          bool(au_nord) and all(n == attendu for n in au_nord), f"{len(au_nord)} cellules")


def main() -> int:
    print("=== test_racines_donnent ===")
    for test in (test_en_face, test_dose, test_presence, test_ressenti, test_ordre,
                 test_attente, test_hors_tick):
        test()
    rates = [n for n, ok in base._results if not ok]
    print(f"\n=== test_racines_donnent : {len(base._results) - len(rates)}/"
          f"{len(base._results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
