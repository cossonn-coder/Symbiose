"""
SYMBIOSE — tests/test_encyclopedie_terre.py
L'encyclopédie raconte la TERRE (lire sous terre ②, exigence EX-42).

  A. Racines : chaque espèce a sa phrase au niveau 2, et le calcul ne la contredit pas.
  B. Réseaux : une fiche par réseau du moteur ; ce qu'elle affirme se relit dans les réglages.
  C. Profondeurs : la fiche dit la même terre que `fields/sous_sol/eau.py`.
  D. Les portes : champignon survolé, réseau cassé, arbre attaqué, trou creusé, première soif.
  E. Au pont : `debug palier3` ouvre tout, aux trois niveaux, avec un nom affiché.

Lancement (depuis data/code/) :  python3 -m tests.test_encyclopedie_terre
"""
from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol.eau import MM_PAR_CM, PART
from fields.sous_sol.fiches_reseaux import BOIS, FICHES, HUMUS, PARASITE, RACINES
from fields.sous_sol.racines_vivantes import racines_possibles
from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from plants.perennials import AppleTree
from sim import maitrise as M
from sim import maitrise_detection as MD
from sim.concept_corpus import FICHES_CONCEPT
from sim.encyclopedie_corpus import FICHES as PLANTES
from sim.encyclopedie_corpus.racines import (A_PART, HOTES_VISIBLES, SANS_RACINES, ou_vont,
                                              phrase_racines)
from sim.engine.racines import HOTES_PARASITES
from sim.maitrise_detection import CONCEPT_PROFONDEURS, detecter, noter_geste
from sim.premieres_fois import RESEAU, SOIF, ligne_premiere
from sim.reseau_encyclo import CLES_RESEAUX, FICHES_RESEAU, cle_reseau
from tools.simserver.maitrise_pont import observer_apres_tick, observer_espece
from tools.simserver.server import SimServer
from tools.simserver.terre_pont import chercher_arbre_attaque

CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
J = "j1"
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _parts(espece) -> tuple:
    return racines_possibles(espece.racines_etages)[3]


def _dement(cle: str, espece, phrase: str) -> list[str]:
    """Ce que la phrase dit et que le calcul contredit, mot à mot."""
    haut, milieu, fond = _parts(espece)
    dit = {
        "aucune ne va au fond": fond == 0.0,
        "vont jusqu'au fond": 0.0 < fond < 0.15,
        "une partie va jusqu'au fond": 0.10 <= fond < 0.15,
        "une bonne part va jusqu'au fond": fond >= 0.15,
        "racines sont courtes": haut > 0.7 and fond == 0.0,
        "surtout dans le haut": haut > 0.6,
        "sont profondes": haut < 0.5 and fond >= 0.15,
        "plus de la moitié": milieu + fond > 0.5,
        "La moitié": 0.49 <= milieu + fond <= 0.51,
        "Près de la moitié": 0.45 <= milieu + fond < 0.5,
        "se partagent entre le haut et le milieu": abs(haut - milieu) < 0.1,
        "ne nourrissent pas les champignons": espece.family in RACINES.non_hotes,
        "Sa touffe avance": espece.vitesse_touffe_cm > 0.0,
        "passe sous les allées": espece.vitesse_touffe_cm > 0.0 and espece.passe_sous_allee,
        "leurs chapeaux sortent": bool({espece.family, espece.name} & {
            h for e in REGISTRE_FONGIQUE.values() if e.reseau == "racines" for h in e.hotes}),
        "l'aident à en trouver": espece.family not in RACINES.non_hotes,
    }
    faux = [mots for mots, vrai in dit.items() if mots in phrase and not vrai]
    # Et ce qu'elle doit dire quand c'est vrai.
    for mots in ("Sa touffe avance", "passe sous les allées", "ne nourrissent pas les champignons",
                 "leurs chapeaux sortent"):
        if dit[mots] and mots not in phrase:
            faux.append(f"ne dit pas « {mots} »")
    return faux


def test_racines():
    print("\n[A] les racines de chaque plante")
    muettes = [cle for cle, e in CAT.items() if not PLANTES[cle][2].endswith(phrase_racines(cle, e))]
    check("les espèces du catalogue ont toutes leur phrase", not muettes, muettes or len(CAT))
    faux = {cle: d for cle, e in CAT.items() if (d := _dement(cle, e, phrase_racines(cle, e)))}
    check("le calcul ne contredit aucune phrase", not faux, faux)
    ailleurs = [cle for cle, e in CAT.items() if _parts(e)[2] < 0.15
                and any("pivot" in PLANTES[cle][n] and "profonde" in PLANTES[cle][n].split("pivot")[1][:20]
                        for n in (1, 2, 3))]
    check("aucun « pivot profond » là où peu de racines vont au fond", not ailleurs, ailleurs)
    # Le contrôle mord : la phrase d'une espèce, essayée sur une autre qui ne lui ressemble pas.
    for a, b in (("tomate", "thym"), ("thym", "tomate"), ("moutarde", "chene"), ("menthe", "ail"),
                 ("chene", "noyer"), ("tomate", "moutarde")):
        check(f"la phrase « {a} » serait refusée à « {b} »",
              _dement(b, CAT[b], phrase_racines(a, CAT[a])))
    hauts = {c: _parts(e)[0] for c, e in CAT.items()}
    fonds = {c: _parts(e)[2] for c, e in CAT.items()}
    seule = lambda d, c: all(x < d[c] for k, x in d.items() if k != c)
    check("achillée : la plus en surface, presque toutes en haut",
          seule(hauts, "achillee") and hauts["achillee"] > 0.9)
    check("consoude : seule en tête pour le fond", seule(fonds, "consoude"))
    check("sphaigne : surtout dans le haut", hauts["sphaigne"] > 0.6)
    check("les phrases à part sont celles-là", set(A_PART) == {"achillee", "consoude", "sphaigne"}
          and SANS_RACINES <= set(A_PART))
    check("peu de tournures, pas une par espèce", len({ou_vont(_parts(e)) for e in CAT.values()}) <= 7)
    soif = [c for c, e in CAT.items() if "soif" in phrase_racines(c, e)]
    check("aucune ne dit quand la plante a soif (DEC-58)", not soif, soif)


def test_reseaux():
    print("\n[B] les quatre réseaux")
    check("une fiche par réseau du moteur, dans son ordre",
          list(FICHES_RESEAU) == list(CLES_RESEAUX) == [f"reseau_{nom}" for nom in FICHES])
    texte = {cle: " ".join(f["fiche"].values()) for cle, f in FICHES_RESEAU.items()}
    check("trois niveaux et un titre", all(set(f["fiche"]) == {1, 2, 3} and f["titre"]
                                           for f in FICHES_RESEAU.values()))
    noms = {e.nom.split()[0].lower() for e in REGISTRE_FONGIQUE.values()}
    fuites = [(c, n) for c, t in texte.items() for n in noms if n in t.lower()]
    check("aucune ne nomme une espèce de champignon", not fuites, fuites)
    check("aucun chiffre", not any(ch.isdigit() for t in texte.values() for ch in t))
    check("racines : jamais de champignon chez les herbes",
          all(e.ligneux for e in CAT.values() if {e.family, e.name} & HOTES_VISIBLES))
    check("racines : la moutarde et sa famille", RACINES.non_hotes == {CAT["moutarde"].family})
    check("racines : deux ans sans champignon après la bêche", RACINES.sortie.repos == 104)
    check("humus : près de deux ans", 78 <= HUMUS.sortie.repos < 104)
    check("bois : il sort au froid", BOIS.sortie.chaleur[1] <= 8.0)
    check("bois et parasite se disputent les souches", PARASITE.cede_a == "bois"
          and "bois" in dict(PARASITE.mange) and HUMUS.cede_a is None and RACINES.cede_a is None)
    check("parasite : une forêt en garde toujours", PARASITE.en_foret > 0.0)
    pris = {c for c, e in CAT.items() if {e.family, e.name} & HOTES_PARASITES}
    check("parasite : ses cinq arbres, tous nommés", pris == {
        "pommier", "cerisier", "chene", "hetre", "bouleau"} and all(
        CAT[c].name.lower() in texte["reseau_parasite"] for c in pris), pris)


def test_profondeurs():
    print("\n[C] les profondeurs")
    fiche = FICHES_CONCEPT[CONCEPT_PROFONDEURS]
    check("trois niveaux, sans chiffre", set(fiche) == {1, 2, 3}
          and not any(ch.isdigit() for t in fiche.values() for ch in t))
    check("terre > argile > sable > roche",
          MM_PAR_CM["terre"] > MM_PAR_CM["argile"] > MM_PAR_CM["sable"] > MM_PAR_CM["roche"])
    check("l'eau de trop descend vite dans le sable, lentement dans l'argile",
          PART["sable"] > PART["terre"] > PART["argile"])


def _p(gs, cle):
    return M.palier(gs, J, cle)


def _gs(semaine=1):
    return {"tiles": [], "week": semaine + 1, "eco": {}}


def test_portes():
    print("\n[D] les portes")
    gs = _gs()
    observer_espece(gs, J, "cepe", 20)
    check("un champignon survolé ouvre son réseau, et lui seul",
          [_p(gs, c) for c in CLES_RESEAUX] == [1, 0, 0, 0])
    observer_espece(gs, J, "amanite_phalloide", 21)
    check("un autre du même réseau, la même saison : rien de plus", _p(gs, "reseau_racines") == 1)
    observer_espece(gs, J, "morille", 60)
    observer_espece(gs, J, "cepe", 75)
    check("deux saisons de plus : trois niveaux", _p(gs, "reseau_racines") == 3)
    observer_espece(gs, J, "cepe", 90)
    check("… et pas au-delà", _p(gs, "reseau_racines") == 3)
    vus = _gs()
    for cle in REGISTRE_FONGIQUE:
        observer_espece(vus, J, cle, 5)
    check("les treize espèces ouvrent les quatre réseaux", all(_p(vus, c) == 1 for c in CLES_RESEAUX))

    gs = _gs()
    observer_apres_tick(gs, J, [ligne_premiere("T", 2, 3, RESEAU, "hote", "Plantain lancéolé")])
    check("premier réseau cassé : les racines s'ouvrent", _p(gs, "reseau_racines") == 1)
    check("… et rien d'autre", not any(_p(gs, c) for c in (*CLES_RESEAUX[1:], CONCEPT_PROFONDEURS)))
    gs = _gs()
    observer_apres_tick(gs, J, [ligne_premiere("T", 2, 3, SOIF, "haut", "Tomate")])
    check("première soif : les profondeurs s'ouvrent", _p(gs, CONCEPT_PROFONDEURS) == 1)

    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42, "vigueur_infinie": True})
    gs = srv.engine.game_state
    joueur, tile = gs["current_player"], gs["tiles"][0]
    eco = gs["eco"][tile.tile_id]
    arbre = tile.add_plant(AppleTree, 1, 1) or tile.plants[-1]
    cle = cle_reseau("parasite")
    eco.reseaux["parasite"] = [[0.5] * eco.cols for _ in range(eco.rows)]
    arbre.vitalite = 1.0
    chercher_arbre_attaque(gs, joueur, 1)
    check("un arbre sain au milieu du parasite : la fiche reste fermée",
          M.palier(gs, joueur, cle) == 0)
    arbre.vitalite = 0.3
    chercher_arbre_attaque(gs, joueur, 1)
    check("un arbre affaibli l'ouvre", M.palier(gs, joueur, cle) == 1)
    chercher_arbre_attaque(gs, joueur, 2)
    check("même saison : rien de plus", M.palier(gs, joueur, cle) == 1)
    chercher_arbre_attaque(gs, joueur, 14)
    chercher_arbre_attaque(gs, joueur, 27)
    check("une saison d'attaque de plus, un niveau de plus", M.palier(gs, joueur, cle) == 3)

    check("aucun trou, aucune soif : profondeurs fermées",
          M.palier(gs, joueur, CONCEPT_PROFONDEURS) == 0)
    r = srv.cmd_action({"verb": "creuser", "target": {"tile": tile.tile_id, "r": 5, "c": 5}})
    check("premier trou creusé : profondeurs ouvertes", r["result"]["applied"]
          and M.palier(gs, joueur, CONCEPT_PROFONDEURS) == 1, r["result"].get("message"))

    gs = {"tiles": [], "week": 5}
    zone = ("T", 1, 1)
    M.decouvrir(gs, J, CONCEPT_PROFONDEURS)
    vrais = MD._evenements
    try:                                    # deux soifs levées par le joueur, sans le moteur
        for s in (5, 9):
            noter_geste(gs, J, s, zone, "arroser")
            MD._evenements = lambda log: [("stagne", "T", (1, 1), "sec"), ("avance", "T", (1, 1), None)]
            detecter(gs, J, [], s)
    finally:
        MD._evenements = vrais
    check("deux soifs levées : niveau 2", _p(gs, CONCEPT_PROFONDEURS) == 2)


def test_pont():
    print("\n[E] au pont")
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42})
    srv.cmd_debug({"op": "palier3"})
    index = {e["cle"]: e for e in srv.cmd_encyclopedie({})["index"]}
    neuves = (*CLES_RESEAUX, CONCEPT_PROFONDEURS)
    check("les cinq fiches de la terre sont à l'index", set(neuves) <= set(index))
    check("les réseaux à l'onglet champignon, les profondeurs aux concepts",
          [index[c]["type"] for c in neuves] == ["champignon"] * 4 + ["concept"])
    check("toutes les fiches de concept s'ouvrent aussi", set(FICHES_CONCEPT) <= set(index),
          set(FICHES_CONCEPT) - set(index))
    fiches = {c: srv.cmd_encyclopedie({"cle": c})["fiche"] for c in index}
    check("aucune clé technique dans un nom affiché", all(
        fiches[c]["titre"] == index[c]["titre"] and "_" not in fiches[c]["titre"] for c in neuves))
    check("chaque fiche a un titre", all(f["titre"] for f in fiches.values()))
    check("trois niveaux chacune", all(set(fiches[c]["niveaux"]) == {1, 2, 3} for c in neuves))
    check("chaque plante dit ses racines, au niveau 2", all(
        fiches[c]["niveaux"][2].endswith(phrase_racines(c, e)) for c, e in CAT.items()))
    gs = srv.engine.game_state
    gs["maitrise"][gs["current_player"]]["objets"]["reseau_bois"]["palier"] = 1
    f = srv.cmd_encyclopedie({"cle": "reseau_bois"})["fiche"]
    check("au niveau 1, seulement ce qu'on voit", set(f["niveaux"]) == {1} and f["niveau_max"] == 1)
    check("le magazine donne les racines avant l'achat", "racines" in srv.cmd_magazine(
        {"espece": "consoude"})["fiche"]["niveaux"][2])


if __name__ == "__main__":
    for essai in (test_racines, test_reseaux, test_profondeurs, test_portes, test_pont):
        essai()
    rates = [nom for nom, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} contrôles passés")
    raise SystemExit(1 if rates else 0)
