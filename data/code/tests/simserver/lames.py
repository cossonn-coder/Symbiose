"""
SYMBIOSE — tests/simserver/lames.py
Section 29 : LAMES BORNÉES ② (D165, protocole 0.6.39) — `couper` au pont.

  - forme du snapshot : `gestes_outils` (verbe → LISTE), `bornes_outils`, `gestes_outil`
    gardé, `tailler` absent des listes joueur (route gardée) ;
  - refus de BORNE : code `refus: "borne"` + `outil` + `segment`, AUCUNE Vigueur ;
  - segment désigné : refus de désignation sans coût (collet, hors structure) ;
  - NOM du résultat : segment fin → `nom: "tailler"` (« taillé ») ; à la scie, gros
    segment → `nom: "couper"` (« coupé ») ;
  - maîtrise : une coupe à la scie crédite « scie », pas « sécateur ».
"""
from tools.simserver.maitrise_pont import _objets_du_geste
from tools.simserver.lames_pont import fiche_de_lame
from .harness import check, ServerProc


def _segment(snap, pred):
    """(position, id) du 1ᵉʳ segment hors collet qui vérifie `pred(thickness_cm)`."""
    for p in snap["plants"]:
        for i, sg in enumerate(p["segments"]):
            if sg["parent"] is not None and pred(sg["thickness_cm"]):
                return {"tile": p["tile"], "x_cm": p["x_cm"], "y_cm": p["y_cm"]}, i
    return None, None


def test_lames_pont():
    print("[lames bornées ② — couper au pont, 0.6.39]")
    s = ServerProc()
    s.send(cmd="init", seed=42, config="full", vigueur_infinie=True)
    snap = s.send(cmd="step_week")["snapshot"]
    pl = snap["player"]
    check("gestes_outils : couper → les trois lames (liste)",
          pl.get("gestes_outils", {}).get("couper")
          == ["secateur", "coupe_branches", "scie"], pl.get("gestes_outils"))
    check("bornes_outils : sécateur 2 cm, scie sans plafond",
          pl.get("bornes_outils", {}).get("secateur", {}).get("diam_max_cm") == 2.0
          and pl["bornes_outils"]["scie"]["diam_max_cm"] is None, pl.get("bornes_outils"))
    check("gestes_outil gardé (verbe → 1ᵉʳ outil)",
          pl.get("gestes_outil", {}).get("couper") == "secateur")
    check("tailler absent des choix joueur (débloqués, familles, internes exclus)",
          "tailler" not in pl["gestes_debloques"]
          and all("tailler" not in g for g in pl["familles"]["gestes"].values())
          and "tailler" not in pl["gestes_outils"])

    s.send(cmd="saisir_outil", outil="secateur")
    gros, ig = _segment(snap, lambda d: d > 4.5)
    fin, jf = _segment(snap, lambda d: d <= 2.0)
    check("le monde full porte un gros et un fin segment", gros and fin, (gros, fin))

    vig0 = s.send(cmd="snapshot")["snapshot"]["player"]["vigueur"]
    r = s.send(cmd="action", verb="couper", target={**gros, "segment": ig})["result"]
    check("gros segment au sécateur → refus `borne`, outil et cible nommés",
          r["applied"] is False and r.get("refus") == "borne"
          and r.get("outil") == "secateur" and r.get("segment") == ig, r)
    check("refus de borne : aucune Vigueur, coût 0",
          r["vigueur"] == vig0 and r["cost"] == 0.0, r)
    check("le message dit l'outil en mots, jamais l'identifiant",
          "sécateur" in r["message"] and "secateur" not in r["message"], r["message"])
    r = s.send(cmd="action", verb="couper", target={**gros, "segment": 0})["result"]
    check("collet → refus de désignation (sans code de borne)",
          r["applied"] is False and r.get("refus") is None, r)
    r = s.send(cmd="action", verb="couper", target={**gros, "segment": 9999})["result"]
    check("segment hors structure → refus", r["applied"] is False, r)

    r = s.send(cmd="action", verb="couper", target={**fin, "segment": jf})["result"]
    check("segment fin au sécateur → appliqué, nommé « taillé »",
          r["applied"] is True and r.get("nom") == "tailler"
          and r["message"].startswith("taillé") and r.get("refus") is None, r)

    # La scie, commandée au catalogue (colis la semaine suivante), puis armée.
    check("commande de la scie", s.send(cmd="commander_objet", objet="scie")["result"]["applied"])
    snap = s.send(cmd="step_week")["snapshot"]
    s.send(cmd="prendre_colis")
    r = s.send(cmd="saisir_outil", outil="scie")["result"]
    check("scie en main", r["en_main"] == "scie", r)
    gros, ig = _segment(snap, lambda d: d > 4.5)
    r = s.send(cmd="action", verb="couper", target={**gros, "segment": ig})["result"]
    check("gros segment à la scie → appliqué, nommé « coupé », coût > 0",
          r["applied"] is True and r.get("nom") == "couper" and r.get("outil") == "scie"
          and r["message"].startswith("coupé") and r["cost"] > 0.0, r)

    check("maîtrise : couper à la scie crédite « scie », pas « sécateur »",
          _objets_du_geste("couper", fiche_de_lame("scie")) == ["couper", "taille", "scie"]
          and _objets_du_geste("couper", fiche_de_lame("secateur"))
          == ["couper", "taille", "sécateur"])
    s.send(cmd="quit")
    check("quit lames → exit 0", s.close() == 0)
