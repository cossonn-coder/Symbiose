"""
SYMBIOSE — tests/test_temps_impose.py
Le TEMPS IMPOSÉ à une partie (`sim/temps_impose.py`, option d'init `temps_impose`, trois
profondeurs ⑤).

  A. l'option : la bonne semaine, ce qui est refusé ;
  B. les fonctions de météo : imposer un temps le fait voir à chacune, ne rien imposer les
     laisse au bit près ;
  C. chaque lecteur de la partie : le tick, le pont, la tonne, l'arrosoir, le champignon,
     le jardinier automate ;
  D. le gel gèle ; le sec ne verse rien.

Exécutable : python3 -m tests.test_temps_impose
"""
import sys

from bancs.base import build_banc_tile
from fields.ecofields.constants import BASE_RAIN, PLUIE_APPORT
from fields.ecofields.thermique import t_min_nuit_at
from sim import champignon_role, ciel, eau_arrosoir, tonne, weather, wind
from sim.engine import boucle
from sim.temps_impose import GENRES, annonce, lire_option, temps_force, temps_impose
from tests.simserver.harness import ServerProc
from tools.jardinier_auto import repiquage
from tools.simserver import SimServer
from tools.simserver.perf import diagnostic

GRAINES = (42, 7, 2026)
_results: list[bool] = []


def check(nom: str, ok: bool, detail="") -> None:
    _results.append(bool(ok))
    print(f"  {'✅' if ok else '❌'} {nom}" + (f"  [{detail}]" if detail != "" and not ok else ""))


def _refuse(option) -> bool:
    try:
        lire_option(option)
    except ValueError:
        return True
    return False


# --- A. l'option --------------------------------------------------------------
def test_option():
    print("\n[A] l'option")
    check("la clé est la semaine affichée, le moteur vient de simuler celle d'avant",
          lire_option({"12": "sec", "25": "pluie", "2": "gel"}) == {11: "sec", 24: "pluie", 1: "gel"})
    check("la semaine 1 montre le temps de la semaine 52", lire_option({"1": "gel"}) == {52: "gel"})
    check("absente ou vide : rien d'imposé", lire_option(None) == {} == lire_option({}))
    check("mal écrite : refusée", all(_refuse(o) for o in (
        {"0": "sec"}, {"53": "sec"}, {"douze": "sec"}, {"12": "neige"}, {"12": None},
        ["12"], "sec", 12)))
    gs = {"temps_impose": lire_option({"12": "sec"})}
    check("tous les ans, et cette semaine-là seulement",
          [w for w in range(1, 157) if temps_impose(gs, w)] == [11, 63, 115])
    check("le banc de pluie forcée garde son drapeau, le temps imposé passe devant",
          temps_force({**gs, "pluie_forcee": True}, 12) is True
          and temps_force({**gs, "pluie_forcee": True}, 11) is GENRES["sec"]
          and temps_force({}, 11) is False)
    srv = ServerProc()
    refus = srv.send(cmd="init", config="smoke", temps_impose={"12": "neige"})
    check("au pont : `ok: false`, et l'erreur dit quoi écrire",
          refus["ok"] is False and "pluie" in refus["error"], refus)
    check("le pont y survit", srv.send(cmd="init", config="smoke",
                                       temps_impose={"12": "pluie"})["ok"] is True)
    srv.close()


# --- B. les fonctions de météo ------------------------------------------------
def test_fonctions():
    print("\n[B] les fonctions de météo")
    rien = {}
    semaines = range(1, 105)
    pareil = True
    for g in GRAINES:
        for w in semaines:
            pareil &= (weather.weather_state(g, w) == weather.weather_state(g, w, temps_force(rien, w))
                       and wind.wind_at(g, w) == wind.wind_at(g, w, temps_impose(rien, w))
                       and wind.nebulosite_dynamique(g, w)
                       == wind.nebulosite_dynamique(g, w, None, temps_impose(rien, w))
                       and weather.forecast(g, w) == weather.forecast(g, w, impose=annonce(rien))
                       and weather.weather_signs(g, w)
                       == weather.weather_signs(g, w, impose=annonce(rien))
                       and ciel.ciel_semaine(g, w) == ciel.ciel_semaine(g, w, impose=annonce(rien)))
    check("rien d'imposé : la même météo, au bit près [3 graines, 104 semaines]", pareil)
    for genre in GENRES:
        _vu_partout(genre, semaines)


def _vu_partout(genre: str, semaines) -> None:
    """Ce temps, toutes les semaines : chaque fonction de météo le dit, et lui seul."""
    voulu = GENRES[genre]
    tout = {"temps_impose": {w: genre for w in range(1, 53)}}
    impose = annonce(tout)
    # Le beau temps n'a pas de signe. Un coup dur toutes les semaines : le ciel se plombe.
    annonces = set() if genre == "beau" else {voulu.kind}
    danger = voulu.intensity >= ciel.SEUIL_SEVERE
    vues = {"weather_state": True, "vent": True, "nuages": True, "forecast": True,
            "signes": True, "ciel": True}
    for g in GRAINES:
        for w in semaines:
            ev, _, nebul = weather.weather_state(g, w, temps_force(tout, w))
            vues["weather_state"] &= ev is voulu
            # Le vent de ce temps-là : le même calcul, si le ciel l'avait donné.
            vues["vent"] &= wind.wind_at(g, w, impose(w)) == _vent_si(g, w, voulu)
            vues["nuages"] &= nebul == wind.nebulosite_dynamique(g, w, voulu, voulu)
            vues["forecast"] &= weather.forecast(g, w, impose=impose) == [voulu, voulu]
            vues["signes"] &= {s.kind for s in weather.weather_signs(g, w, impose=impose)} \
                == annonces
            c = ciel.ciel_semaine(g, w, impose=impose)
            vues["ciel"] &= c.evenement_courant == voulu.kind and bool(c.signe_compose) == danger
    for nom, ok in vues.items():
        check(f"imposé, « {genre} » est vu par : {nom}", ok)


def _vent_si(g: int, w: int, evenement):
    """`wind_at` avec un ciel qui donne `evenement` : le vent de référence."""
    garde, wind.weather_at = wind.weather_at, lambda seed, week: evenement
    try:
        return wind.wind_at(g, w)
    finally:
        wind.weather_at = garde


# --- C. les lecteurs d'une partie ---------------------------------------------
def _espionne(module, lus: list):
    """Note les événements que `module` obtient de `weather_state`."""
    vrai = module.weather_state

    def note(seed, week, pluie_forcee=False):
        etat = vrai(seed, week, pluie_forcee)
        lus.append((week, etat[0].kind))
        return etat
    module.weather_state = note
    return vrai


def test_pont_et_tick():
    print("\n[C] la partie entière")
    option = {**{str(s): "sec" for s in range(3, 9)}, **{str(s): "pluie" for s in range(9, 12)},
              "12": "gel"}
    attendu = {s: GENRES[g].kind for s, g in ((int(k), v) for k, v in option.items())}
    srv = SimServer()
    srv.cmd_init({"seed": 42, "config": "smoke", "temps_impose": option})
    lus: list = []
    vrai = _espionne(boucle, lus)
    affiche, signes, ciels, rapports = {}, {}, True, True
    try:
        for _ in range(13):
            snap = srv.cmd_step_week({})["snapshot"]
            s = snap["week_in_year"]
            affiche[s] = snap["weather"]["kind"]
            signes[s] = {x["kind"] for x in snap["weather"]["signs"]}
            ciels &= (snap["ciel"]["evenement_courant"] == snap["weather"]["kind"]
                      and {x["kind"] for x in snap["ciel"]["signes"]} == signes[s])
            rapports &= diagnostic(srv.engine, 1.0)["meteo"] == snap["weather"]["kind"]
    finally:
        boucle.weather_state = vrai
    check("le snapshot de la semaine demandée montre le temps demandé",
          all(affiche[s] == k for s, k in attendu.items()), affiche)
    check("le tick a simulé ce temps, la semaine d'avant",
          all(dict(lus)[s - 1] == k for s, k in attendu.items()), lus)
    check("les autres semaines gardent la météo du jeu",
          all(affiche[s] == weather.weather_at(42, s - 1).kind for s in affiche if s not in attendu))
    check("la fenêtre météo montre ce temps", ciels)
    check("le rapport de performance aussi", rapports)
    check("les signes annoncent la pluie imposée, jamais autre chose au milieu du sec",
          "Pluie prolongée" in signes[8] and all(signes[s] <= {"Sécheresse"} for s in range(3, 7)),
          signes)


def test_vent():
    """Le sec, la pluie et le gel n'ont pas de vent à eux : le leur ne se distingue de celui du
    jeu que les semaines où le ciel aurait soufflé. On impose donc du sec sur un coup de vent."""
    print("\n[C] le vent, une semaine où le ciel aurait soufflé")
    graine, semaine = next((g, w) for g in GRAINES for w in range(1, 12)
                           if wind.wind_at(g, w) != wind.wind_at(g, w, GENRES["sec"]))
    srv = SimServer()
    srv.cmd_init({"seed": graine, "config": "smoke", "temps_impose": {str(semaine + 1): "sec"}})
    souffles, vrai = {}, boucle.wind_at

    def note(seed, week, event=None):
        souffles[week] = vrai(seed, week, event)
        return souffles[week]
    boucle.wind_at = note
    try:
        for _ in range(semaine):
            snap = srv.cmd_step_week({})["snapshot"]
    finally:
        boucle.wind_at = vrai
    calme = wind.wind_at(graine, semaine, GENRES["sec"])
    detail = f"graine {graine}, semaine {semaine}"
    check("le tick souffle comme par temps sec", souffles[semaine] == calme, detail)
    check("le snapshot aussi", snap["weather"]["wind"]["force"] == calme.force, detail)


def test_lecteurs():
    print("\n[C] les lecteurs à part")
    srv = SimServer()
    srv.cmd_init({"seed": 42, "config": "smoke"})
    gs = srv.engine.game_state
    eco = gs["eco"][gs["tiles"][0].tile_id]
    # Une semaine où le ciel de la graine ne donne ni pluie ni sécheresse : la réponse ne
    # peut venir que du temps imposé.
    semaine = next(w for w in range(20, 40) if weather.weather_at(42, w).kind == "Beau temps")
    lecteurs = {   # chaque appel lit la météo de `semaine`
        "la tonne": (tonne, semaine, lambda: tonne.tick_tonnes({**gs, "tonnes": {}})),
        "l'arrosoir à la rivière": (eau_arrosoir, semaine + 1,
                                    lambda: eau_arrosoir.riviere_gelee(gs)),
        "le jardinier automate": (repiquage, semaine,
                                  lambda: repiquage.nuit_min(gs, semaine, eco, 0, 0)),
        "le champignon": (champignon_role, semaine + 1,
                          lambda: champignon_role.semaine_pluvieuse(gs, semaine)),
    }
    for genre in ("pluie", "sec"):
        gs["temps_impose"] = {semaine: genre}
        for nom, (module, week, appel) in lecteurs.items():
            gs["week"], lus = week, []
            vrai = _espionne(module, lus)
            try:
                appel()
            finally:
                module.weather_state = vrai
            check(f"{nom} voit : {genre}", dict(lus).get(semaine) == GENRES[genre].kind, lus)


# --- D. ce que fait le temps imposé --------------------------------------------
def test_effets():
    print("\n[D] il gèle, et il ne pleut pas")
    _, nue = build_banc_tile("NUE", "terre", 4, 4)
    froid = {}
    for g in GRAINES:
        for w in range(1, 10):
            _, t_air, nebul = weather.weather_state(g, w, GENRES["gel"])
            froid[g, w] = t_min_nuit_at(nue, 1, 1, t_air, nebul)
    check("gel : sous zéro la nuit sur terre nue, semaines 1 à 9 du moteur [3 graines]",
          max(froid.values()) < 0.0, max(froid.items(), key=lambda x: x[1]))
    # Relève des vivaces ③ : la force est passée de 1,0 à 1,6 pour que les feuilles brûlent.
    check("gel : une terre nue descend sous −12 °C, semaines 1 et 2 affichées [3 graines]",
          max(t_min_nuit_at(nue, 1, 1, *weather.weather_state(g, w, GENRES["gel"])[1:])
              for g in GRAINES for w in (52, 53)) < -12.0)
    check("une gelée seule n'annonce pas un hiver terrible", not ciel.ciel_semaine(
        42, 13, impose=annonce({"temps_impose": {w: "gel" if w == 14 else "beau"
                                                 for w in range(1, 53)}})).signe_compose)
    check("sec : pas une goutte, la bruine de fond est tarie",
          BASE_RAIN + PLUIE_APPORT[GENRES["sec"].kind] <= 0.0)
    check("sec, pluie, vent et beau temps n'annoncent pas un hiver terrible",
          all(GENRES[g].intensity < ciel.SEUIL_SEVERE for g in ("sec", "pluie", "vent", "beau")))
    dangers = [bool(ciel.ciel_semaine(42, 13, impose=annonce(
        {"temps_impose": {w: "canicule" if w in chaudes else "beau" for w in range(1, 53)}}
    )).signe_compose) for chaudes in ((14,), (14, 15))]
    check("une canicule seule non plus ; deux semaines de suite, si", dangers == [False, True])
    chaud = {weather.weather_state(g, w, GENRES["canicule"])[1]
             - weather.weather_state(g, w, GENRES["beau"])[1] for g in GRAINES for w in range(1, 53)}
    check("canicule : 7 °C de plus que le beau temps, toute l'année [3 graines]",
          max(abs(ecart - 7.0) for ecart in chaud) < 1e-9)
    check("vent : un coup de vent, quelle que soit la semaine [3 graines]",
          min(wind.wind_at(g, w, GENRES["vent"]).force for g in GRAINES for w in range(1, 53)) > 0.9)


def main() -> int:
    test_option()
    test_fonctions()
    test_pont_et_tick()
    test_vent()
    test_lecteurs()
    test_effets()
    print(f"\n[test_temps_impose] {'PASS' if all(_results) else 'FAIL'} — "
          f"{sum(_results)}/{len(_results)} checks verts")
    return 0 if all(_results) else 1


if __name__ == "__main__":
    sys.exit(main())
