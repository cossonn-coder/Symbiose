"""
SYMBIOSE — tests/test_eau.py
Tests ciblés du geste `arroser` + du modèle « eau » au tick (Session B du sprint
planter/arroser) : drainage par `soil_type` et asphyxie par paliers (uptake puis
santé), miroir HAUT de la gradation sécheresse existante.

Couvre (critères Session B) :
  1. arroser : 40 mm versés, le haut remplit sa réserve et le reste descend (cap 3.0,
     cumulatif), coût MODÉRÉ, × urgence en saison, refus si Vigueur insuffisante (binaire).
  2. arroser → tick : l'apport REDESCEND (évaporation × drainage).
  3. drainage par sol : l'argile retient plus que la terre, la terre que le sable.
  4. asphyxie palier 1 (uptake) : au-dessus de HUM_EXCES l'uptake baisse ∝ excès,
     RÉVERSIBLE (assèchement → uptake restauré), inerte sous le seuil.
  5. asphyxie palier 2 (racines) : asphyxie_memory soutenue → des racines meurent ; un
     assèchement lève la pression (mémoire retombe).
  6. stagnation « noyé » : ok_hum faux par le HAUT au-delà de HUM_NOYE.

Le golden ÉCOLOGIQUE reste l'autorité du déterminisme ; ici on exerce le modèle
eau hors golden (scénarios d'humidité forcée).

Usage (depuis data/code/) :
  python3 -m tests.test_eau
"""
import sys

from world import Tile
from plants import Tomato
from fields import init_eco, HUM_EXCES, HUM_NOYE, ASPHYXIE_UPTAKE_FLOOR
from fields.sous_sol.eau import DOSE_MM, bornes_haut, en_mm
from sim import actions as ACT
from sim import vigueur as V
from sim.weather import CALME

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "OK " if cond else "XX "
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _state(soil="terre", humidite=1.5):
    tile = Tile(tile_id="T0", soil_type=soil)
    eco = init_eco("T0", 4, 4, humidite=humidite, fertilite=1.0, microbiome=0.3,
                   soil_type=soil)
    eco.lumiere.fill(1.0)
    gs = {
        "tiles": [tile], "eco": {"T0": eco}, "scores": {},
        "current_player": "joueur_1", "week": 10, "log": [], "seed": 0x5EED,
    }
    V.ensure_player(gs, "joueur_1")
    return gs, tile, eco


# ---------------------------------------------------------------------------
# 1. arroser : champ monte, cap, cumulatif, coûts
# ---------------------------------------------------------------------------
def test_arroser_champ_et_couts():
    print("\n[1] arroser : le haut se remplit (cap 3, cumulatif), coût MODÉRÉ × urgence")
    gs, tile, eco = _state(humidite=1.0)
    bornes = bornes_haut(eco, 1, 1)
    manque = bornes[1] - en_mm(1.0, *bornes)       # ce qui manque au haut pour être plein
    milieu = eco.mm_milieu[1][1]
    avant = gs["vigueur"]["joueur_1"]["courante"]

    ok = ACT.arroser(gs, "joueur_1", eco, 1, 1)
    apres = gs["vigueur"]["joueur_1"]["courante"]
    check("arroser renvoie True", ok)
    # Attente changée au sprint trois profondeurs ④ (DEC-10) : un arrosoir est une vraie
    # dose, 10 litres = 40 mm. Il ne monte plus l'humidité d'un pas fixe de 0,5 ; il
    # remplit la réserve du haut, et ce qui dépasse descend.
    check("le haut a sa réserve pleine", abs(eco.humidite.at_plot(1, 1) - bornes[0]) < 1e-9,
          f"hum={eco.humidite.at_plot(1, 1):.3f}")
    check("le reste des 40 mm est descendu au milieu",
          abs(eco.mm_milieu[1][1] - milieu - (DOSE_MM - manque)) < 1e-9,
          f"+{eco.mm_milieu[1][1] - milieu:.1f} mm")
    check("coût MODÉRÉ débité (planification, pas d'urgence)",
          abs((avant - apres) - ACT.MODERE) < 1e-9, f"débit={avant - apres:.2f}")

    # cumulatif + cap 3.0
    for _ in range(10):
        ACT.arroser(gs, "joueur_1", eco, 1, 1)
    check("dose CUMULATIVE plafonnée à 3.0", eco.humidite.at_plot(1, 1) == 3.0,
          f"hum={eco.humidite.at_plot(1, 1):.3f}")

    # urgence (phase saison) → × URGENCE_MULT
    gs2, _, eco2 = _state(humidite=1.0)
    a2 = gs2["vigueur"]["joueur_1"]["courante"]
    ACT.arroser(gs2, "joueur_1", eco2, 1, 1, urgence=True)
    debit = a2 - gs2["vigueur"]["joueur_1"]["courante"]
    check("coût × URGENCE_MULT en saison", abs(debit - ACT.MODERE * ACT.URGENCE_MULT) < 1e-9,
          f"débit={debit:.2f} attendu={ACT.MODERE * ACT.URGENCE_MULT}")


def test_arroser_refus_vigueur():
    print("\n[1b] arroser : refus binaire si Vigueur insuffisante (champ intact)")
    gs, tile, eco = _state(humidite=1.0)
    gs["vigueur"]["joueur_1"]["courante"] = 1.0   # < MODERE
    ok = ACT.arroser(gs, "joueur_1", eco, 1, 1)
    check("arroser renvoie False (Vigueur insuffisante)", ok is False)
    check("champ humidité INTACT", eco.humidite.at_plot(1, 1) == 1.0,
          f"hum={eco.humidite.at_plot(1, 1):.3f}")


# ---------------------------------------------------------------------------
# 2. L'apport redescend au tick (évaporation × drainage)
# ---------------------------------------------------------------------------
def test_arroser_transitoire():
    print("\n[2] l'apport REDESCEND au tick (transitoire, usure de la solution facile)")
    gs, tile, eco = _state(humidite=1.0)
    ACT.arroser(gs, "joueur_1", eco, 1, 1)
    pic = eco.humidite.at_plot(1, 1)
    eco.tick_hydrology()
    apres = eco.humidite.at_plot(1, 1)
    check("après le tick, l'humidité a baissé (évaporation × drainage)", apres < pic,
          f"pic={pic:.3f} → après tick={apres:.3f}")


# ---------------------------------------------------------------------------
# 3. Drainage par sol — contraste terre / argile
# ---------------------------------------------------------------------------
def test_drainage_par_sol():
    print("\n[3] drainage par sol : argile retient plus que terre")
    # Trois profondeurs ② : le drainage n'est plus un coefficient par sol
    # (`DRAINAGE_PAR_SOL`, gardé pour mémoire) mais la vitesse à laquelle l'eau en trop
    # descend. La nature vient de la tuile (`eco.profil`) : plus de sol « inconnu ».
    def apres_tick(soil, humidite):
        gs, tile, eco = _state(soil=soil, humidite=humidite)
        eco.tick_hydrology()
        return eco.humidite.at_plot(1, 1), eco.drainage_last.at_plot(1, 1)

    h_terre, h_argile = (apres_tick(s, 3.0)[0] for s in ("terre", "argile"))
    check("gorgés, argile retient PLUS que terre (humidité plus haute après tick)",
          h_argile > h_terre, f"terre={h_terre:.4f} argile={h_argile:.4f}")
    argile, terre, sable = (apres_tick(s, 3.0)[1] for s in ("argile", "terre", "sable"))
    check("gorgés, l'argile rend le moins d'eau, le sable le plus", argile < terre < sable,
          f"argile={argile:.4f} terre={terre:.4f} sable={sable:.4f}")


# ---------------------------------------------------------------------------
# 4. Asphyxie palier 1 — uptake ↓ ∝ excès, réversible, inerte sous le seuil
# ---------------------------------------------------------------------------
def test_asphyxie_uptake():
    print("\n[4] asphyxie palier 1 : uptake ↓ au-dessus de HUM_EXCES, réversible")
    # uptake d'eau d'une plante au stade 2 (croissance), à humidité variable.
    def uptake_eau(hum):
        gs, tile, eco = _state(humidite=hum)
        return eco.plant_uptake(1, 1, stage_index=2).get("humidite", 0.0)

    sain = uptake_eau(HUM_EXCES - 0.3)        # sous le seuil → pas d'asphyxie
    bord = uptake_eau(HUM_EXCES + 0.01)       # juste au-dessus
    noye = uptake_eau(3.0)                     # excès plein
    check("sous HUM_EXCES : uptake non pénalisé par l'asphyxie", sain > 0.0)
    check("au-dessus de HUM_EXCES : uptake RÉDUIT vs régime sain", noye < sain,
          f"sain={sain:.4f} excès-plein={noye:.4f}")
    check("réduction GRADUÉE (excès plein < bord de seuil)", noye < bord,
          f"bord={bord:.4f} plein={noye:.4f}")
    # Tolérance à l'échelle de l'arrondi : `consumed` est arrondi à 3 décimales dans
    # `plant_uptake`. Depuis ⑧, l'uptake est aussi mis à l'échelle par le mix structure
    # (≈0.85 en terre) — le ratio physique noye/sain reste au plancher (l'asphyxie est
    # protégée AVANT le mix, qui s'applique identiquement à sain et noye), mais l'arrondi
    # des deux valeurs mises à l'échelle peut introduire jusqu'à ~5e-4 d'écart → 1e-3.
    check("plancher d'uptake respecté (jamais 0 : racines réduites, pas mortes)",
          noye >= sain * ASPHYXIE_UPTAKE_FLOOR - 1e-3)
    # réversibilité : assécher restaure l'uptake (effet sur l'excès COURANT, pas mémoire)
    check("RÉVERSIBLE : revenu sous le seuil, uptake = régime sain",
          abs(uptake_eau(HUM_EXCES - 0.3) - sain) < 1e-9)


# ---------------------------------------------------------------------------
# 5. Asphyxie palier 2 — santé chute si soutenu, réversible
# ---------------------------------------------------------------------------
def test_asphyxie_sante():
    print("\n[5] asphyxie palier 2 : des racines meurent si engorgement SOUTENU, réversible")
    import sim.engine.boucle as boucle
    from sim.temps_impose import GENRES
    # Attente relue à « l'air qui sèche » ②. Le test part à la semaine 10, où l'air est à
    # 12 °C : des racines au frais ont peu besoin d'air (`manque_air`), l'eau ne les gêne pas.
    # Il veut étouffer, il impose donc sa température avec sa pluie.
    # « La santé baisse » ne prouvait rien : une tomate juste semée perd 0,09 la première
    # semaine, noyée ou non. L'excès d'eau tue des RACINES (`pourriture_memory`) : c'est ce
    # qu'on regarde, contre une jumelle en terre fraîche.
    def vivre(plante, monde, hum, semaines, ciel):
        gs, eco = monde
        vrai = boucle.weather_state
        boucle.weather_state = lambda *_: ciel
        pic = 0.0
        try:
            for w in semaines:
                gs["week"] = w
                eco.humidite.fill(hum)            # maintient le sol gorgé, frais ou sec
                boucle.Engine(gs).tick_semaine()
                pic = max(pic, plante.asphyxie_memory)
        finally:
            boucle.weather_state = vrai
        return pic

    pluie, beau = (GENRES["pluie"], 20.0, 0.9), (CALME, 20.0, 0.1)
    plantes = []
    for hum in (2.95, 1.5):
        # Sur ARGILE et sous la pluie : en trois profondeurs ②, une terre franche rend son
        # eau en trop dans la semaine, et l'air d'été la boirait avant que les racines la lisent.
        gs, tile, eco = _state(soil="argile", humidite=hum)
        plante = tile.add_plant(Tomato, 1, 1)
        pic = vivre(plante, (gs, eco), hum, range(10, 32), pluie)
        plantes.append((plante, (gs, eco), pic, plante.pourriture_memory))
    noyee, monde, mem_pic, pourri = plantes[0]
    check("asphyxie_memory monte sous engorgement soutenu", mem_pic > 0.0,
          f"mem_pic={mem_pic:.3f}")
    check("des racines meurent après un engorgement soutenu (palier 2)", pourri > 0.0,
          f"perdues={pourri:.3f}")
    check("… et aucune chez la jumelle en terre fraîche",
          plantes[1][2] == plantes[1][3] == 0.0, f"mem={plantes[1][2]} perdues={plantes[1][3]}")
    # réversibilité de la mémoire : assécher la fait retomber
    vivre(noyee, monde, 0.8, range(32, 38), beau)
    check("la tomate vit encore", noyee.is_alive)
    check("mémoire d'asphyxie RETOMBE une fois le sol asséché",
          noyee.asphyxie_memory < mem_pic, f"mem={noyee.asphyxie_memory:.3f} (pic {mem_pic:.3f})")


# ---------------------------------------------------------------------------
# 6. Stagnation « noyé » — ok_hum faux par le haut
# ---------------------------------------------------------------------------
def test_stagnation_noye():
    print("\n[6] stagnation « noyé » : croissance bloquée par le HAUT au-delà de HUM_NOYE")
    from sim.engine import Engine
    # D140 G ② : « noyé » n'est plus un booléen mais une RAMPE du bilan (f_eau baisse
    # au-delà de HUM_NOYE) ; la croissance s'arrête quand le bilan devient négatif →
    # sol SATURÉ (3,0 = borne du champ, f_eau = 0), une semaine de physiologie d'abord
    # (l'avancement lit le DERNIER bilan, comme dans le tick).
    from sim.bilan import HUM_SATURE
    gs, tile, eco = _state(humidite=HUM_SATURE)
    plant = tile.add_plant(Tomato, 1, 1)
    eco.temperature.fill(20.0)   # chaud → ce n'est PAS un blocage température
    eng = Engine(gs)
    gs["week"] = 20
    eco.humidite.fill(HUM_SATURE)
    eng._update_physiology(tile, eco)
    log = eng._avancer_stades(tile, eco)
    noye = any("noyé" in l for l in log)
    check("un message de stagnation « noyé » apparaît", noye,
          f"log={[l for l in log if 'stagne' in l]}")


def main():
    test_arroser_champ_et_couts()
    test_arroser_refus_vigueur()
    test_arroser_transitoire()
    test_drainage_par_sol()
    test_asphyxie_uptake()
    test_asphyxie_sante()
    test_stagnation_noye()
    n_ok = sum(1 for _, ok in _results if ok)
    n = len(_results)
    print(f"\n[test_eau] {n_ok}/{n} OK")
    if n_ok != n:
        echecs = [name for name, ok in _results if not ok]
        print("ÉCHECS : " + ", ".join(echecs))
        sys.exit(1)
    print("[test_eau] PASS")


if __name__ == "__main__":
    main()
