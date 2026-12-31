"""Ce que partagent les tests de `sprint_air_qui_seche` (EX-46 à EX-50), en plus de `commun`."""
from client_pont import PontErreur
from commun import Absent, moyenne, signes, vivantes

# Nom du temps qu'il fait dans `weather.kind`. Le grand vent n'a pas encore de nom connu au pont :
# il se vérifie sur le champ `vent`, dans le test d'EX-47.
CIEL = {"canicule": "Canicule", "beau": "Beau temps", "sec": "Sécheresse",
        "pluie": "Pluie prolongée"}


def ouvrir_sous(pont, graine, plan, **options):
    """Ouvre `full` sous un temps imposé ; un genre que le pont ne connaît pas = donnée absente."""
    try:
        return pont.init("full", graine, temps_impose=plan, **options)["world"]["tiles"]
    except PontErreur as e:
        if "temps_impose" in str(e):
            raise Absent("genre de temps absent du pont (" + str(e).split("temps_impose : ")[-1]
                         + ")") from e
        raise


def semaine_sous(pont, plan):
    """Une semaine de plus, en vérifiant que le jeu montre bien le temps imposé."""
    snap = pont.semaine()
    attendu = CIEL.get(plan.get(str(snap["week_in_year"])))
    if attendu and snap["weather"]["kind"] != attendu:
        raise Absent(f"temps imposé sans effet : {snap['weather']['kind']} en semaine "
                     f"{snap['week_in_year']}, attendu {attendu}")
    return snap


def mares(snapshot):
    """Tuiles qui portent de l'eau de surface à l'ouverture."""
    return [t for t, flaques in snapshot["eau_surface"].items() if flaques]


def etouffees(snapshot, tuiles):
    """[plantes vivantes qui portent le signe `asphyxie`, plantes vivantes] sur ces tuiles."""
    ici = [p for p in vivantes(snapshot) if p["tile"] in tuiles]
    return [sum("asphyxie" in signes(p) for p in ici), len(ici)]


def part(compte):
    n, total = compte
    return n / total if total else float("nan")


def moyenne_jardin(grilles, sauf):
    """Moyenne des parcelles, tuiles de `sauf` exclues."""
    return moyenne(v for t, g in grilles.items() if t not in sauf for v in g["values"])
