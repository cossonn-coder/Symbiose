"""
SYMBIOSE — tests/bancs/test_climatique.py
Oracles des bancs CLIMATIQUES. Tronçon ① : `secheresse_sable`. Tronçon ③ :
`acclimatation` (durcissement plastique) et `ombre_dense` (carence lumineuse).

Usage (depuis data/code/) : python3 -m tests.bancs.test_climatique
"""
from .oracle import (run_banc, run_banc_trace, premiere_plante, signes_du_plot,
                     champs_climat, SEED)
from bancs.climatique import pluie_continue_post_init
from sim.ciel import ciel_semaine
from sim.temps_impose import GENRES, annonce, temps_force, temps_impose
from sim.weather import weather_at, weather_state
from sim.wind import wind_at
from tools.simserver import SimServer
import plants

# Signes de DÉGÂT (souffrance ACTUELLE) — par opposition à `acclimatation`, qui est
# une RÉPONSE (durcissement). Le banc `acclimatation` doit n'en montrer AUCUN, sinon
# le stress a blessé et masque le durcissement (cf. priorités de sim/semiologie).
SIGNES_DEGAT = {"secheresse", "ombre", "asphyxie", "chlorose", "ravageurs",
                "senescence", "maladie", "gel", "grele"}

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "OK  " if cond else "FAIL"
    print(f"  [{flag}] {name}" + (f" — {detail}" if detail else ""))


def test_secheresse_sable():
    """Après quelques semaines sur sable sec sans arrosage, le basilic montre le
    signe `secheresse` (et reste vivant — c'est un stress, pas une mort)."""
    # 6 semaines : le signe est présent dès la première ; on en simule plusieurs pour
    # vérifier qu'il REVIENT entre deux pluies (le sable ne garde rien), pas un flash
    # d'init. Banc rapide à observer au F5 (< 15 sem).
    # Départ en semaine 13 (début d'été ; ex-40) : le signe lit l'eau reçue dans la
    # semaine, et en automne la pluie suffit au basilic (sprint trois profondeurs ③). Les
    # 52 départs essayés : 9, 10, 13, 14, 16 et 21 conviennent. Ailleurs, il est mort avant
    # la lecture (1 à 6, 17, 18, 20, 22, 26 à 38, 42 à 52) ou une pluie vient de tomber.
    game_state, _ = run_banc("secheresse_sable", semaines=6, week_depart=13)
    plante = premiere_plante(game_state)
    signes = signes_du_plot(game_state, plante)
    check("plante vivante", plante.is_alive, f"alive={plante.is_alive}")
    check("signe `secheresse` présent", "secheresse" in signes,
          f"signes={sorted(signes)}")


def test_secheresse_sable_au_f5():
    """Ce que Nico voit en ouvrant le banc, sans rien régler : le registre choisit la semaine
    et l'attente (D199 f). Le basilic vit et a soif à l'ouverture, et une semaine après."""
    srv = SimServer()
    rep = srv.cmd_init({"config": "secheresse_sable"})
    vu = []
    for _ in range(rep.get("warmup", 12)):          # 12 : le défaut de la vue
        srv.cmd_step_week({})
    for _ in range(2):
        snap = srv.cmd_snapshot({})["snapshot"]
        vu += [(snap["week"], not p["dead"], [s["cause"] for s in p["leaf_symptoms"]])
               for p in snap["plants"] if p["species"] == "Basil"]
        srv.cmd_step_week({})
    check("au F5, le banc s'ouvre sur un basilic vivant qui a soif",
          len(vu) == 2 and all(vivant and "secheresse" in signes for _, vivant, signes in vu), vu)


def test_pluie_continue():
    """La pluie imposée l'est pour tous les lecteurs (D199 h) : le tick, le vent, le ciel et
    les semaines annoncées. Aucune partie jouée : la météo se recalcule, semaine par semaine.
    (L'eau du sol n'a pas changé au passage : 1,131 en haut à la semaine 12, graine 42, et
    1,133, graine 7, avant comme après [une partie chacune].)"""
    for graine in (42, 7, 2026):
        gs = {"seed": graine}
        pluie_continue_post_init(gs, "joueur_1")
        muets = {"tick": 0, "vent": 0, "ciel": 0, "annonces": 0}
        nature = 0
        for semaine in range(1, 105):
            evenement, _, nuages = weather_state(graine, semaine, temps_force(gs, semaine))
            ciel = ciel_semaine(graine, semaine, impose=annonce(gs))
            muets["tick"] += evenement.kind != "Pluie prolongée"
            # Le vent d'une semaine de pluie, pas celui de la tempête que la graine prévoyait.
            muets["vent"] += (wind_at(graine, semaine, temps_impose(gs, semaine))
                              != wind_at(graine, semaine, GENRES["pluie"]))
            muets["ciel"] += (ciel.evenement_courant != "Pluie prolongée"
                              or ciel.nebulosite != nuages)
            muets["annonces"] += ([s.kind for s in ciel.signes] != ["Pluie prolongée"] * 2)
            nature += weather_at(graine, semaine).kind != "Pluie prolongée"
        check(f"pluie continue, graine {graine} : tick, vent, ciel et annonces disent la pluie",
              not any(muets.values()) and nature > 50, f"{muets}, {nature} semaines changées")


def test_acclimatation():
    """Basilic sous déficit hydrique DOUX et prolongé : il s'endurcit (sur-expression
    plastique → feuillage glauque) SANS souffrir. Le signe `acclimatation` est
    présent ET seul — aucun signe de dégât concurrent ne le masque."""
    # D122 ③ : semaine climatique figée (−11, règle de ②) — ex-départ s1 (hiver de
    # l'ancien calendrier) ; s1 est désormais l'équinoxe, faune déjà éveillée.
    # D199 : semaine 41 (seule qui convienne) ; à 42, le basilic meurt avant la lecture.
    game_state, _ = run_banc("acclimatation", semaines=6, week_depart=41)
    plante = premiere_plante(game_state)
    signes = signes_du_plot(game_state, plante)
    check("acclimatation — plante vivante", plante.is_alive, f"alive={plante.is_alive}")
    check("acclimatation — signe `acclimatation` présent", "acclimatation" in signes,
          f"signes={sorted(signes)}")
    check("acclimatation — aucun signe de dégât concurrent",
          not (signes & SIGNES_DEGAT), f"signes={sorted(signes)}")


def test_ombre_dense():
    """Basilic héliophile sous l'ombre INSTALLÉE d'une maison haute : étiolement →
    signe `ombre`. ⚠️ Rendu C# manquant (dette 0.5.2) : oracle vert + écran muet au
    F5 = bug RENDU confirmé (cas-école du tri D47, à rappeler au bilan ⑤)."""
    # Départ en semaine 10 : hors du froid de l'équinoxe (D199).
    game_state, _ = run_banc("ombre_dense", semaines=6, week_depart=10)
    plante = premiere_plante(game_state)
    signes = signes_du_plot(game_state, plante)
    check("ombre — plante vivante", plante.is_alive, f"alive={plante.is_alive}")
    check("ombre — signe `ombre` présent", "ombre" in signes,
          f"signes={sorted(signes)}")


# Fenêtre déterministe (seed serveur) où une averse-état `Pluie prolongée` tombe :
# w=33 sous pluie, encadrée de calme (w=32 avant, w=34 calme). On trace 38 semaines
# et on lit l'état APRÈS chaque tick (l'indice 0 = état après le tick de la semaine 1).
W_PLUIE = 33    # `weather_at(SEED, 33).kind == "Pluie prolongée"` (vérifié dans l'oracle)


def test_pluie_thermique():
    """Couplage amont pluie → air → sol (correctif sprint germination thermique ①).
    Sous une averse, l'air REFROIDIT (delta froid neuf, le trou comblé), le sol suit
    (T_sol baisse), et la baisse d'humidité est FREINÉE par l'apport d'eau. Sens des
    couplages en tendance/borne, pas d'égalité fragile."""
    assert weather_at(SEED, W_PLUIE).kind == "Pluie prolongée", \
        "fenêtre de pluie déplacée — le seed serveur a changé ?"

    def observe(gs, _engine):
        # `gs["week"]` a déjà été incrémenté en fin de tick → semaine OBSERVÉE = week-1.
        return {"week": gs["week"] - 1, **champs_climat(gs)}

    _, _, traces = run_banc_trace("pluie_thermique", semaines=38, observe=observe)
    par_sem = {t["week"]: t for t in traces}
    avant, pluie, apres = par_sem[W_PLUIE - 1], par_sem[W_PLUIE], par_sem[W_PLUIE + 1]

    # 1. T_air plus BAS sous l'averse que la semaine calme précédente (delta froid).
    check("pluie — T_air baisse sous l'averse",
          pluie["temperature_air"] < avant["temperature_air"],
          f"avant={avant['temperature_air']:.2f} pluie={pluie['temperature_air']:.2f}")
    # 2. T_sol baisse aussi (l'air froid + nébulosité refroidissent le microclimat).
    check("pluie — T_sol baisse sous l'averse",
          pluie["temperature_sol"] < avant["temperature_sol"],
          f"avant={avant['temperature_sol']:.2f} pluie={pluie['temperature_sol']:.2f}")
    # 3. Apport d'eau : le DELTA d'humidité du tick de pluie (signé, current − prev) est
    #    plus ÉLEVÉ (moins négatif) que celui d'un tick calme — l'averse compense
    #    en partie le drainage estival qui, lui, fait baisser chaque semaine calme.
    #    La semaine calme est la SUIVANTE (34, beau temps) : la précédente (32) est une
    #    averse elle aussi, ce que l'ancienne eau, trop lente, ne laissait pas voir.
    assert weather_at(SEED, W_PLUIE + 1).kind == "Beau temps"
    dhum_calme = apres["humidite"] - pluie["humidite"]
    dhum_pluie = pluie["humidite"] - avant["humidite"]
    check("pluie — l'averse FREINE la baisse d'humidité",
          dhum_pluie > dhum_calme,
          f"dhum_calme={dhum_calme:+.4f} dhum_pluie={dhum_pluie:+.4f}")
    # 4. Au tick SUIVANT (calme), l'air se réchauffe : le froid était bien TRANSITOIRE.
    check("pluie — T_air remonte au retour du calme",
          apres["temperature_air"] > pluie["temperature_air"],
          f"pluie={pluie['temperature_air']:.2f} apres={apres['temperature_air']:.2f}")


def _levees_par_tuile(game_state) -> dict:
    """Taux de levée (plantes vivantes / plots) par `tile_id`, après le tick observé.
    Chaque tuile du banc multifacteur porte GMF_ROWS×GMF_COLS grains ; le compte des
    plantes vivantes / nb de plots = proxy de la proba de la porte de niche."""
    taux = {}
    for tile in game_state["tiles"]:
        plots = tile.grid_rows * tile.grid_cols
        vivantes = sum(1 for p in tile.plants if p.is_alive)
        taux[tile.tile_id] = vivantes / plots
    return taux


def test_germination_multifacteur():
    """Banc de CALIBRAGE des portes de germination (sprint germination thermique ⑥).
    Balaye T_sol et pH toutes choses égales par ailleurs et asserte le SENS des
    taux de levée (tendances/bornes, jamais d'égalité fragile). Fenêtre = 1 tick :
    le gradient de T_sol forcée n'est net qu'avant que la thermique ne le relaxe."""
    # 1 tick : le gradient de T_sol forcée est encore distinct (relaxe ensuite).
    # D122 ③ : semaine climatique figée (−11) — l'air froid de l'ex-s1 (= s42).
    game_state, _ = run_banc("germination_multifacteur", semaines=1, week_depart=42)
    taux = _levees_par_tuile(game_state)

    def t_levee(esp, t):  return taux[f"GMF_T_{t:g}_{esp}"]
    def ph_levee(ph):     return taux[f"GMF_PH_{ph:g}_carotte"]

    # a. Sous T_GERM_FLOOR (T_sol forcé 0 °C) : levée NULLE (plancher froid dur).
    check("germ — nulle sous T_GERM_FLOOR (carotte, 0 °C)", t_levee("carotte", 0.0) == 0.0,
          f"taux={t_levee('carotte', 0.0):.3f}")
    check("germ — nulle sous T_GERM_FLOOR (tomate, 0 °C)", t_levee("tomate", 0.0) == 0.0,
          f"taux={t_levee('tomate', 0.0):.3f}")

    # b. Rustique (carotte, opt 13) : la levée CROÎT du frais vers l'optimum…
    check("germ — carotte croît 5→14 °C", t_levee("carotte", 5.0) < t_levee("carotte", 14.0),
          f"5°C={t_levee('carotte', 5.0):.3f} 14°C={t_levee('carotte', 14.0):.3f}")
    # …puis DÉCROÎT au-delà (cloche : sol trop chaud pour une rustique).
    check("germ — carotte décroît 18→30 °C", t_levee("carotte", 30.0) < t_levee("carotte", 18.0),
          f"18°C={t_levee('carotte', 18.0):.3f} 30°C={t_levee('carotte', 30.0):.3f}")

    # c. Frileuse (tomate, opt 22) : la levée CROÎT vers le chaud (fenêtre étroite haute).
    check("germ — tomate croît 11→26 °C", t_levee("tomate", 11.0) < t_levee("tomate", 26.0),
          f"11°C={t_levee('tomate', 11.0):.3f} 26°C={t_levee('tomate', 26.0):.3f}")

    # d. À T_sol intermédiaire (11 °C, frais), la rustique DEVANCE NETTEMENT la frileuse.
    check("germ — au frais (11 °C) carotte > tomate", t_levee("carotte", 11.0) > t_levee("tomate", 11.0),
          f"carotte={t_levee('carotte', 11.0):.3f} tomate={t_levee('tomate', 11.0):.3f}")

    # e. Cloche pH (carotte ph_opt 6.8) : levée à l'optimum > aux extrêmes acide ET basique.
    check("germ — pH optimum (6.8) > acide (4.0)", ph_levee(6.8) > ph_levee(4.0),
          f"pH6.8={ph_levee(6.8):.3f} pH4.0={ph_levee(4.0):.3f}")
    check("germ — pH optimum (6.8) > basique (8.5)", ph_levee(6.8) > ph_levee(8.5),
          f"pH6.8={ph_levee(6.8):.3f} pH8.5={ph_levee(8.5):.3f}")

    # f. Sensibilité LUMIÈRE — la porte de niche est lue DIRECTEMENT (pure), car
    #    l'engine recalcule `eco.lumiere` chaque tick (un forçage de champ serait
    #    écrasé). niche_index ∝ lumière → levée croît avec la lumière disponible.
    sb = next(iter(game_state["eco"].values())).seed_bank
    cls = plants.PLANT_CATALOGUE["tomate"]
    n_sombre = sb.niche_index(1, 1, 0.2, 0.0, 1.0, 0.0)
    n_clair  = sb.niche_index(1, 1, 1.0, 0.0, 1.0, 0.0)
    check("germ — niche croît avec la lumière (porte directe)", n_clair > n_sombre,
          f"lum0.2={n_sombre:.3f} lum1.0={n_clair:.3f}")


if __name__ == "__main__":
    print("=" * 60)
    print("SYMBIOSE — Oracles bancs climatiques (tronçons ①③⑥)")
    print("=" * 60)
    test_secheresse_sable()
    test_secheresse_sable_au_f5()
    test_acclimatation()
    test_ombre_dense()
    test_pluie_thermique()
    test_germination_multifacteur()
    test_pluie_continue()
    print("\n" + "=" * 60)
    passed = sum(1 for _, ok in _results if ok)
    total = len(_results)
    print(f"RÉSULTAT : {passed}/{total} vérifications passées")
    print("=" * 60)
    raise SystemExit(0 if passed == total else 1)
