"""EX-1 et EX-2 : l'eau versée au pied, tout de suite puis quatre semaines plus tard.

Méthode : deux parties jumelles, même graine, l'une arrosée et l'autre non. Leur écart
d'humidité ne vient que du geste. Les mêmes parties servent aux deux exigences.
"""
from client_pont import jouer_graines, relire
from verdict import moteur_vise, rendre

GRAINES = (42, 7)
MONDE = "full"
SEMAINES = 4
TUILE, X_CM, Y_CM = "E", 275, 375
GESTES = {0: [{"cmd": "saisir_outil", "outil": "arrosoir"},
              {"cmd": "action", "verb": "arroser", "params": {},
               "target": {"tile": TUILE, "x_cm": X_CM, "y_cm": Y_CM}}]}

moteur = moteur_vise()
commun = dict(semaines=SEMAINES, monde=MONDE, champs=("humidite",), moteur=moteur)
temoins = jouer_graines(GRAINES, **commun)
arroses = jouer_graines(GRAINES, gestes=GESTES, **commun)

vises, ailleurs, restes, refus = [], [], [], []
for g in GRAINES:
    for t, a in zip(relire(temoins[g]), relire(arroses[g])):
        refus += [r["message"] for r in a["gestes"] if not r["applied"]]
        grille = a["champs"]["humidite"][TUILE]
        ecarts = [y - x for x, y in zip(t["champs"]["humidite"][TUILE]["values"],
                                        grille["values"])]
        # Une parcelle = 50 cm ; `values` est rangé ligne par ligne.
        vise = ecarts.pop((Y_CM // 50) * grille["cols"] + X_CM // 50)
        if a["semaine"] == 0:
            vises.append(vise)
            ailleurs.append(max(map(abs, ecarts)))
        elif a["semaine"] == SEMAINES:
            restes.append(vise)

if refus:   # le geste n'a pas eu lieu : on n'a rien mesuré, on ne conclut pas
    for ex in ("EX-1", "EX-2"):
        rendre(ex, "non observable", f"geste refusé : {refus[0]}", GRAINES, MONDE, "aucune")
else:
    rendre("EX-1", "passe" if min(vises) >= 0.4 and max(ailleurs) < 0.001 else "échoue",
           f"écart le plus faible {min(vises):.3f} [n=2 graines], "
           f"ailleurs au plus {max(ailleurs):.4f} [n=2 graines]", GRAINES, MONDE, "aucune")
    rendre("EX-2", "passe" if min(restes) >= 0.2 else "échoue",
           f"écart restant le plus faible {min(restes):.3f} [n=2 graines], seuil 0,2", GRAINES,
           MONDE, "aucune")
