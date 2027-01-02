"""
SYMBIOSE — tests/test_mesures_sous_sol.py
La page « sous-sol » (rapports courts ②) : `tools/simserver/sous_sol_mesures.py`,
`sous_sol_page.py`, et `tools/comparer_parties.py`.

1. Lire sans écrire : l'empreinte de TOUT l'état du jeu (plantes, champs, cellules du
   sous-sol, caches compris) est la même avant et après un relevé, saison finie ou non.
2. Compter juste : au serveur, une plante assoiffée, une noyée, une pourpre et une parcelle
   bêchée posées à la main changent les comptes de un, et de un seulement.
3. Les racines des arbres : la part sous l'allée et chez la voisine, refaite autrement.
4. Ne jamais échouer : partie pas commencée, jardin sans plante, arbre sans sous-sol.
5. La page : 160 ans fabriqués, plus chargés qu'une vraie partie, tiennent sous 4 Ko ; elle se
   refait du seul JSON ; elle dit l'automate.
6. Comparer deux parties : moyennes, étendues, années communes, écarts de conditions.

Lancement : `python3 -m tests.test_mesures_sous_sol` depuis `data/code/`.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from types import SimpleNamespace as NS

from fields.sous_sol.reseaux import couper
from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.physiologie import forme_de_vie
from tools.comparer_parties import comparer
from tools.simserver.chronique_resume import ARBRES
from tools.simserver.server import SimServer
from tools.simserver.sous_sol_mesures import COLONNES, DURABLES, MesuresSousSol
from tools.simserver.sous_sol_page import MESURES, SAISONS, page, series

ECHECS = []


def check(nom, ok, detail=""):
    print(("  ok   " if ok else "  ÉCHEC ") + nom + ("" if ok else f" — {detail}"))
    if not ok:
        ECHECS.append(nom)


def _serveur(config, semaines, **options):
    srv = SimServer()
    assert srv.cmd_init({"config": config, "seed": 42, **options}).get("ok")
    for _ in range(semaines):
        assert srv.cmd_step_week({}).get("ok")
    return srv


def empreinte(racine) -> str:
    """Tout ce qu'on atteint depuis `racine`, attributs privés et caches compris, dans l'ordre
    où on le trouve. Un objet déjà vu se note par son rang : ni l'adresse ni le nombre de
    références ne comptent, seul le contenu compte."""
    h, rangs, pile = hashlib.sha256(), {}, [racine]
    while pile:
        x = pile.pop()
        if x is None or isinstance(x, (bool, int, float, str, bytes, type)):
            h.update(repr(x).encode())
            continue
        if id(x) in rangs:
            h.update(b"#%d" % rangs[id(x)])
            continue
        rangs[id(x)] = len(rangs)
        h.update(type(x).__name__.encode())
        if isinstance(x, dict):
            pile += [y for kv in x.items() for y in kv]
        elif isinstance(x, (list, tuple)):
            h.update(b"%d" % len(x))
            pile += x
        elif isinstance(x, (set, frozenset)):
            h.update(repr(sorted(map(repr, x))).encode())
        elif not callable(x):
            pile += [vars(x)] if hasattr(x, "__dict__") else []
            pile += [getattr(x, nom, None) for cls in type(x).__mro__
                     for nom in getattr(cls, "__slots__", ()) if nom != "__dict__"]
    return h.hexdigest()


def test_lire_sans_ecrire():
    srv = _serveur("full", 6)
    gs = srv.engine.game_state
    avant = empreinte(gs)
    check("l'empreinte est stable", empreinte(gs) == avant)
    hors = len(gs["sous_sol"]["hors"])
    # Une plante qui grandit sans que le tick soit repassé : `racines_de` referait sa liste.
    arbre = next(p for t in gs["tiles"] for p in t.plants
                 if forme_de_vie(p.plant_class) == "arbre")
    arbre.x_cm += 1.0
    avant = empreinte(gs)
    srv._mesures.apres_tick(srv.engine, automate=False)      # milieu de saison
    gs["week"] = 14                                          # la semaine 13 finit le printemps
    avant_fin = empreinte(gs)
    srv._mesures.apres_tick(srv.engine, automate=False)
    srv._mesures.brut(srv.engine)
    check("fin de saison relevée", srv._mesures.brut(srv.engine)["releves"][0]["saison"]
          == "printemps")
    check("rien n'a changé, à la fin de la saison", empreinte(gs) == avant_fin)
    gs["week"] = 16
    check("rien n'a changé, en milieu de saison", empreinte(gs) == avant, "état modifié")
    check("aucune cellule créée", len(gs["sous_sol"]["hors"]) == hors)
    arbre.x_cm += 1.0
    check("l'empreinte voit un changement d'un centimètre", empreinte(gs) != avant)


def _total(releve, cle):
    return sum(t[cle] for t in releve["tuiles"].values())


def test_comptes():
    srv = _serveur("full", 8)
    gs, engine = srv.engine.game_state, srv.engine
    tuile = next(t for t in gs["tiles"] if t.tile_id == "S")
    eco = gs["eco"]["S"]
    vivantes = [p for p in tuile.plants if p.is_alive]

    def relever():
        mesures = MesuresSousSol(engine, "full")
        mesures.apres_tick(engine, automate=False)
        return mesures.brut(engine)["releves"][-1]

    # Une plante en bonne santé sert trois fois, chaque fois rendue à son état.
    p = next(p for p in vivantes if p.eau_recue == 1.0 and p.phosphore_memoire
             and p.phosphore_memoire[0] >= 0.99 and p.embolie == 0.0
             and p.asphyxie_memory == 0.0)
    temoin = relever()
    for nom, attribut, valeur, comptes in (
            ("assoiffée", "eau_recue", 0.2, ("soif",)),
            ("noyée", "asphyxie_memory", 0.95, ("etouffent",)),
            ("pourpre, terre froide, signe plein", "phosphore_memoire", (0.3, 0.9),
             ("pourpres", "pleins", "froid")),
            ("pourpre, terre pauvre, signe léger", "phosphore_memoire", (0.5, 0.5),
             ("pourpres",)),
            ("sans mémoire du phosphore : plus comptée en feuilles", "phosphore_memoire", None,
             ())):
        sain = getattr(p, attribut)
        setattr(p, attribut, valeur)
        neuf = relever()
        setattr(p, attribut, sain)
        ecarts = {k: neuf["tuiles"]["S"][k] - temoin["tuiles"]["S"][k]
                  for k in ("soif", "etouffent", "pourpres", "pleins", "froid")}
        check(f"une plante {nom}", ecarts == {k: int(k in comptes) for k in ecarts}, ecarts)
        check("  les autres tuiles n'ont pas bougé",
              all(neuf["tuiles"][t] == temoin["tuiles"][t] for t in neuf["tuiles"] if t != "S"))
    check("plante sans mémoire : une de moins en feuilles",
          neuf["tuiles"]["S"]["en_feuilles"] == temoin["tuiles"]["S"]["en_feuilles"] - 1)
    check("pire semaine : la part de la semaine relevée",
          temoin["tuiles"]["S"]["pire"]["soif"]
          == round(temoin["tuiles"]["S"]["soif"] / temoin["tuiles"]["S"]["plantes"], 3))

    # La bêche : la parcelle quitte les intactes, sans réseau ; un an plus tard, autre tranche.
    n = temoin["reseaux"]["jamais"]["parcelles"]
    check("toutes les parcelles sont comptées", n == sum(e.rows * e.cols
                                                       for e in gs["eco"].values()), n)
    couper(eco, 3, 3)
    beche = relever()["reseaux"]
    check("une parcelle bêchée, comptée à part", beche["jamais"]["parcelles"] == n - 1
          and beche["moins_de_3_mois"] == {"parcelles": 1, "racines": [0.0, 0.0],
                                           "bois": [0.0, 0.0], "humus": [0.0, 0.0],
                                           "parasite": [0.0, 0.0]}, beche)
    for semaines, tranche in ((12, "moins_de_3_mois"), (13, "3_a_12_mois"),
                              (51, "3_a_12_mois"), (52, "plus_d_un_an")):
        eco.coupes[3][3] = semaines
        check(f"bêchée il y a {semaines} semaines : {tranche}",
              set(relever()["reseaux"]) == {"jamais", tranche})
    eco.coupes[3][3] = 0
    assert srv.cmd_step_week({}).get("ok")
    check("le tick ajoute une semaine à `coupes`", eco.coupes[3][3] == 1, eco.coupes[3][3])

    # La relève : un pied posé à l'ouverture qui meurt, un jeune qui naît.
    mesures = MesuresSousSol(engine, "full")
    avant = mesures.brut(engine)["conditions"]["posees"]
    thym = next(q for q in tuile.plants if q.is_alive and q.plant_class.name == "Thym")
    tuile.plants.remove(thym)
    jeune = tuile.add_plant(PERENNIAL_CATALOGUE["thym"] if "thym" in PERENNIAL_CATALOGUE
                            else PLANT_CATALOGUE["thym"], 10, 14)
    mesures.apres_tick(engine, automate=True)
    brut = mesures.brut(engine)
    pieds, jeunes, poses, vieux = brut["releves"][-1]["releve"]["thym"]
    check("thym : un posé de moins, un jeune de plus",
          jeune is not None and (pieds, jeunes, poses) == (avant["thym"], 1, avant["thym"] - 1),
          (pieds, jeunes, poses, avant["thym"]))
    check("semaine d'automate comptée", (brut["conditions"]["semaines"],
                                        brut["conditions"]["semaines_automate"]) == (1, 1))
    annuelles = [c for c in brut["releves"][-1]["releve"]
                 if forme_de_vie((PLANT_CATALOGUE.get(c) or PERENNIAL_CATALOGUE[c]))
                 not in DURABLES]
    check("aucune annuelle dans la relève", not annuelles, annuelles)


def test_arbres_du_bord():
    """La part hors tuile, refaite depuis `root_plots` : les mêmes poids, une autre route."""
    srv = _serveur("full", 3)
    gs = srv.engine.game_state
    releve = srv._mesures.brut(srv.engine)["releves"][-1]
    arbres = [dict(zip(COLONNES["arbres"], a)) for a in releve["arbres"]]
    check("tous les arbres debout y sont", len(arbres) == sum(
        p.is_alive and forme_de_vie(p.plant_class) == "arbre"
        for t in gs["tiles"] for p in t.plants), len(arbres))
    from constants import PLOT_CM
    ecarts, k = [], 0
    for t in gs["tiles"]:
        for p in t.plants:
            if not p.is_alive or forme_de_vie(p.plant_class) != "arbre":
                continue
            a, k = arbres[k], k + 1
            sol, eco, dehors = gs["eco"][t.tile_id].sous_sol.sous_sol, gs["eco"][t.tile_id], 0.0
            for cellule, poids in p._racines[1]:
                ligne, colonne = sol.monde[cellule]
                x, y = (colonne + 0.5) * PLOT_CM, (ligne + 0.5) * PLOT_CM
                if not (t.origin_x_cm <= x < t.origin_x_cm + eco.cols * PLOT_CM
                        and t.origin_y_cm <= y < t.origin_y_cm + eco.rows * PLOT_CM):
                    dehors += poids
            ecarts.append(abs(a["allee"] + a["voisine"] + a["ceinture"] - dehors))
    check("racines hors de la tuile, par les coordonnées", max(ecarts) < 0.002, max(ecarts))
    check("au moins un arbre a des racines dehors", any(a["voisine"] > 0.05 for a in arbres))


def test_jamais_en_panne():
    vide = SimServer()
    vide.cmd_init({"config": "smoke", "seed": 42})
    rep = vide.cmd_perf_report({})["sous_sol"]
    check("partie pas commencée : une page, sans erreur", "aucune semaine" in rep["texte"])
    srv = _serveur("smoke", 60)
    rep = srv.cmd_perf_report({})
    check("smoke, un an et huit semaines : la page s'arrête à l'été fini",
          "DÉTAIL : été de l'an 1\n" in rep["sous_sol"]["texte"], rep["sous_sol"]["texte"][:300])
    check("cinq relevés, le dernier en cours", [r.get("en_cours", False) for r in
          rep["sous_sol"]["brut"]["releves"]] == [False] * 4 + [True])
    check("rapport sérialisable", json.loads(json.dumps(rep["sous_sol"])) is not None)
    gardees = srv._mesures._releves
    check("les saisons finies sont gardées serrées, et rendues entières (D206 g)",
          len(gardees) == 4 and sum(map(len, gardees)) < 4096
          and all(list(r) == list(rep["sous_sol"]["brut"]["releves"][-1])[:-1]
                  for r in rep["sous_sol"]["brut"]["releves"][:4]),
          [len(r) for r in gardees])
    texte = _serveur("tourbiere", 2).cmd_perf_report({})["sous_sol"]["texte"]
    check("banc sans plante : des tirets",
          any(l.strip().startswith("- | ont soif") for l in texte.splitlines()), texte)
    # Sans sous-sol ni racines posées : l'arbre est là, sa part de racines est inconnue.
    srv = _serveur("full", 0)
    eco = srv.engine.game_state["eco"]["S"]
    eco.sous_sol = None
    mesures = MesuresSousSol(srv.engine, "full")
    mesures.apres_tick(srv.engine, automate=False)
    a = mesures.brut(srv.engine)
    check("sans sous-sol : parts inconnues, page rendue",
          all(x[3] is None for x in a["releves"][-1]["arbres"]) and page(a))


# --- La page -------------------------------------------------------------------------------
def fabriquer(annees=160, graine=42, decalage=0.0, automate=0, commit="1bdc3c23") -> dict:
    """Une partie fabriquée, plus chargée qu'une vraie : 950 plantes, toutes les espèces
    durables vivantes sauf une, des vivaces de 14 ans, des arbres centenaires, les quatre
    tranches de bêche. `decalage` monte la soif et l'eau, rien d'autre."""
    durables = sorted(cle for d in (PLANT_CATALOGUE, PERENNIAL_CATALOGUE)
                      for cle, cls in d.items() if forme_de_vie(cls) in DURABLES)
    sols = {"NO": "argile argile argile", "N": "terre terre argile", "NE": "sable sable roche",
            "O": "terre terre roche", "E": "argile argile argile", "SO": "sable terre argile",
            "S": "terre terre argile", "SE": "argile argile sable"}
    tuiles = {nom: {"terre": sol.split(), "mare": nom == "NE", "parcelles": 121}
              for nom, sol in sols.items()}

    def pieds(i, cle, an):
        if i == 3:
            return [0, 0, 0, 0.0]
        n = {"ortie": 380, "bambou": 0}.get(cle, 10 + i // 3)
        return [n, n // 3, i % 4, min(an, 180.0 if cle in ARBRES else 14.0)]

    def releve(an, rang, saison):
        part = 0.5 + decalage + (an % 7) / 20
        return {
            "an": an, "saison": saison, "semaine": 52 * (an - 1) + 13 * (rang + 1),
            "semaines": 13, "plantes": 950, "especes": 53, "premiere": ["ortie", 380],
            "releve": {e: pieds(i, e, an) for i, e in enumerate(durables)},
            "tuiles": {nom: {"plantes": 1300, "soif": round(1300 * part / 2), "etouffent": 130,
                             "en_feuilles": 1200, "pourpres": 480, "pleins": 240, "froid": 120,
                             "pire": {"soif": 1.0, "etouffent": 0.5}, "eau": [part, 1.0, 1.2],
                             "azote": [1.2, 1.1, 1.0], "phosphore": [1.3, 1.1, 1.0]}
                       for nom in tuiles},
            "pire_hors_mare": {"soif": 1.0, "etouffent": 0.5},
            "reseaux": {t: {"parcelles": 300, **{n: [1.0, 0.62] for n in (
                "racines", "bois", "humus", "parasite")}} for t in (
                "jamais", "moins_de_3_mois", "3_a_12_mois", "plus_d_un_an")},
            "arbres": [["noisetier", "NO", 150.0, 0.12, 0.24, 0.11, "dessechee", "sec", "N",
                        0.45]] * 40}

    releves = [releve(an, rang, saison) for an in range(1, annees + 1)
               for rang, saison in enumerate(("printemps", "ete", "automne", "hiver"))]
    releves[0]["semaines"] = 4                    # le jardin s'ouvre en semaine 10
    return {"conditions": {"graine": graine, "monde": "full", "commit": commit,
                           "date": "2026-12-30 11:05", "semaine_depart": 10,
                           "semaines": 52 * annees - 9, "semaines_automate": automate,
                           "posees": {e: 2 for e in durables}, "tuiles": tuiles},
            "colonnes": COLONNES,
            "releves": releves}


def test_page():
    brut = fabriquer(162, automate=7000)
    texte = page(brut)
    octets = len(texte.encode("utf-8"))
    print(f"  page fabriquée : {octets} octets")
    check("162 ans sous 4 Ko", octets <= 4096, octets)
    tableau = [l.split(" | ")[0].split() for l in texte.splitlines() if " | " in l]
    ans = ["1", "5", *map(str, range(10, 161, 10)), "162"]
    check("années 1, 5, 10, puis tous les dix ans, et la dernière", tableau[0] == ans, tableau[0])
    check("une ligne par mesure, une valeur par année",
          len(tableau) == sum(m[3] for m in MESURES) + 1 and {len(l) for l in tableau} == {len(ans)})
    check("l'automate est dit", "7000 semaines sur 8415" in texte.splitlines()[1], texte[:200])
    check("sans automate, c'est dit aussi", "automate éteint" in page(fabriquer(3)))
    check("en-tête : graine, monde, commit", all(m in texte.splitlines()[0] for m in (
        "graine 42", "monde full", "1bdc3c23")))
    check("refaite à l'identique depuis le JSON", page(json.loads(json.dumps(brut))) == texte)
    check("l'espèce disparue est nommée", f"disparues : " in texte
          and "disparues : aucune" not in texte)
    court = fabriquer(1)
    court["releves"] = court["releves"][:1]
    court["releves"][0].update(en_cours=True, semaines=4)
    check("quatre semaines de printemps : la page le dit",
          "printemps de l'an 1 [4 semaines]" in page(court), page(court)[:400])


def test_comparer():
    vide = {"annees": [{"an": an, "morts": {"thym": {"ombre": 2, "froid": 1}},
                        "morts_jeunes": {"thym": {"ombre": 1}}, "levees": {"thym": 4}}
                       for an in range(1, 13)]}

    def partie(**options):
        return json.loads(json.dumps({"chronique": vide, "sous_sol": fabriquer(**options)}))

    avant = [partie(annees=12, graine=g, decalage=d) for g, d in ((42, 0.0), (7, 0.1))]
    apres = [partie(annees=25, graine=42, automate=300, commit="abcdef01")]
    texte = comparer(avant, apres)
    lignes = {l.split(" | ")[0].strip("| "): [c.strip(" |") for c in l.split(" | ")[1:]]
              for l in texte.splitlines() if l.startswith("| ")}
    check("années communes seulement, la dernière comprise", lignes["mesure"] == [
        f"an {an}, {quand}" for an in (1, 5, 10, 12) for quand in ("avant", "après")],
        lignes["mesure"])
    # L'eau du haut de l'an 1, à la main : 0,5 + 1/20, et 0,1 de plus dans la graine 7.
    check("moyenne et étendue ; une partie seule le dit",
          lignes["eau du haut, % de la réserve, hors mare"][:2] == ["60 [55 à 65]", "55 [n=1]"],
          lignes["eau du haut, % de la réserve, hors mare"])
    check("écarts de conditions", {k: lignes[k][-1] for k in (
        "graine", "monde", "commit", "semaines jouées", "dont avec l'automate")} == {
        "graine": "DIFFÉRENT", "monde": "pareil", "commit": "DIFFÉRENT",
        "semaines jouées": "DIFFÉRENT", "dont avec l'automate": "DIFFÉRENT"}, texte[:900])
    check("mêmes parties : tout est pareil", "DIFFÉRENT" not in comparer(avant, avant))
    check("morts et levées, jusqu'à la dernière année finie partout",
          (lignes["levées"][0], lignes["morts"][0], lignes["dont moins d'un an"][1])
          == ("48 [48 à 48]", "36 [36 à 36]", "12 [n=1]"), lignes["morts"])
    check("par terre de surface : les trois, sans la mare",
          all(f"{sol} : ont soif" in lignes for sol in ("argile", "terre", "sable")))
    check("le pourpre se lit aux quatre saisons",
          {f"pourpres_{s}" for s in SAISONS} <= {m[0] for m in MESURES}
          and "printemps/été/automne/hiver : 40/40/40/40 %" in page(fabriquer(2)))
    check("chaque valeur porte sa limite", all(
        "[" in c or c == "-" for nom, cs in lignes.items()
        if nom in {m[1].strip() for m in MESURES} for c in cs))


if __name__ == "__main__":
    test_lire_sans_ecrire()
    test_comptes()
    test_arbres_du_bord()
    test_jamais_en_panne()
    test_page()
    test_comparer()
    print("ÉCHECS :", ECHECS if ECHECS else "aucun")
    raise SystemExit(1 if ECHECS else 0)
