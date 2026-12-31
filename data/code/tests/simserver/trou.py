"""
SYMBIOSE — tests/simserver/trou.py
Section 38 : ce que le TROU laisse voir (lire sous terre ③, EX-43, protocole 0.6.64) et la
forme de `trous` et de `tas_de_terre` (petits correctifs ④ à ④ c, 0.6.69) ; les gestes eux-mêmes
sont dans `test_trou_beche.py` et `test_tas_de_terre.py`.

  - une terre fermée ne se lit pas, même au fond de la mare d'ouverture ; une cible fausse non plus ;
  - `creuser` joint la coupe à sa réponse et note le trou ; rien quand il est refusé ou qu'il vise
    la ceinture ;
  - trois terres, trois coupes ; aucune racine dans la roche ;
  - un arbre de la tuile voisine a des racines jusqu'au fond, un fraisier aucune, une mâche à peine ;
  - l'eau est celle des champs `eau_*`, « gorgé » suit les seuils des racines ;
  - creuser garde les fils, bêcher les coupe ; lire ne change rien.
"""
import json

from fields.sous_sol.eau import capacite_champ, etages_dessous
from fields.sous_sol.fiches_reseaux import FICHES
from plants import PLANT_CATALOGUE
from sim.mare_initiale import MARE_FOND
from tools.simserver.server import SimServer

from .harness import check

# Graine 42 : ce qu'il y a sous ces trois tuiles, écrit à la main.
TERRES = {"NE": ["sable", "sable", "roche"], "E": ["argile"] * 3, "O": ["terre", "terre", "roche"]}
ETAGES = ("eau_haut", "eau_milieu", "eau_fond")


def _creuser(srv, **cible) -> dict:
    return srv.cmd_action({"verb": "creuser", "target": cible, "params": {}})["result"]


def _coupe(srv, tuile, r, c) -> dict:
    return srv.cmd_coupe({"tile": tuile, "r": r, "c": c})


def _verifie_fermee(srv, gs) -> None:
    ferme = {"ok": True, "coupe": None, "refus": "terre_fermee"}
    check("parcelle jamais creusée : refusée", _coupe(srv, "O", 3, 3) == ferme)
    check("le fond de la mare, un creux que personne n'a creusé : refusé aussi",
          _coupe(srv, "NE", *MARE_FOND[0]) == ferme)
    fausses = ({"tile": "ZZ", "r": 0, "c": 0}, {"tile": "O", "r": 99, "c": 0},
               {"tile": "O", "r": -1, "c": 0}, {"tile": "O", "r": True, "c": 0}, {})
    check("cible fausse : une erreur, le serveur tient",
          all(srv.cmd_coupe(cible)["ok"] is False for cible in fausses))
    refus = _creuser(srv, tile="O", r=3, c=3)
    check("creuser sans bêche en main : refusé, pas de coupe, rien de noté",
          not refus["applied"] and "coupe" not in refus and "trous" not in gs, refus["message"])
    check("la clé `trous` n'est pas au snapshot tant que rien n'est creusé",
          "trous" not in srv.cmd_snapshot({})["snapshot"])


def _verifie_terres(srv, gs) -> None:
    coupes = {}
    for tuile, profil in TERRES.items():
        fait = _creuser(srv, tile=tuile, r=3, c=3)
        coupes[tuile] = fait["coupe"]
        check(f"{tuile} : la coupe jointe au geste est celle de la commande, sur la bonne terre",
              fait["applied"] and fait["coupe"] == _coupe(srv, tuile, 3, 3)["coupe"]
              and [e["terre"] for e in fait["coupe"]["etages"]] == profil)
    check("sable, argile, terre sur roche : trois coupes différentes",
          len({json.dumps([(e["terre"], e["eau"]) for e in k["etages"]])
               for k in coupes.values()}) == 3)
    check("aucune racine dans la roche", all(
        not e["racines"] for k in coupes.values() for e in k["etages"] if e["terre"] == "roche"))
    champs = {f: srv.cmd_fields({"field": f})["tiles"] for f in ETAGES}
    ecarts = [abs(min(1.0, champs[f][tuile]["values"][3 * gs["eco"][tuile].cols + 3]) - e["eau"])
              for tuile, k in coupes.items() for f, e in zip(ETAGES, k["etages"])]
    check("l'eau est celle des champs `eau_*`, 1 au plus", max(ecarts) < 1e-3, max(ecarts))
    check("les quatre réseaux du moteur, et creuser n'a pas coupé les fils", all(
        k["reseaux"] == {nom: round(gs["eco"][tuile].reseau_au_plot(3, 3, nom), 3)
                         for nom in FICHES} and k["reseaux"]["racines"] > 0.0
        for tuile, k in coupes.items()))
    snap = srv.cmd_snapshot({})["snapshot"]
    ouverts = [t for liste in snap["trous"].values() for t in liste]
    check("le snapshot dit où sont les trous, leur profondeur et leur tas",
          set(snap["trous"]) == set(TERRES) and len(ouverts) == 3
          and all(t[:2] == [3, 3] and 1.0 <= t[2] <= 15.0
                  and abs(t[3] - 3) + abs(t[4] - 3) == 1 and t[5] is False for t in ouverts),
          snap["trous"])
    check("… et où il reste de la terre, combien : ce que chaque trou a rendu",
          {t: [[x[3], x[4], x[2]] for x in v] for t, v in snap["trous"].items()}
          == snap["tas_de_terre"], snap["tas_de_terre"])
    # Une terre haute : le deuxième coup trouve encore de quoi creuser.
    gs["eco"]["O"].altitude.set(3, 3, 20.0)
    avant = gs["trous"]["O"][0][2]
    encore = _creuser(srv, tile="O", r=3, c=3)
    check("creuser deux fois au même endroit : un seul trou, plus profond", encore["applied"]
          and len(gs["trous"]["O"]) == 1 and gs["trous"]["O"][0][2] == avant + 15.0, gs["trous"]["O"])


def _verifie_gorge(srv, gs) -> None:
    """Réserve pleine : l'air passe encore. Gros trous pleins : gorgé, aux trois étages."""
    eco = gs["eco"]["E"]
    k1, k2, m1, m2 = etages_dessous(eco.profil)[:4]
    avant = eco.humidite.data[3][3], eco.mm_milieu[3][3], eco.mm_fond[3][3]
    lus = []
    for eau in ((capacite_champ(eco, 3, 3), k1, k2), (3.0, m1, m2)):
        eco.humidite.data[3][3], eco.mm_milieu[3][3], eco.mm_fond[3][3] = eau
        etages = _coupe(srv, "E", 3, 3)["coupe"]["etages"]
        lus.append([(e["eau"], e["gorge"]) for e in etages])
    eco.humidite.data[3][3], eco.mm_milieu[3][3], eco.mm_fond[3][3] = avant
    check("pleine n'est pas gorgée ; gros trous pleins : gorgée",
          lus == [[(1.0, False)] * 3, [(1.0, True)] * 3], lus)


def _verifie_racines(srv, gs) -> None:
    """Un arbre de la tuile voisine, puis deux herbes plantées là."""
    tuile = next(t for t in gs["tiles"] if t.tile_id == "N")
    fait = _creuser(srv, tile="N", r=0, c=tuile.grid_cols - 1)
    fond = fait["coupe"]["etages"][2]["racines"]
    voisins = [p for p in fond if p["ligneux"] and p["tile"] == "NE"]
    check("un arbre de la tuile voisine a des racines au fond du trou", voisins, fond)
    pieds = {(t.tile_id, p.plant_class.__name__, p.x_cm, p.y_cm)
             for t in gs["tiles"] for p in t.plants if p.is_alive}
    check("… et son identité est celle du snapshot", all(
        (p["tile"], p["species"], p["x_cm"], p["y_cm"]) in pieds for p in fond))

    # Un trou à côté d'un arbre, sur trois étages sans roche, puis deux herbes qui y poussent :
    # la bêche a emporté celles d'avant, et un gros tronc l'aurait arrêtée.
    arbre = next(p for t in gs["tiles"] if t.tile_id == "S" for p in t.plants
                 if p.is_alive and getattr(p.plant_class, "ligneux", False))
    r, c = arbre.position
    r = r - 1 if r > 0 else r + 1
    gs["eco"]["S"].altitude.set(r, c, 20.0)
    fait = _creuser(srv, tile="S", r=r, c=c)
    check("creuser à côté d'un arbre passe", fait["applied"], fait["message"])
    sud = next(t for t in gs["tiles"] if t.tile_id == "S")
    noms = {}
    for cle in ("fraisier", "mache"):
        herbe = sud.add_plant(PLANT_CATALOGUE[cle], r, c)
        herbe.current_stage = 1
        noms[cle] = herbe.plant_class.__name__
    etages = _coupe(srv, "S", r, c)["coupe"]["etages"]
    haut, _, fond = [{p["species"]: p["densite"] for p in e["racines"]} for e in etages]
    bois = arbre.plant_class.__name__
    check("un fraisier a des racines en haut, aucune au fond",
          noms["fraisier"] in haut and noms["fraisier"] not in fond, (haut, fond))
    check("une mâche y descend à peine : moins de la moitié de l'arbre",
          noms["mache"] in haut and fond.get(noms["mache"], 0.0) < 0.5 * fond[bois], fond)
    check("trois plantes au plus par étage, la plus dense d'abord", all(
        len(e["racines"]) <= 3 and [p["densite"] for p in e["racines"]]
        == sorted((p["densite"] for p in e["racines"]), reverse=True) for e in etages))


def _verifie_gestes(srv, gs) -> None:
    def etat() -> str:
        return json.dumps([srv.cmd_snapshot({})["snapshot"][k] for k in (
            "plants", "player", "altitude", "eau_haut", "trous", "traces_sol")]
            + [srv.cmd_fields({"field": f})["tiles"] for f in (*ETAGES, "reseau_racines")])
    avant = etat()
    for _ in range(3):
        _coupe(srv, "O", 3, 3)
    check("lire ne change ni la terre, ni les plantes, ni la Vigueur", etat() == avant)
    srv.cmd_action({"verb": "becher", "target": {"tile": "O", "r": 3, "c": 3}, "params": {}})
    check("une terre bêchée n'a plus de fils",
          set(_coupe(srv, "O", 3, 3)["coupe"]["reseaux"].values()) == {0.0})
    trous = json.dumps(gs["trous"])
    lisiere = _creuser(srv, cote=1)
    check("creuser dans la ceinture : ni coupe ni trou",
          "coupe" not in lisiere and json.dumps(gs["trous"]) == trous, lisiere["message"])
    avant = _coupe(srv, "E", 3, 3)["coupe"]
    srv.cmd_step_week({})
    apres = _coupe(srv, "E", 3, 3)["coupe"]
    check("une semaine après, le trou se lit encore, et la terre a changé",
          apres is not None and apres != avant
          and {t: [x[:2] for x in v] for t, v in gs["trous"].items()}
          == {t: [x[:2] for x in v] for t, v in json.loads(trous).items()})


def test_trou_pont():
    print("[ce que le trou laisse voir — lire sous terre ③, 0.6.64]")
    srv = SimServer()
    check("coupe avant init : une erreur", srv.cmd_coupe({"tile": "O", "r": 0, "c": 0})["ok"] is False)
    srv.cmd_init({"seed": 42, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    for _ in range(4):
        srv.cmd_step_week({})
    _verifie_fermee(srv, gs)
    assert srv.cmd_saisir_outil({"outil": "beche"})["result"]["applied"]
    _verifie_terres(srv, gs)
    _verifie_gorge(srv, gs)
    _verifie_racines(srv, gs)
    _verifie_gestes(srv, gs)
