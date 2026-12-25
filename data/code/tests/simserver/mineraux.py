"""
SYMBIOSE — tests/simserver/mineraux.py
Section 35 : la NOURRITURE à trois étages au pont (nourriture et racines ④, protocole 0.6.55).

Champs `n_milieu`, `n_fond`, et de même `p_`, `k_` ; `plants[].racines_etages` ;
`plants[].cause_pourpre` et ses phrases ; le gène `profondeur_racines`. On vérifie la forme
et la valeur contre l'état du moteur, puis qu'un coup de bêche ne touche que le dessus (EX-21).
"""
from fields.sous_sol import etages_de, racines_de
from sim.semiologie import cause_pourpre
from sim.signes_corpus import VOIX_POURPRE
from tools.simserver.genes_pont import TABLE_CARACTERES
from tools.simserver.mineraux_pont import CHAMPS_MINERAUX
from tools.simserver.server import SimServer

from .harness import check

# Leur place dans l'état du moteur, écrite ici à la main : la table du pont est ce qu'on teste.
PLACES = {"n_milieu": (0, 0), "p_milieu": (0, 1), "k_milieu": (0, 2),
          "n_fond": (1, 0), "p_fond": (1, 1), "k_fond": (1, 2)}


def _champs(srv) -> dict:
    return {f: srv.cmd_fields({"field": f})["tiles"] for f in PLACES}


def _verifie_champs(srv, gs) -> None:
    registre = srv.cmd_fields({})["fields"]
    check("les six champs au registre de `fields`, une fois chacun",
          set(CHAMPS_MINERAUX) == set(PLACES) and all(registre.count(f) == 1 for f in PLACES))
    champs = _champs(srv)
    check("chacun est celui du moteur, tuile par tuile et rang par rang", all(
        champs[f][tid]["values"] == [round(x, 4) for rang in eco.mineraux[e][m] for x in rang]
        and (champs[f][tid]["rows"], champs[f][tid]["cols"]) == (eco.rows, eco.cols)
        for f, (e, m) in PLACES.items() for tid, eco in gs["eco"].items()))
    check("les six ne disent pas la même chose",
          len({tuple(champs[f]["S"]["values"]) for f in PLACES}) == 6)


def _verifie_beche(srv) -> None:
    """EX-21 : la même parcelle, juste avant et juste après le coup de bêche."""
    def lire(noms) -> list:
        return [srv.cmd_fields({"field": f})["tiles"]["O"]["values"] for f in noms]

    dessous, dessus = ("eau_milieu", "eau_fond", *PLACES), ("structure_sol", "microbiome")
    avant = lire(dessous), lire(dessus)
    assert srv.cmd_saisir_outil({"outil": "beche"})["result"]["applied"]
    fait = srv.cmd_action({"verb": "becher", "target": {"tile": "O", "r": 3, "c": 3},
                           "params": {}})["result"]
    apres = lire(dessous), lire(dessus)
    i = 3 * srv.engine.game_state["eco"]["O"].cols + 3
    check("bêcher tasse le haut et tue sa vie", fait["applied"] and all(
        neuf[i] < vieux[i] for vieux, neuf in zip(avant[1], apres[1])), fait.get("message"))
    check("… ni l'eau ni les minéraux du dessous ne bougent (EX-21)", apres[0] == avant[0])


def _verifie_racines(vivantes: list, sous_sol) -> None:
    parts = [d["racines_etages"] for d, _, _ in vivantes]
    check("`racines_etages` : trois parts, somme 1, pour toutes",
          all(len(p) == 3 and min(p) >= 0.0 and abs(sum(p) - 1.0) < 2e-4 for p in parts))
    # Toutes les racines dans des terres de même profondeur : la répartition de la plante,
    # telle que l'eau et la nourriture la lisent.
    lus = {}
    for d, p, eco in vivantes:
        profondeurs = {sous_sol.etages(cellule) for cellule, _ in racines_de(p, eco)}
        if len(profondeurs) == 1:
            n = profondeurs.pop()
            lus.setdefault(n, []).append(
                d["racines_etages"] == [round(x, 4) for x in etages_de(p)[n]])
        else:
            lus.setdefault("mêlées", []).append(0.0 < d["racines_etages"][0] < 1.0)
    check("celles du moteur, selon la profondeur de la terre", 3 in lus and all(map(all, lus.values())),
          {n: len(bons) for n, bons in lus.items()})


def test_mineraux_pont():
    print("[la nourriture à trois étages au pont — nourriture et racines ④, 0.6.55]")
    srv = SimServer()
    srv.cmd_init({"seed": 7, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    premier = [p for p in srv.cmd_snapshot({})["snapshot"]["plants"] if not p["dead"]]
    check("dès l'ouverture : les racines y sont, personne n'est pourpre",
          all("racines_etages" in p and "cause_pourpre" not in p for p in premier))
    check("chaque plante porte son gène `profondeur_racines`, nommé et rangé au « sol »",
          all("profondeur_racines" in p["genes"] for p in premier if p["genes"])
          and any(p["genes"] for p in premier)
          and TABLE_CARACTERES["unites"]["profondeur_racines"]["libelle"]
          == "profondeur des racines"
          and "profondeur_racines" in dict(TABLE_CARACTERES["groupes"])["sol"])
    _verifie_beche(srv)
    # Jusqu'à fin décembre, la terre est froide. Fin novembre suffisait quand le réseau livrait
    # aussi aux plantes rassasiées ; depuis (DEC-53), le premier automne rougit deux à trois
    # semaines plus tard : 10 pourpres sur 156 fin novembre [graine 7, une partie].
    # Pour mémoire, trente semaines. Depuis que les touffes avancent à leur vraie vitesse, le
    # trèfle et le bambou ne vident plus la terre : 4 pourpres sur 73 à cette date, toutes de
    # froid. Il faut le deuxième automne : 53 sur 134 en semaine 87 [graine 7, une partie].
    # Le moteur seul jusqu'à la veille, puis une semaine par le pont.
    for _ in range(86):
        srv.engine.tick_semaine()
        gs["log"].clear()
    snap = srv.cmd_step_week({})["snapshot"]
    _verifie_champs(srv, gs)

    moteur = {(t.tile_id, p.plant_class.__name__, p.x_cm, p.y_cm): (p, gs["eco"][t.tile_id])
              for t in gs["tiles"] for p in t.plants if p.is_alive}
    vivantes = [(d, *moteur[d["tile"], d["species"], d["x_cm"], d["y_cm"]])
                for d in snap["plants"] if not d["dead"]]
    _verifie_racines(vivantes, vivantes[0][2].sous_sol.sous_sol)
    check("en pot : pas d'étages", all("racines_etages" not in p and "cause_pourpre" not in p
                                       for c in snap["containers"] for p in c["plants"]))
    pourpres = [d for d, _, _ in vivantes
                if any(s["cause"] == "pourpre" for s in d["leaf_symptoms"])]
    check("`cause_pourpre` : sur les pourpres, toutes, et sur elles seules",
          len(pourpres) > 20 and pourpres == [d for d, _, _ in vivantes if "cause_pourpre" in d],
          f"{len(pourpres)} plantes sur {len(vivantes)}")
    check("… celle du moteur, et les deux se rencontrent",
          all(d.get("cause_pourpre") == cause_pourpre(p) for d, p, _ in vivantes)
          and {d["cause_pourpre"] for d in pourpres} == {"froid", "pauvre"})
    check("les phrases viennent de la légende",
          srv.cmd_legende({})["voix_pourpre"] == VOIX_POURPRE)
