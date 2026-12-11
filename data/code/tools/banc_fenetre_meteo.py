# SYMBIOSE — tools/banc_fenetre_meteo.py (sprint FENÊTRE MÉTÉO & GIROUETTE, tronçon ③)
# BANC DE LA CHAÎNE COMPLÈTE (D10) sur le vrai monde de jeu (`full`), par le pont :
#   survols simulés → palier 1 `météo` → lettre du ciel → clic du lien → fenêtre →
#   girouette à l'Atelier → (palier 2 `météo` ?) → lettre de l'anémomètre → anémomètre.
# Imprime la chronologie, puis la mesure du palier 2 : combien de stagnations `froid`
# le monde produit, et combien seraient LEVÉES (plante qui repart dans la fenêtre
# d'imputation) — la seule voie du palier 2 est d'agir sur ces plantes-là.
#
# 📖 Pédagogie (côté embarqué) : c'est un banc d'intégration « boîte noire » — on
# pilote le serveur par ses commandes (step_week, observer, lettre_action, debug),
# comme le ferait la vue, et on lit la trame de retour. Aucun code moteur touché.
#
# Modèle de joueur (déterministe) :
#   --voie A    : chaque semaine, survol d'UNE plante (la première du snapshot), sans signe ;
#   --voie B    : jamais pendant la pluie ; survol de chaque plante dont le signe dominant
#                 est `secheresse`, puis on repasse sur ces mêmes plantes les semaines suivantes ;
#   --geste-froid : borne HAUTE du palier 2 — à chaque stagnation `froid`, on note un geste
#                 joueur sur la zone (comme si l'on avait posé un voile), sans effet réel.
#
# Usage (depuis data/code/) :
#   python3 -m tools.banc_fenetre_meteo [--voie A|B] [--semaines W] [--seed S] [--geste-froid]
from __future__ import annotations

import argparse

from sim import maitrise as M
from sim import maitrise_detection as MD
from sim import outils
from sim.champignon_role import semaine_pluvieuse
from sim.evenements import _evenements
from tools.simserver import commands as C
from tools.simserver.server import SimServer


def _dominant(p: dict):
    syms = p.get("leaf_symptoms") or []
    return syms[0]["cause"] if syms else None


def main() -> int:
    ap = argparse.ArgumentParser(description="Banc de la chaîne fenêtre météo.")
    ap.add_argument("--voie", choices=("A", "B"), default="A")
    ap.add_argument("--semaines", type=int, default=104)
    ap.add_argument("--seed", type=int, default=1521550718)
    ap.add_argument("--geste-froid", action="store_true")
    a = ap.parse_args()

    logs: list = []
    consigner = C.J.consigner

    def capture(gs, player, log, semaine, *args, **kw):     # sonde : copie du log du tick
        logs.append((semaine, list(log)))
        return consigner(gs, player, log, semaine, *args, **kw)
    C.J.consigner = capture

    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": a.seed})
    gs = srv.engine.game_state
    p = gs["current_player"]
    print(f"# seed {a.seed} voie {a.voie} geste_froid={a.geste_froid} départ semaine {gs['week']}")
    secs: dict = {}            # zone → plante (dict snapshot) vue assoiffée
    froid: list = []           # (semaine, zone) des stagnations froid
    avances: list = []         # (semaine, zone) des plantes qui repartent
    etat = {"p1": None, "p2": None}
    for _ in range(a.semaines):
        snap = srv.cmd_step_week({})["snapshot"]
        s = gs["week"] - 1
        semaine_log, log = logs[-1]
        for kind, tid, pos, payload in _evenements(log):
            zone = (tid, *pos)
            if kind == "stagne" and payload == "froid":
                froid.append((s, zone))
                if a.geste_froid:
                    MD.noter_geste(gs, p, s, zone, "pailler")
            elif kind == "avance":
                avances.append((s, zone))
        pluie = semaine_pluvieuse(gs, s)
        vivantes = [q for q in snap["plants"] if not q.get("dead")]
        survols = []
        if a.voie == "A" and vivantes:
            survols = [(vivantes[0], None)]
        elif a.voie == "B" and not pluie:
            for q in vivantes:
                if _dominant(q) == "secheresse":
                    secs.setdefault((q["tile"], q["x_cm"], q["y_cm"]), q)
            survols = [(q, _dominant(q)) for q in secs.values()]
        for q, signe in survols:
            srv.cmd_observer({"species": q["species"], "signe": signe, "tile": q["tile"],
                              "x_cm": q["x_cm"], "y_cm": q["y_cm"]})
        pal = M.palier(gs, p, "météo")
        if pal >= 1 and etat["p1"] is None:
            etat["p1"] = s
            print(f"s{s:4d}  palier 1 `météo` (pluie cette semaine : {pluie})")
        if pal >= 2 and etat["p2"] is None:
            etat["p2"] = s
            print(f"s{s:4d}  palier 2 `météo`")
        for lettre in srv.cmd_courrier({})["lettres"]:
            if "action" in lettre:
                rep = srv.cmd_lettre_action({"id": lettre["id"]})
                print(f"s{s:4d}  lettre {lettre['id']} reçue → « {lettre['action']['libelle']} » "
                      f"→ fenêtre={rep['fenetre_meteo']} anémomètre={rep['anemometre']}")
                if lettre["id"] == "lettre_ciel_gaston":
                    # Outils incarnés ④ : la girouette se commande au catalogue
                    # (clé `objets` du magazine) ; ce banc la reçoit tout de suite.
                    offre = [o["objet"] for o in srv.cmd_magazine({})["objets"]]
                    achat = outils.acquerir_outil(gs, p, "girouette")
                    print(f"s{s:4d}  catalogue : girouette offerte={'girouette' in offre} "
                          f"achat={achat} (Vigueur {gs['vigueur'][p]['courante']:.0f})")
        actives = [l["id"] for l in srv.cmd_courrier({})["lettres"] if not l["accomplie"]]
        if pal >= 1 and etat["p1"] == s:
            print(f"s{s:4d}  lettres actives ({len(actives)}/6) : {actives}")
    C.J.consigner = consigner

    # Palier 2 : stagnations froid et celles qui repartent dans la fenêtre d'imputation.
    levables = sum(1 for (sf, z) in froid
                   if any(z2 == z and sf <= sa <= sf + MD.FENETRE_IMPUTATION
                          for (sa, z2) in avances))
    ans = a.semaines / 52
    print(f"# stagnations froid : {len(froid)} en {a.semaines} sem. ({len(froid) / ans:.1f}/an) ; "
          f"levables (plante qui repart ≤ {MD.FENETRE_IMPUTATION} sem.) : {levables}")
    print(f"# zones froid distinctes : {len({z for _, z in froid})} ; "
          f"semaines : {sorted({sf for sf, _ in froid})[:20]}")
    print(f"# palier 1 à s{etat['p1']} ; palier 2 à s{etat['p2']} ; météo final {M.palier(gs, p, 'météo')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
