#!/usr/bin/env python3
"""page_epic — produire la page de l'epic (écran d'ordinateur, lisible sur téléphone), depuis ses fichiers.

    python3 -B tools/verif/page_epic.py <dossier-epic> [--sortie fichier.html]

Écrit `<epic>/page/index.html`, un seul fichier autonome. Il ne se modifie jamais à la main :
la référence reste dans les `.md`. Ce script ne publie rien, c'est `/epic` qui le fait.
Un fichier pas encore écrit (exigences, dossiers…) donne une vue vide, pas une erreur.

Sortie 0 = page écrite, 1 = fautes à corriger dans les fichiers (rien n'est écrit), 2 = pas d'epic.
Formats : gabarits de `.claude/skills/epic/gabarits/`. Habillage : `tools/verif/page/`.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

from exigences import ids, lire_blocs

ICI = Path(__file__).resolve().parent / "page"
ETAGES = ("air", "surface", "sol", "fond")
DESSINS = ("plante", "racines", "champignon", "terre", "eau", "bois", "animal", "objet")
ETATS_FLUX = ("existe", "à moitié", "manque")
DECISION = re.compile(r"^(à prendre|prise le \d{4}-\d\d-\d\d)$")
PRIVE = re.compile(r"/home/\w+|[\w.+-]+@[\w-]+\.\w+|[A-Z]:\\Users")


def lire(fichier):
    """Texte d'un fichier, sans ses commentaires HTML ; vide s'il n'existe pas encore."""
    if not fichier.is_file():
        return ""
    return re.sub(r"<!--.*?-->", "", fichier.read_text(encoding="utf-8"), flags=re.S)


def blocs(fichier, prefixe):
    if not fichier.is_file():
        return []
    return [b for b in lire_blocs(fichier) if b["id"].startswith(prefixe)]


def tableau(texte):
    """Lignes du premier tableau Markdown de `texte`, sans son en-tête."""
    lignes = [[c.strip() for c in l.strip().strip("|").split("|")]
              for l in texte.splitlines() if l.startswith("|")]
    return lignes[2:]


def sections(texte):
    """[(titre, corps)] des titres « ## »."""
    morceaux = re.split(r"^## (.+)$", texte, flags=re.M)[1:]
    return [(t.strip(), c.strip()) for t, c in zip(morceaux[::2], morceaux[1::2])]


def paragraphes(corps):
    """Corps d'une section → [{puce, texte}] ; une ligne qui n'ouvre rien continue la précédente."""
    rendu, ouvert = [], False
    for ligne in corps.splitlines():
        if not ligne.strip():
            ouvert = False
        elif ligne.startswith("- "):
            rendu.append({"puce": True, "texte": ligne[2:].strip()})
            ouvert = True
        elif ouvert:
            rendu[-1]["texte"] += " " + ligne.strip()
        else:
            rendu.append({"puce": False, "texte": ligne.strip()})
            ouvert = True
    return rendu


def titre_sprint(nom):
    """Titre du carnet du sprint, avec ses accents ; à défaut, le nom du dossier."""
    for fichier in (ICI.parents[2] / "sprints").glob(f"*/*/{nom}/00_etat.md"):
        trouve = re.search(r"^# Sprint (.+?)(?: — état)?$", lire(fichier), re.M)
        if trouve:
            return trouve[1].capitalize()
    return nom.removeprefix("sprint_").replace("_", " ").capitalize()


def lire_etat(epic):
    texte = lire(epic / "00_epic.md")
    parties = dict(sections(texte))

    def ligne(nom):
        trouve = re.search(rf"^\*\*{nom}\*\* : ?(.*)$", texte, re.M)
        return trouve[1].strip() if trouve else ""

    titre = re.search(r"^# (.+)$", texte, re.M)
    etape = re.match(r"\d", ligne("Étape"))
    return {
        "titre": re.sub(r"^EPIC\s+|\s+— état$", "", titre[1]) if titre else epic.name,
        "etape": int(etape[0]) if etape else 1,
        "accords": ligne("Accords de Nico"),
        "note": ligne("Note de page"),
        "sprints": [{"nom": l[0].strip("`"), "titre": titre_sprint(l[0].strip("`")), "etat": l[2]}
                    for l in tableau(parties.get("Sprints, dans l'ordre", "")) if len(l) > 2],
        "reprise": paragraphes(parties.get("§REPRISE", "")),
    }


def lire_carte(epic, fautes):
    fichier = epic / "dossiers" / "carte.md"
    acteurs = [{"id": b["id"], "nom": b["phrase"], **b["champs"]} for b in blocs(fichier, "AC")]
    noms = [a["nom"] for a in acteurs]
    for a in acteurs:
        for nom, permis in (("Étage", ETAGES), ("Dessin", DESSINS)):
            if a.get(nom) not in permis:
                fautes.append(f"carte, {a['nom']} : {nom} = {a.get(nom)!r}, attendu {permis}")
        for nom in ("Nature", "Existe", "Manque"):
            if not a.get(nom):
                fautes.append(f"carte, {a['nom']} : « {nom} » vide")
        if noms.count(a["nom"]) > 1:
            fautes.append(f"carte, {a['nom']} : nom en double")
    flux = []
    for l in tableau(dict(sections(lire(fichier))).get("Flux", "")):
        if len(l) != 4:
            fautes.append(f"carte, flux illisible (4 cellules attendues) : {' | '.join(l)}")
            continue
        fautes += [f"carte, flux « {l[2]} » : acteur inconnu {n!r}" for n in l[:2] if n not in noms]
        if l[3] not in ETATS_FLUX:
            fautes.append(f"carte, flux « {l[2]} » : état {l[3]!r}, attendu {ETATS_FLUX}")
        flux.append(dict(zip(("de", "vers", "quoi", "etat"), l)))
    return {"acteurs": acteurs, "flux": flux}


def lire_themes(epic, fautes):
    themes, decisions = [], []
    for fichier in sorted((epic / "dossiers").glob("*.md")):
        if fichier.name == "carte.md":
            continue
        texte = lire(fichier)
        titre = re.search(r"^# (.+)$", texte, re.M)
        nom = titre[1].strip() if titre else fichier.stem
        intro = re.split(r"^## ", texte, maxsplit=1, flags=re.M)[0]
        vues = [{"titre": t, "corps": paragraphes(c)}
                for t, c in sections(texte) if t != "Décisions"]
        if not titre or not vues:
            fautes.append(f"{fichier.name} : titre « # » ou sections « ## » absents")
        if any(p["texte"].startswith("|") for v in vues for p in v["corps"]):
            fautes.append(f"{fichier.name} : tableau dans une section, écrire des puces")
        themes.append({"nom": nom, "vues": vues,
                       "bref": paragraphes(re.sub(r"^# .+$", "", intro, flags=re.M))})
        for b in blocs(fichier, "DEC"):
            if not DECISION.match(b["champs"].get("État", "")):
                fautes.append(f"{b['id']} : État = {b['champs'].get('État')!r}, attendu "
                              "« à prendre » ou « prise le AAAA-MM-JJ »")
            decisions.append({"id": b["id"], "phrase": b["phrase"], "theme": nom, **b["champs"]})
    vus = [d["id"] for d in decisions]
    fautes += [f"{i} : décision en double" for i in sorted({i for i in vus if vus.count(i) > 1})]
    return themes, decisions


def dernieres_mesures(epic, sprints):
    """{EX-n: dernier verdict}, lu dans les tableaux de `verif/verdicts_<date>_<étape>[_n].md`."""
    ordre = {"base": 0, **{s["nom"]: i + 1 for i, s in enumerate(sprints)}}
    fichiers = []
    for f in (epic / "verif").glob("verdicts_*.md"):
        nom = re.match(r"verdicts_(\d{4}-\d\d-\d\d)_(.+)$", f.stem)
        if nom:
            etape, passe = nom[2], 1
            if etape not in ordre and (suite := re.match(r"(.+)_(\d+)$", etape)):
                etape, passe = suite[1], int(suite[2])
            fichiers.append(((nom[1], ordre.get(etape, 99), passe), etape, f))
    mesures = {}
    for (date, _, _), etape, f in sorted(fichiers, key=lambda x: x[0]):
        for l in tableau(lire(f)):
            if len(l) >= 5 and (ex := re.match(r"EX-\d+", l[0])):
                mesures[ex[0]] = {"date": date, "base": etape == "base", "verdict": l[2],
                                  "mesure": l[3], "graines": l[4]}
    return mesures


def rassembler(epic):
    fautes = []
    etat = lire_etat(epic)
    themes, decisions = lire_themes(epic, fautes)
    mesures = dernieres_mesures(epic, etat["sprints"])
    exigences = [{"id": b["id"], "phrase": b["phrase"], "sert": ids(b["champs"].get("Sert", ""), "UC"),
                  "champs": b["champs"], "mesure": mesures.get(b["id"])}
                 for b in blocs(epic / "02_exigences.md", "EX")]
    donnees = {**etat, "carte": lire_carte(epic, fautes), "themes": themes, "decisions": decisions,
               "cas": blocs(epic / "01_cahier_des_charges.md", "UC"), "exigences": exigences}
    return donnees, fautes


def anonyme(v):
    """La page ne porte aucun nom de personne : « Nico » y devient « le joueur »."""
    if isinstance(v, dict):
        return {anonyme(k): anonyme(x) for k, x in v.items()}
    if isinstance(v, list):
        return [anonyme(x) for x in v]
    if not isinstance(v, str):
        return v
    for motif, mis in ((r"\bde Nico\b", "du joueur"), (r"\bà Nico\b", "au joueur"),
                       (r"(^|[.!?] )Nico\b", r"\1Le joueur"), (r"\bNico\b", "le joueur")):
        v = re.sub(motif, mis, v)
    return v


def assembler(donnees):
    titre = html.escape(donnees["titre"])
    # « < » échappé : aucun texte des fichiers ne peut fermer la balise <script>.
    donnees = json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c")
    page = (ICI / "gabarit.html").read_text(encoding="utf-8")
    for repere, texte in (("/*TITRE*/", titre),
                          ("/*STYLE*/", (ICI / "style.css").read_text(encoding="utf-8")),
                          ("/*CARTE*/", (ICI / "carte.js").read_text(encoding="utf-8")),
                          ("/*VUES*/", (ICI / "vues.js").read_text(encoding="utf-8")),
                          ("/*DONNEES*/", donnees)):  # en dernier : son texte n'est pas relu
        page = page.replace(repere, texte)
    return page


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("epic")
    p.add_argument("--sortie")
    a = p.parse_args()
    epic = Path(a.epic)
    if not (epic / "00_epic.md").is_file():
        print(f"{epic}/00_epic.md introuvable")
        return 2
    donnees, fautes = rassembler(epic)
    donnees = anonyme(donnees)
    fautes += [f"donnée personnelle à retirer : {x}"
               for x in sorted(set(PRIVE.findall(json.dumps(donnees, ensure_ascii=False))))]
    if fautes:
        print("Page non écrite :\n" + "\n".join(f"- {f}" for f in fautes))
        return 1
    sortie = Path(a.sortie) if a.sortie else epic / "page" / "index.html"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(assembler(donnees), encoding="utf-8")
    print(f"Page écrite : {sortie.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
