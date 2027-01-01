"""
SYMBIOSE — test_auxiliaires.py
Scénario de STRESS CHRONIQUE pour isoler l'effet des plantes attire-auxiliaires
(achillée / phacélie) sur la régulation des ravageurs (M6).

Deux tuiles jumelles, sol sableux pauvre + microbiome bas, MONOCULTURE de tomates
maintenue (faible biodiversité → ravageurs actifs). Seule différence :
  - tuile AUX   : 4 attire-auxiliaires (posent la rondelle `auxiliaire`)
  - tuile TÉMOIN: aucune

Le stress est maintenu : chaque année, au 1ᵉʳ juin, les plots de monoculture vidés
(plantes mortes/parties) sont RE-semés en tomates, et la succession spontanée est
coupée sur les deux tuiles. On compte le feuillage mangé par les ravageurs.

Hypothèse : une tomate perd moins de feuilles sur la tuile AUX que sur la TÉMOIN.

ATTENTE REFAITE au sprint OUTILS, LES PREUVES ③ (2027-01-01). Ce fichier imprimait et ne
vérifiait rien, et son compteur était mort : il enveloppait `herbivory_pressure`, que le
tick n'appelle plus depuis D140 G ③ (0 dégât des deux côtés). Ce qui a changé :
  - on compte à `herbivorie_atteinte`, là où le tick la lit (`sim/effects/perturbations`) ;
  - on sème le 1ᵉʳ juin : semées en semaine 1 (20 mars), les tomates mouraient de froid en trois
    semaines [graine 42], il n'y avait pas de monoculture à comparer ;
  - succession coupée : la friche faisait les dégâts, deux fois plus fournie côté AUX ;
  - on rapporte aux semaines de tomate vivante : une tomate épargnée vit plus longtemps,
    donc finit par être mangée plus en tout. Les totaux restent imprimés.

Usage (depuis data/code/) : python3 -m tests.test_auxiliaires [n_years]   (défaut 3)
"""

import sys
from collections import Counter

from sim.effects import perturbations   # module : le patch doit viser le nom que le tick lit
from world import Tile
from plants import Tomato, Yarrow, Phacelia
from fields import init_eco
from sim.engine import Engine

GRAINES = (42, 7, 2026, 1, 2, 3)
SEMIS = 11             # 1ᵉʳ juin (table de `calendrier.py`) : la tomate ne craint plus le froid
# Rapport AUX / TÉMOIN des pertes par semaine de tomate, moyenne des six graines : 0,954
# [3 ans]. Rondelle `auxiliaire` rendue muette : 1,003, chaque graine entre 0,99 et 1,01. Le
# seuil est entre les deux : sous lui, l'écart n'est pas du bruit.
RAPPORT_MAX = 0.98

MONO_PLOTS = [(r, c) for r in range(1, 5) for c in range(1, 6)]  # 20 plots tomate
AUX_PLOTS  = [(0, 0), (0, 7), (5, 0), (5, 7)]                     # coins : achillée/phacélie
_res = []

# Ancien compteur, mort depuis D140 G ③ (le tick n'appelle plus `herbivory_pressure`) :
# def _counting_herbivory(plant, tile, game_state, eco):
#     muts = _orig_herbivory(plant, tile, game_state, eco)
#     for m in muts:
#         if isinstance(m, effects.ReduceHealth) and "herbivorie" in m.reason:
#             herbiv_damage[tile.tile_id] = herbiv_damage.get(tile.tile_id, 0) + m.amount
#     return muts


def check(nom, ok, info=""):
    _res.append(bool(ok))
    print(f"  [{'OK' if ok else 'ÉCHEC'}] {nom}" + (f" — {info}" if info else ""))


def build(tid):
    tile = Tile(tile_id=tid, soil_type="sable")
    eco = init_eco(tid, 6, 8, humidite=1.2, fertilite=0.5, microbiome=0.15)  # pauvre
    eco.seed_bank.germination_candidates = lambda *a, **k: []   # monoculture, sans friche
    return tile, eco


def reseed_monoculture(tile, with_aux):
    """Maintient le stress : re-sème en tomate les plots de monoculture vidés."""
    occupied = {p.position for p in tile.plants if p.is_alive}
    for (r, c) in MONO_PLOTS:
        if (r, c) not in occupied:
            tile.add_plant(Tomato, r, c)
    if with_aux:
        for i, (r, c) in enumerate(AUX_PLOTS):
            if (r, c) not in occupied:
                tile.add_plant(Yarrow if i % 2 == 0 else Phacelia, r, c)


def jouer(graine, n_years):
    """(feuillage perdu, semaines de tomate vivante) par tuile, tomates seules."""
    perdu, semaines = Counter(), Counter()
    vraie = perturbations.herbivorie_atteinte

    def compter(plant, eco, sommes, saison):
        muts = vraie(plant, eco, sommes, saison)
        if plant.plant_class is Tomato:
            semaines[eco.tile_id] += 1
            perdu[eco.tile_id] += sum(m.feuillage for m in muts)
        return muts

    tile_aux, eco_aux = build("AUX")
    tile_ctl, eco_ctl = build("CTL")
    game_state = {
        "tiles":  [tile_aux, tile_ctl],
        "eco":    {"AUX": eco_aux, "CTL": eco_ctl},
        "scores": {},
        "current_player": "joueur_1",
        "week": 1,
        "log":  [],
        "seed": graine,
    }
    engine = Engine(game_state)
    perturbations.herbivorie_atteinte = compter
    try:
        for _ in range(n_years):
            for semaine in range(1, 53):
                if semaine == SEMIS:      # maintien du stress, chaque année
                    reseed_monoculture(tile_aux, True)
                    reseed_monoculture(tile_ctl, False)
                engine.tick_semaine()
                game_state["log"].clear()
    finally:
        perturbations.herbivorie_atteinte = vraie
    return perdu, semaines


def main(n_years=3):
    print(f"=== Attire-auxiliaires, monoculture de tomates, {n_years} ans ===")
    print(f"{'graine':>7} {'AUX perdu':>10} {'TÉMOIN perdu':>13} {'AUX sem.':>9} "
          f"{'TÉMOIN sem.':>12} {'rapport':>8}")
    rapports, totaux = [], Counter()
    for graine in GRAINES:
        perdu, sem = jouer(graine, n_years)
        totaux.update(perdu)
        # max(1, …) : sans tomate ni dégât, le premier contrôle le dit mieux qu'une division.
        par_sem = {t: perdu[t] / max(1, sem[t]) for t in ("AUX", "CTL")}
        rapports.append(par_sem["AUX"] / par_sem["CTL"] if par_sem["CTL"] else float("inf"))
        print(f"{graine:>7} {perdu['AUX']:>10.2f} {perdu['CTL']:>13.2f} {sem['AUX']:>9} "
              f"{sem['CTL']:>12} {rapports[-1]:>8.3f}")
    check("le compteur compte : des feuilles mangées des deux côtés",
          totaux["AUX"] > 0 and totaux["CTL"] > 0, f"{totaux['AUX']:.1f}, {totaux['CTL']:.1f}")
    moyenne = sum(rapports) / len(rapports)
    check("une tomate perd moins de feuilles près des attire-auxiliaires",
          moyenne <= RAPPORT_MAX, f"rapport moyen {moyenne:.3f}, au plus {RAPPORT_MAX}")
    print(f"RÉSULTAT : {sum(_res)}/{len(_res)} vérifications passées")
    return 0 if all(_res) else 1


if __name__ == "__main__":
    sys.exit(main(*(int(a) for a in sys.argv[1:2])))
