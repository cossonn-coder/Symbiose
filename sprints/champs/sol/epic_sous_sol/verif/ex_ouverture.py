"""EX-3, EX-4 et EX-40 : ce que chaque graine de monde donne au premier affichage."""
from collections import Counter
from itertools import combinations

from client_pont import Pont
from commun import GRAINES, par_graine, verdict, vivantes
from verdict import moteur_vise, rendre

# Relevé sur le jeu de départ de l'epic, le 2026-12-23, identique pour les trois graines.
SOLS_DEPART = {"NO": "argile", "N": "terre", "NE": "sable", "O": "terre",
               "E": "argile", "SO": "sable", "S": "terre", "SE": "argile"}
TROIS_PIEDS = ("Thym", "Lavande", "Armoise", "Menthe", "Consoude", "Violette odorante", "Fraisier")

moteur = moteur_vise()


def ouverture(graine):
    with Pont(moteur) as pont:
        monde = pont.init("full", graine)["world"]
        return {"tuiles": {t["id"]: t for t in monde["tiles"]},
                "altitude": {t: g["values"] for t, g in pont.champ("altitude").items()},
                "pieds": Counter(p["name"] for p in vivantes(pont.snapshot()))}


mondes = par_graine(ouverture)

differentes = {(a, b): sum(mondes[a]["altitude"][t] != mondes[b]["altitude"][t]
                           for t in mondes[a]["altitude"]) for a, b in combinations(GRAINES, 2)}
relief = "tuiles au relief différent : " + ", ".join(
    f"{a}/{b} → {n} sur 8" for (a, b), n in differentes.items())
profils = {str(t.get("profil")) for g in GRAINES for t in mondes[g]["tuiles"].values()
           if t.get("profil")}
if min(differentes.values()) < 6:
    rendre("EX-3", "échoue", relief + (f" ; {len(profils)} profils" if profils
                                       else " ; `profil` absent du pont"), GRAINES)
elif not profils:
    rendre("EX-3", "non observable", relief + " ; `profil` absent du pont", GRAINES)
else:
    rendre("EX-3", verdict(len(profils) >= 5), f"{relief} ; {len(profils)} profils", GRAINES)

changees = {(g, i): t["soil"] for g in GRAINES for i, t in mondes[g]["tuiles"].items()
            if t["soil"] != SOLS_DEPART.get(i)}
rendre("EX-4", verdict(not changees and all(len(mondes[g]["tuiles"]) == 8 for g in GRAINES)),
       f"changées : {changees}" if changees else "les huit tuiles comme au départ", GRAINES)

manque = {g: {e: mondes[g]["pieds"][e] for e in TROIS_PIEDS if mondes[g]["pieds"][e] < 3}
          for g in GRAINES}
rendre("EX-40", verdict(not any(manque.values())), "sous trois pieds : " + " ; ".join(
    f"{g} → " + (", ".join(f"{e} {n}" for e, n in m.items()) or "aucune")
    for g, m in manque.items()), GRAINES)
