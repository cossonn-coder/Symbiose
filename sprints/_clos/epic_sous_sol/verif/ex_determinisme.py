"""EX-1 : la même graine de monde, jouée deux fois, donne le même jardin, semaine après semaine.

On compare le snapshot entier, sauf `perf` : ce bloc chronomètre le serveur, il ne décrit pas
le jardin. Rien n'est gardé sur disque : relire une partie enregistrée ne prouverait rien.
"""
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from commun import verdict
from verdict import moteur_vise, rendre

GRAINES = (42, 7)
SEMAINES = 30
moteur = moteur_vise()


def difference(graine):
    """La première différence entre deux parties jumelles : (semaine, bloc), ou None."""
    with Pont(moteur) as a, Pont(moteur) as b:
        a.init("full", graine), b.init("full", graine)
        with ThreadPoolExecutor(2) as fils:
            for s in range(SEMAINES + 1):
                x, y = fils.map(lambda p: p.semaine() if s else p.snapshot(), (a, b))
                for bloc in sorted((x.keys() | y.keys()) - {"perf"}):
                    if x.get(bloc) != y.get(bloc):
                        return s, bloc
    return None


with ThreadPoolExecutor(len(GRAINES)) as fils:
    trouvees = dict(zip(GRAINES, fils.map(difference, GRAINES)))
rendre("EX-1", verdict(not any(trouvees.values())),
       " ; ".join(f"{g} → " + (f"semaine {d[0]}, bloc `{d[1]}`" if d else
                               f"aucune différence sur {SEMAINES} semaines")
                  for g, d in trouvees.items()), GRAINES)
