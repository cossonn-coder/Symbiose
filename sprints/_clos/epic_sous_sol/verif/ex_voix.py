"""EX-41 et EX-42 : ce que le carnet note et explique, ce que l'encyclopédie raconte.

Carnet : deux parties jumelles de 52 semaines, l'une sans maîtrise, l'autre au palier dès le
départ (`debug palier3`). On bêche une fois, là où le réseau est le plus fort, et on lit le carnet
chaque semaine (il ne garde que ses 200 dernières lignes). Un événement est décrit si une ligne
le note, expliqué si la MÊME ligne (semaine, lieu) passe au registre interprétatif.
Encyclopédie : ouverte sur tout le catalogue, au niveau 3.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from commun import Absent, geste, juger, signes, verdict, vivantes
from verdict import moteur_vise, rendre

GRAINES = (42,)
SEMAINES, BECHE = 52, 30
# La soif se reconnaît au sujet de la ligne : ses phrases disent « feuilles molles » ou
# « desséchée », et une phrase sur la rosée parle de soif sans en être une.
LIGNES = {"soif": lambda e: e["concept"] == "eau" and re.search(
              r"molle|dessé|soif|flétri|manqu|sèche|sécheresse", e["texte"]),
          "pourpre": lambda e: re.search(r"pourpre", e["texte"]),
          "réseau cassé": lambda e: re.search(r"réseau|fils blancs|filaments|mycélium", e["texte"])}
moteur = moteur_vise()


def tenir_carnet(au_palier):
    """(événements arrivés, {événement: {(semaine, lieu): registres lus}}) d'une partie. On garde
    tous les registres : le palier peut venir en jouant, et la ligne décrite devient expliquée."""
    with Pont(moteur) as pont:
        pont.init("full", 42, vigueur_infinie=True)
        if au_palier:
            pont.envoyer("debug", op="palier3")
        reseau = "reseau_racines" if "reseau_racines" in pont.champs() else "mycelium"
        vus, notes = {}, {e: {} for e in LIGNES}
        for s in range(1, SEMAINES + 1):
            snap = pont.semaine()
            marques = set().union(*(signes(p) for p in vivantes(snap)))
            for evenement, signe in (("soif", "secheresse"), ("pourpre", "pourpre")):
                if signe in marques:
                    vus.setdefault(evenement, s)
            if s == BECHE:
                force, tuile, i, cols = max((v, t, i, g["cols"])
                                            for t, g in pont.champ(reseau).items()
                                            for i, v in enumerate(g["values"]))
                if force >= 0.1:
                    geste(pont, "becher", {"tile": tuile, "r": i // cols, "c": i % cols}, "beche")
                    vus["réseau cassé"] = s
            for ligne in pont.envoyer("carnet")["entrees"]:
                for evenement, reconnait in LIGNES.items():
                    if reconnait(ligne):
                        cle = ligne["semaine"], str(ligne["zone"])
                        notes[evenement].setdefault(cle, set()).add(ligne["registre"])
        return vus, notes


def carnet():
    with ThreadPoolExecutor(2) as fils:
        (vus, avant), (_, apres) = fils.map(tenir_carnet, (False, True))
    decrit = {e for e in vus if any("descriptif" in r for r in avant[e].values())}
    explique = {e for e in decrit if any("interprétatif" in r and "descriptif" in avant[e].get(k, ())
                                         for k, r in apres[e].items())}
    mesure = (f"arrivés dans la partie : {', '.join(vus) or 'aucun'} ; décrits : "
              f"{', '.join(sorted(decrit)) or 'aucun'} ; expliqués au palier : "
              f"{', '.join(sorted(explique)) or 'aucun'}")
    if set(vus) - explique:
        rendre("EX-41", "échoue", mesure, GRAINES)
    elif set(LIGNES) - set(vus):
        raise Absent(mesure + " ; un événement ne s'est pas produit")
    else:
        rendre("EX-41", "passe", mesure, GRAINES)


def encyclopedie():
    with Pont(moteur) as pont:
        pont.init("full", 42, encyclo_demarrage="fournie")
        pont.envoyer("debug", op="palier3")
        index = pont.envoyer("encyclopedie")["index"]
        plantes = [f["cle"] for f in index if f["type"] == "plante"]
        fiches = {c: pont.envoyer("encyclopedie", espece=c)["fiche"] for c in plantes}
    reseaux = [f["cle"] for f in index if "reseau" in f["type"] or "reseau" in f["cle"]]
    # « Une phrase sur les racines » : le mot, dans n'importe quel niveau ou champ de la fiche.
    muettes = [c for c, f in fiches.items() if not re.search(r"racin", str(f))]
    rendre("EX-42", verdict(len(reseaux) >= 4 and not muettes),
           f"{len(reseaux)} fiches de réseau ; {len(muettes)} plantes sur {len(plantes)} sans "
           f"phrase sur leurs racines", GRAINES)


juger(("EX-41",), GRAINES, carnet)
juger(("EX-42",), GRAINES, encyclopedie)
