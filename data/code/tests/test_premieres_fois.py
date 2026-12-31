"""
SYMBIOSE — tests/test_premieres_fois.py
Les PREMIÈRES FOIS du carnet (lire sous terre ①, exigence EX-41) : première soif, premier
pourpre, premier réseau cassé.

  A. Miroir : la règle du pourpre visible est bien celle de la vue (relue dans le C#).
  B. Textes : chaque note a son concept et deux textes, sans chiffre ; la ligne se relit.
  C. Semaine : la plante la plus atteinte est notée, une fois ; ni une plante flétrie en terre
     fraîche, ni un pourpre que l'écran ne montre pas.
     Puis une preuve par espèce vue pourpre, sans note de plus, jusqu'au palier 3 (DEC-62).
  D. Bêche : une fois, au carnet la semaine suivante, datée du geste ; rien sans réseau.
  E. Durée : après plus de 200 lignes, les trois notes sont là, à leur place, et s'expliquent
     au palier. Une preuve de maîtrise chacune.

Lancement (depuis data/code/) :  python3 -m tests.test_premieres_fois
"""
import re
import sys
from pathlib import Path

from sim import journal as J
from sim import maitrise as M
from sim import premieres_fois as PF
from sim import vigueur as V
from sim.carnet import CONCEPT_DE, GABARIT, carnet_lire
from sim.evenements import evenements
from sim.premieres_fois import (KINDS, POURPRE, PREMIERES, RESEAU, SOIF, ligne_premiere,
                                lire_premiere, noter_semaine)
from sim.signes_visibles import (DEGATS_AVANT_POURPRE, SAISONS_FROIDES, SEUIL_TEINTE,
                                 pourpre_visible)
from tools.simserver.maitrise_pont import observer_apres_tick
from tools.simserver.premieres_pont import CLE_RECONNUES, premieres_de_la_semaine
from tools.simserver.server import SimServer

_results = []
VUE = Path(__file__).resolve().parents[3]


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _bloc(source: str, debut: str) -> str:
    """Le corps `{ … };` de la table C# qui commence par `debut`."""
    corps = source[source.index(debut) + len(debut):]
    return corps[:corps.index("};")]


def test_miroir():
    print("\n[A] la règle de la vue")
    rendu = (VUE / "visuals/PlantRenderer.cs").read_text(encoding="utf-8")
    seuils = {c: float(x) for c, x in re.findall(
        r'\["(\w+)"\]\s*=\s*([\d.]+)f', _bloc(rendu, "Dictionary<string, float> SeuilTeinte"))}
    teintes = set(re.findall(r'^\s*\["(\w+)"\]', _bloc(
        rendu, "Dictionary<string, Color> ColorantTints"), re.M))
    check("mêmes seuils de visibilité", seuils == SEUIL_TEINTE, seuils)
    check("une teinte pour chaque seuil, et pas d'autre", teintes == set(SEUIL_TEINTE),
          teintes ^ set(SEUIL_TEINTE))
    pourpre = (VUE / "visuals/PlantRenderer.Pourpre.cs").read_text(encoding="utf-8")
    degats = set(re.findall(r'"(\w+)"', _bloc(pourpre, "HashSet<string> DegatsAvantPourpre")))
    check("mêmes dégâts devant lui", degats == DEGATS_AVANT_POURPRE, degats)
    lue = (VUE / "core/PlanteLue.cs").read_text(encoding="utf-8")
    froides = re.search(r"SaisonFroide = saison is (.+),", lue).group(1)
    check("mêmes saisons froides", tuple(re.findall(r'"(\w+)"', froides)) == SAISONS_FROIDES)

    def vu(saison, **signes):
        liste = [{"cause": c, "intensity": i} for c, i in signes.items()]
        return pourpre_visible(sorted(liste, key=lambda s: -s["intensity"]), saison)
    check("seul : il se voit", vu("hiver", pourpre=0.2) == 0.2)
    check("devant l'endurcissement : caché l'hiver, le plus fort gagne au printemps",
          vu("hiver", pourpre=0.4, acclimatation=0.05) == 0.0
          and vu("hiver", pourpre=0.082, acclimatation=0.049) == 0.082
          and vu("printemps", pourpre=0.4, acclimatation=0.3) == 0.4
          and vu("printemps", pourpre=0.3, acclimatation=0.4) == 0.0)
    check("il cède à une morsure visible, pas à une morsure qu'on ne voit pas",
          vu("ete", pourpre=0.9, rongeur_racinaire=0.2) == 0.0
          and vu("ete", pourpre=0.9, rongeur_racinaire=0.19) == 0.9)


def test_textes():
    print("\n[B] les textes")
    check("concept et deux textes au carnet", all(
        CONCEPT_DE[k] == f["concept"] and GABARIT[(*k, "descriptif")]
        != GABARIT[(*k, "interprétatif")] for k, f in PREMIERES.items()))
    check("aucun chiffre", not any(re.search(r"\d", f[reg]) for f in PREMIERES.values()
                                   for reg in ("descriptif", "interprétatif")))
    check("le texte qui décrit ne dit pas la cause", not any(
        mot in f["descriptif"] for f in PREMIERES.values()
        for mot in ("phosphore", "froid", "sec", "champignon", "réseau", "soif")))
    ligne = ligne_premiere("S", 9, 13, POURPRE, "froid", "Bourse-à-pasteur")
    check("la ligne se relit", lire_premiere(ligne)
          == ("S", (9, 13), POURPRE, "froid", "Bourse-à-pasteur"))
    ev, = evenements([ligne])
    check("… et devient un événement, espèce comprise",
          (ev.kind, ev.tile_id, ev.pos, ev.espece, ev.cause)
          == (POURPRE, "S", (9, 13), "bourse_pasteur", "froid"), ev)
    ev, = evenements([ligne_premiere("S", 1, 2, RESEAU, "sans_hote", "")])
    check("un réseau sans plante : pas d'espèce", ev.espece is None and ev.kind == RESEAU)


def _serveur():
    srv = SimServer()
    assert srv.cmd_init({"config": "smoke", "seed": 42})["ok"]
    return srv, srv.engine.game_state


def _notes(gs, *kinds):
    return [e for e in gs["journal"][gs["current_player"]]["entries"] if e["kind"] in kinds]


def test_semaine():
    print("\n[C] la semaine")
    srv, gs = _serveur()
    srv.cmd_step_week({})
    plantes = [(t, p) for t in gs["tiles"] for p in t.plants if p.is_alive and p.segments]
    for _, p in plantes:                      # tout le monde a bu et n'a aucun signe
        p.eau_recue, p.eau_etages, p.embolie = 1.0, (1.0, 1.0, 1.0), 0.0
        p.phosphore_memoire, p.symptom_marks = (1.0, 1.0), {}
    vues: list = []
    especes: list = []
    check("rien à noter", noter_semaine(gs, vues, "ete", especes, False) == [] and vues == [])
    (_, a), (tb, b) = plantes[0], plantes[-1]
    b.eau_recue = 0.35
    check("flétrie en terre fraîche : pas une soif de la terre",
          noter_semaine(gs, vues, "ete", especes, False) == [])
    a.eau_recue, a.eau_etages = 0.5, (0.3, 0.3, 0.3)
    b.eau_etages = (0.3, 0.3, 0.3)
    lignes = noter_semaine(gs, vues, "ete", especes, False)
    lu = lire_premiere(lignes[0]) if len(lignes) == 1 else None
    check("la plus assoiffée des deux", lu and lu[0] == tb.tile_id and lu[1] == b.position
          and lu[2] == SOIF and lu[4] == b.name, lignes)
    check("pas deux fois", noter_semaine(gs, vues, "ete", especes, False) == [] and vues == [SOIF])
    b.eau_recue = 1.0
    a.eau_recue, a.phosphore_memoire = 1.0, (0.4, 0.9)
    a.symptom_marks = {"maladie": 0.3}
    check("pourpre caché par la maladie : rien", noter_semaine(gs, vues, "ete", especes, False) == [])
    a.symptom_marks = {}
    lignes = noter_semaine(gs, vues, "printemps", especes, False)
    check("il se montre : noté, avec sa cause", len(lignes) == 1
          and lire_premiere(lignes[0])[2:4] == (POURPRE, "froid"), lignes)
    check("pas deux fois non plus", noter_semaine(gs, vues, "printemps", especes, False) == [])


def test_especes_pourpres():
    print("\n[C bis] une espèce vue pourpre, une preuve (DEC-62)")
    srv, gs = _serveur()
    srv.cmd_step_week({})
    joueur = gs["current_player"]
    par_nom = {}
    for t in gs["tiles"]:
        for p in t.plants:
            p.eau_recue, p.eau_etages, p.embolie = 1.0, (1.0, 1.0, 1.0), 0.0
            p.phosphore_memoire, p.symptom_marks = (1.0, 1.0), {}
            if p.is_alive and p.segments:
                par_nom.setdefault(p.name, []).append(p)
    noms = list(par_nom)[:3]

    def rougir(*lesquelles):
        for nom, plantes in par_nom.items():
            for p in plantes:
                p.phosphore_memoire = (0.4, 0.9) if nom in lesquelles else (1.0, 1.0)

    def semaine():
        premieres_de_la_semaine(gs)
        lignes = list(gs["log"])
        J.consigner(gs, joueur, lignes, gs["week"] - 1)
        observer_apres_tick(gs, joueur, lignes)
        gs["log"].clear()
        return lignes
    etat = lambda: dict(gs["maitrise"][joueur]["objets"].get("phosphore", {}))
    gs["log"].clear()
    gs["week"] = 14                              # l'été : le plus fort gagne
    rougir(*noms[:2])
    lignes = semaine()
    check("deux espèces d'un coup : une note, deux preuves", len(lignes) == 2
          and len(_notes(gs, POURPRE)) == 1 and etat() == {"palier": 2, "preuves": 0.0},
          (lignes, etat()))
    check("les mêmes la semaine d'après : rien", semaine() == [])
    rougir(*noms)
    check("une troisième : une preuve, pas de note", len(semaine()) == 1
          and len(_notes(gs, POURPRE)) == 1 and etat() == {"palier": 2, "preuves": 1.0}, etat())
    M.enregistrer_preuve(gs, joueur, "phosphore", poids=3.0)
    gs["maitrise"][joueur][CLE_RECONNUES].clear()
    lues = []
    vrai, PF._pourpre = PF._pourpre, lambda *a: lues.append(a) or 0.0
    try:
        check("palier 3 : plus rien de regardé", etat()["palier"] == 3 and semaine() == []
              and not lues)
        J.premieres_notees(gs, joueur).remove(POURPRE)
        semaine()
        check("… sauf tant que la première note n'est pas écrite", lues)
    finally:
        PF._pourpre = vrai


def test_beche_et_duree():
    print("\n[D] la bêche")
    srv, gs = _serveur()
    joueur = gs["current_player"]
    tile = gs["tiles"][0]
    eco = gs["eco"][tile.tile_id]

    def becher(r, c):
        return srv.cmd_action({"verb": "becher", "target": {"tile": tile.tile_id, "r": r,
                                                            "c": c}, "params": {}})["result"]
    r, c = next(p for p in tile.plants if p.is_alive).position
    etat = dict(V.ensure_player(gs, joueur))
    V.spend(gs, joueur, 1e9)
    check("trop fatigué : refusé, rien de noté",
          not becher(r, c)["applied"] and not J.premieres_notees(gs, joueur))
    V.ensure_player(gs, joueur).update(etat)
    vide = next((i, j) for i in range(eco.rows) for j in range(eco.cols) if (i, j) != (r, c))
    eco.reseaux["racines"][vide[0]][vide[1]] = 0.0
    check("terre sans réseau des racines : bêchée, rien de noté",
          becher(*vide)["applied"] and not J.premieres_notees(gs, joueur))
    semaine = gs["week"]
    check("premier réseau cassé", becher(r, c)["reseau_coupe"] > 0.0
          and J.premieres_notees(gs, joueur) == [RESEAU])
    autre = next((i, j) for i in range(eco.rows) for j in range(eco.cols)
                 if eco.reseau_au_plot(i, j, "racines") > 0.0)
    check("le deuxième, la même semaine : cassé, pas noté", becher(*autre)["reseau_coupe"] > 0.0
          and sum(lire_premiere(x) is not None for x in gs["log"]) == 1)
    srv.cmd_step_week({})
    note, = _notes(gs, RESEAU)
    check("au carnet, datée du geste, à sa place et avec l'espèce", note["semaine"] == semaine
          and note["zone"] == (tile.tile_id, r, c) and note["espece"], note)
    check("la mycorhize est découverte, une preuve", gs["maitrise"][joueur]["objets"]
          ["mycorhize"] == {"palier": 1, "preuves": 1})

    print("\n[E] la durée")
    gs["log"][:] = [ligne_premiere("T0", 1, 1, SOIF, "haut", "Tomate")]
    J.consigner(gs, joueur, gs["log"], semaine + 1)
    remplir = [f"    ⏸  Tomate@({i % 6}, 0) stagne (sec hum=0.10)" for i in range(150)]
    J.consigner(gs, joueur, ["[T0]", *remplir], semaine + 2)
    J.consigner(gs, joueur, [ligne_premiere("T0", 2, 2, POURPRE, "pauvre", "Tomate")],
                semaine + 3)
    for k in range(4):
        J.consigner(gs, joueur, ["[T0]", *remplir], semaine + 4 + k)
    entrees = gs["journal"][joueur]["entries"]
    gardees = _notes(gs, *KINDS)
    check("600 lignes plus tard, les trois sont là, dans l'ordre des semaines",
          [e["kind"] for e in gardees] == [RESEAU, SOIF, POURPRE]
          and entrees == sorted(entrees, key=lambda e: e["semaine"]))
    check("le journal garde sa borne", len(entrees) == J.JOURNAL_MAX, len(entrees))

    def lire():
        return [n for n in carnet_lire(gs, joueur) if "première" in n["texte"]
                or n["texte"].startswith(("Mon premier", "Ma première", "Mes premières"))]
    avant = lire()
    check("elles décrivent", [n["registre"] for n in avant] == ["descriptif"] * 3, avant)
    for concept in ("eau", "phosphore", "mycorhize"):
        M.decouvrir(gs, joueur, concept)
        gs["maitrise"][joueur]["objets"][concept]["palier"] = 3
    apres = lire()
    check("au palier, elles disent la cause", [n["registre"] for n in apres]
          == ["interprétatif"] * 3 and "phosphore" in apres[2]["texte"], apres)
    srv.cmd_debug({"op": "reset"})
    check("le raccourci « palier 3 » ouvre les trois concepts",
          srv.cmd_debug({"op": "palier3"})["ok"] and all(
              M.palier(gs, joueur, f["concept"]) == 3 for f in PREMIERES.values()))


if __name__ == "__main__":
    test_miroir()
    test_textes()
    test_semaine()
    test_especes_pourpres()
    test_beche_et_duree()
    ok = sum(c for _, c in _results)
    print(f"\n{ok}/{len(_results)} vérifications")
    sys.exit(0 if ok == len(_results) else 1)
