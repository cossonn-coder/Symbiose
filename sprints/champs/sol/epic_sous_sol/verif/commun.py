"""Ce que les tests de l'epic partagent : graines, calendrier, absences, parties gardées.

Calendrier : la semaine 1 commence vers le 20 mars (la semaine 14 ouvre l'été, l'exigence 30
place septembre en semaine 24). Le monde `full` s'ouvre en semaine 10, fin mai.
"""
import gzip
import hashlib
import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from client_pont import DOSSIER_RUNS, PontErreur, _empreinte
from verdict import rendre

VERSION = 1                    # à augmenter si un geste partagé, ici, change les parties
GRAINES = (42, 7, 2026)
MARS = 1                       # du 20 au 26 mars
JUIN_AOUT = range(12, 25)
OCTOBRE = range(29, 34)
AUTOMNE = range(27, 40)
SEMAINES_AN = 52

ANNUELLES = {"Tomate", "Poivron", "Haricot", "Tournesol", "Basilic", "Phacélie", "Bourrache",
             "Moutarde", "Courgette", "Mâche", "Seigle", "Blé", "Chanvre", "Bourse-à-pasteur",
             "Minette", "Pâturin annuel", "Carotte"}   # d'après les fiches de l'encyclopédie
ARBRES = {"Aulne", "Bouleau", "Cerisier", "Charme", "Chêne", "Figuier", "Frêne", "Hêtre",
          "Noisetier", "Noyer", "Pommier", "Sapin", "Saule"}
LIGNEUSES = ARBRES | {"Bambou traçant", "Framboisier", "Myrtille", "Lierre", "Jasmin"}


class Absent(Exception):
    """Le pont ne donne pas ce que l'exigence demande : rien à mesurer."""


def ouvrir(pont, monde, graine, **options):
    try:
        return pont.init(monde, graine, **options)
    except PontErreur as e:
        if "config inconnue" in str(e):
            raise Absent(f"banc `{monde}` absent du pont") from e
        raise


def exiger_champs(pont, *noms):
    manque = [n for n in noms if n not in pont.champs()]
    if manque:
        raise Absent("champ absent du pont : " + ", ".join(manque))


def exiger_cle(plantes, *cles):
    manque = [c for c in cles if not any(c in p for p in plantes)]
    if manque:
        raise Absent("clé absente de plants[] : " + ", ".join(manque))


def vivantes(snapshot, *noms):
    """Plantes de pleine terre encore vivantes (de ces noms, s'il y en a)."""
    return [p for p in snapshot["plants"] if not p["dead"] and (not noms or p["name"] in noms)]


def signes(plante):
    return {s["cause"] for s in plante["leaf_symptoms"]}


def geste(pont, verbe, cible, outil=None, **params):
    """Un geste qui doit avoir lieu : un refus arrête le test, il n'a rien mesuré."""
    if outil:
        pris = pont.envoyer("saisir_outil", outil=outil)["result"]
        if not pris["applied"]:
            raise Absent(f"outil refusé : {pris['message']}")
    r = pont.action(verbe, cible, **params)
    if not r["applied"]:
        raise Absent(f"geste `{verbe}` refusé : {r['message']}")
    return r


def commander(pont, *objets):
    """Commande au catalogue, puis attend le colis (livré la semaine suivante)."""
    for o in objets:
        r = pont.envoyer("commander_objet", objet=o)["result"]
        if not r["applied"]:
            raise Absent(f"commande refusée : {r['message']}")
    pont.semaine()
    r = pont.envoyer("prendre_colis")["result"]
    if set(objets) - set(r["pris"]):
        raise Absent(f"colis non reçu : {r['message']}")


def temps(**genres):
    """Le temps imposé, semaine de l'année par semaine : temps(sec=range(12, 25), gel=(3,)).
    FORME SUPPOSÉE (l'exigence n'en donne que le nom, `temps_impose`) : à caler sur l'en-tête
    du protocole quand l'option existera. `temps_tenu` vérifie que le jeu en tient compte."""
    return {str(s): genre for genre, semaines in genres.items() for s in semaines}


def temps_tenu(snapshot, genre):
    """Arrête le test si le temps qu'il fait n'est pas celui qu'on a imposé."""
    ciel = snapshot["weather"]
    pleut = ciel["kind"] in ("Pluie prolongée", "Orage", "Tempête", "Neige", "Grêle")
    if not {"sec": not pleut, "pluie": pleut, "gel": ciel["t_air"] < 0 or "el" in ciel["kind"]
            and ciel["kind"].startswith("Gel")}[genre]:
        raise Absent(f"`temps_impose` absent du pont ou sans effet : {ciel['kind']} en semaine "
                     f"{snapshot['week_in_year']}, imposé {genre}")


def sous(pont, champ, plante):
    """Valeur d'un champ à la parcelle (50 cm) où est le pied de la plante."""
    g = pont.champ(champ)[plante["tile"]]
    return g["values"][int(plante["y_cm"] // 50) * g["cols"] + int(plante["x_cm"] // 50)]


def moyenne(valeurs):
    valeurs = list(valeurs)
    return sum(valeurs) / len(valeurs) if valeurs else float("nan")


def garder(moteur, nom, calcul, *args):
    """Résultat de `calcul(*args)`, gardé sur disque : relu si ni le jeu, ni la partie jouée
    n'ont changé. La partie jouée = le test jusqu'à sa ligne « # ── Lecture » : corriger la
    lecture d'une mesure ne fait pas rejouer dix ans."""
    joue = Path(sys.argv[0]).read_text("utf-8").split("# ── Lecture")[0]
    cle = json.dumps([_empreinte(Path(moteur).resolve()), VERSION, joue, nom, args])
    chemin = DOSSIER_RUNS / f"sous_sol_{hashlib.sha256(cle.encode()).hexdigest()[:20]}.json.gz"
    if not chemin.exists():
        DOSSIER_RUNS.mkdir(exist_ok=True)
        resultat = calcul(*args)
        # Écriture à côté puis renommage : une partie coupée ne passe pas pour complète.
        fd, provisoire = tempfile.mkstemp(dir=DOSSIER_RUNS)
        os.close(fd)
        with gzip.open(provisoire, "wt") as f:
            json.dump(resultat, f)
        os.replace(provisoire, chemin)
    with gzip.open(chemin, "rt") as f:
        return json.load(f)


def par_graine(fonction, graines=GRAINES):
    """{graine: fonction(graine)}, en parallèle."""
    with ThreadPoolExecutor(max_workers=len(graines)) as fils:
        return dict(zip(graines, fils.map(fonction, graines)))


def juger(exigences, graines, juge):
    """Lance `juge()` ; une donnée absente donne « non observable » pour toutes ses exigences."""
    try:
        juge()
    except Absent as a:
        for ex in exigences:
            rendre(ex, "non observable", str(a), graines)


def verdict(tenu):
    return "passe" if tenu else "échoue"
