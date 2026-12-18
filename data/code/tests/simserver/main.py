"""
SYMBIOSE — tests/simserver/main.py
Section 30 : GESTES DE MAIN ② (D165 sprint B, protocole 0.6.40) — la main au pont.

  - forme du snapshot : `bornes_main`, `tirer` + `pincer` en famille `main`,
    `arracher`/`deraciner` absents des choix (routes gardées) ;
  - `tirer` sondé (`params.sonder`) : résistance relative + refus `borne`, AUCUNE dépense ;
  - refus de désignation / force non numérique : sans coût ;
  - plante hors de portée : refus `borne` sans coût ; plante à portée : F faible →
    `indemne`/`plie` payé, F max → `deracine`/`casse_collet`, coût ∝ F ;
  - `pincer` aimanté sur la plante seule : `nom`, `refus`, `segment` résolu ;
  - `verbe_effectif` : `tirer` crédité sous le verbe consigné, rien si rien n'a cédé.
"""
from tools.simserver.main_pont import verbe_effectif
from .harness import check, ServerProc


def _pos(p):
    return {"tile": p["tile"], "x_cm": p["x_cm"], "y_cm": p["y_cm"]}


def test_main_pont():
    print("[gestes de main ② — tirer / pincer au pont, 0.6.40]")
    s = ServerProc()
    s.send(cmd="init", seed=42, config="full")
    snap = s.send(cmd="step_week")["snapshot"]
    pl = snap["player"]
    check("bornes_main exposées telles quelles",
          set(pl.get("bornes_main", {})) == {"force_max", "lignif_tendre", "rayon_aimant_cm"},
          pl.get("bornes_main"))
    check("tirer + pincer proposés, arracher/deraciner retirés des choix",
          {"tirer", "pincer"} <= set(pl["gestes_debloques"])
          and not {"arracher", "deraciner"} & set(pl["gestes_debloques"]),
          pl["gestes_debloques"])
    rangés = [v for g in pl["familles"]["gestes"].values() for v in g]
    check("pincer + tirer rangés en famille main, une seule fois",
          {"pincer", "tirer"} <= set(pl["familles"]["gestes"]["main"])
          and rangés.count("tirer") == 1 and rangés.count("pincer") == 1
          and not {"arracher", "deraciner"} & set(rangés), pl["familles"]["gestes"])

    # Sonde de toutes les plantes vivantes : lecture pure, rien ne doit bouger.
    vig0 = pl["vigueur"]
    hors, portee = None, None
    for p in snap["plants"]:
        if p.get("dead"):
            continue
        r = s.send(cmd="action", verb="tirer", target=_pos(p),
                   params={"sonder": True})["result"]
        if r.get("refus") == "borne" and hors is None:
            hors = (p, r)
        elif r.get("refus") is None and portee is None and r.get("resistance", 0) > 0.1:
            portee = (p, r)
    r = s.send(cmd="snapshot")["snapshot"]["player"]
    check("la sonde ne coûte rien", r["vigueur"] == vig0, (r["vigueur"], vig0))
    check("le monde full porte une plante hors de portée et une à portée",
          hors and portee, (hors and hors[1], portee and portee[1]))
    if not (hors and portee):
        s.send(cmd="quit")
        s.close()
        return
    check("sonde : résistance relative + cible, sans applied ni nom",
          portee[1]["sonde"] is True and portee[1]["applied"] is False
          and portee[1]["cible"] == "plante" and portee[1]["nom"] is None
          and 0 < portee[1]["resistance"] <= 1.0
          and hors[1]["resistance"] > 1.0, (portee[1], hors[1]))

    # Refus sans coût : force absente / booléenne, segment hors structure, borne.
    for params, quoi in (({}, "force absente"), ({"force": True}, "force booléenne"),
                         ({"force": "fort"}, "force texte")):
        r = s.send(cmd="action", verb="tirer", target=_pos(portee[0]), params=params)["result"]
        check(f"{quoi} → refus sans coût",
              r["applied"] is False and r["cost"] == 0.0 and r["vigueur"] == vig0, r)
    r = s.send(cmd="action", verb="tirer", target={**_pos(portee[0]), "segment": 9999},
               params={"force": 1.0})["result"]
    check("segment hors structure → refus sans coût",
          r["applied"] is False and r["vigueur"] == vig0, r)
    r = s.send(cmd="action", verb="tirer", target=_pos(hors[0]),
               params={"force": 1.0})["result"]
    check("hors de portée à F max → refus `borne`, 0 Vigueur",
          r["applied"] is False and r["refus"] == "borne" and r["cost"] == 0.0
          and r["vigueur"] == vig0 and r["nom"] is None, r)

    # À portée : F faible ne fait rien céder (payé), F max fait céder (coût plus haut).
    faible = 0.4 * portee[1]["resistance"]
    r1 = s.send(cmd="action", verb="tirer", target=_pos(portee[0]),
                params={"force": faible})["result"]
    check("F faible → indemne, payé, refus None",
          r1["applied"] is True and r1["nom"] == "indemne" and r1["refus"] is None
          and r1["cost"] > 0 and r1["vigueur"] < vig0, r1)
    r2 = s.send(cmd="action", verb="tirer", target=_pos(portee[0]),
                params={"force": 1.5})["result"]
    check("F au-delà du max → bornée à 1, la plante cède (déracinée ou cassée au collet)",
          r2["applied"] is True and r2["force"] == 1.0
          and r2["nom"] in ("deracine", "casse_collet") and r2["cost"] > r1["cost"], r2)
    check("verbe_effectif : sous le verbe consigné, rien si rien n'a cédé",
          verbe_effectif("tirer", r1) is None
          and verbe_effectif("tirer", r2) in ("deraciner", "arracher")
          and verbe_effectif("tirer", {"applied": False, "nom": None}) is None
          and verbe_effectif("couper", r1) == "couper")
    r = s.send(cmd="action", verb="deraciner", target=_pos(hors[0]))["result"]
    check("la route `deraciner` reste servie (bancs, automate)", "applied" in r, r)

    # Pincer aimanté : la plante seule suffit. On cherche une plante qui se laisse
    # pincer ; une plante sans pointe tendre doit refuser `borne` sans dépense.
    snap = s.send(cmd="snapshot")["snapshot"]
    vig = snap["player"]["vigueur"]
    pince, refuse = None, None
    for p in snap["plants"]:
        if p.get("dead"):
            continue
        r = s.send(cmd="action", verb="pincer", target=_pos(p))["result"]
        if r["applied"] and pince is None:
            pince = r
        elif r.get("refus") == "borne" and refuse is None:
            refuse = (r, vig)
        vig = r["vigueur"]
        if pince and refuse:
            break
    check("pincer sur la plante seule → appliqué, nommé, apex résolu",
          pince and pince["nom"] == "pincer" and pince["refus"] is None
          and (pince["segment"] is None or isinstance(pince["segment"], int)), pince)
    check("pincer sans pointe tendre → refus `borne` sans dépense",
          refuse and refuse[0]["cost"] == 0.0 and refuse[0]["vigueur"] == refuse[1], refuse)
    s.send(cmd="quit")
    check("quit main → exit 0", s.close() == 0)
