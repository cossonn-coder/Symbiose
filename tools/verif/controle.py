#!/usr/bin/env python3
"""controle — les contrôles mécaniques de la vérification indépendante (D196).

    python3 tools/verif/controle.py imports   <dossier-epic>
    python3 tools/verif/controle.py exigences <dossier-epic>
    python3 tools/verif/controle.py inchange  <dossier-epic> <commit>
    python3 tools/verif/controle.py essais    <dossier-epic>

  imports    les tests ne connaissent pas l'intérieur du moteur (boîte noire) ;
  exigences  chacune est recevable, et tout use case est servi ;
  inchange   personne n'a touché à `verif/` depuis ce commit (le codeur, surtout) ;
  essais     chaque exigence a été jouée AVANT de demander l'accord de Nico (EX-33). L'epic Outils
             et ceux d'avant, accordés sans le champ « Essayé », n'ont pas à y passer.
Sortie 0 = conforme, 1 = fautes (une par ligne), 2 = contrôle impossible.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from exigences import dispense, ids, lire_epic   # noqa: E402

# ── (a) boîte noire ────────────────────────────────────────────────────────
# On liste ce qui est PERMIS plutôt que ce qui est interdit : un nouveau paquet du moteur
# est ainsi refusé sans qu'on ait à penser à l'ajouter ici.
PERMIS = (set(sys.stdlib_module_names) - {"importlib", "runpy", "inspect", "pkgutil"}
          | {"client_pont", "verdict", "depot_jetable", "exigences", "numpy", "PIL"})
MOTEUR = {"plants", "world", "fields", "sim", "bancs", "tests", "simserver"}
APPELS_INTERDITS = {"exec", "eval", "__import__"}
# Un chemin de source. « fields » ou « plants » SEULS restent permis : ce sont aussi une
# commande et une clé du pont.
SOURCE = re.compile(rf"\b({'|'.join(sorted(MOTEUR))})/|data/code/|\.py\b")
# Sauf nos outils, qu'un test a le droit de LANCER (DEC-25), et un nom de test seul. Les
# `.sh` de `tools/` ne sont pas dans SOURCE : rien à permettre pour eux.
OUTIL = re.compile(r"(?<![\w.-])tools/verif/\w+\.py\b|(?<![\w./-])ex_\w+\.py\b")


def _chemin_de_source(texte):
    """On retire d'abord les chemins permis : ils ne cachent pas un interdit à côté."""
    return SOURCE.search(OUTIL.sub(" ", texte))


def _docstrings(arbre):
    """Les chaînes posées seules (docstrings) : du commentaire, pas un chemin lu."""
    return {id(n.value) for n in ast.walk(arbre) if isinstance(n, ast.Expr)}


def fautes_python(source, voisins=frozenset()):
    arbre, fautes = ast.parse(source), []
    docs = _docstrings(arbre)
    for n in ast.walk(arbre):
        noms = []
        if isinstance(n, ast.Import):
            noms = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            noms = [n.module or "."]
        for nom in noms:
            tete = nom.split(".")[0]
            if tete in MOTEUR or tete not in PERMIS | voisins:
                fautes.append(f"ligne {n.lineno} : import interdit « {nom} »")
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) in APPELS_INTERDITS:
            fautes.append(f"ligne {n.lineno} : appel interdit « {n.func.id} »")
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs \
                and _chemin_de_source(n.value):
            fautes.append(f"ligne {n.lineno} : chemin de source « {n.value[:80]} »")
    return fautes


def controle_imports(epic):
    dossier, fautes = Path(epic) / "verif", []
    if not dossier.is_dir():
        raise FileNotFoundError(dossier)
    voisins = frozenset(f.stem for f in dossier.rglob("*.py"))
    for f in sorted(dossier.rglob("*")):
        rel = f.relative_to(dossier)
        if f.suffix == ".py":
            fautes += [f"{rel}, {x}" for x in fautes_python(f.read_text("utf-8"), voisins)]
        elif f.suffix == ".sh":
            fautes += [f"{rel}, ligne {i} : chemin de source" for i, li in
                       enumerate(f.read_text("utf-8").splitlines(), 1) if _chemin_de_source(li)]
    return fautes


# ── (b) exigences recevables, use cases couverts ───────────────────────────
PROTOCOLE = ("Observer", "Où", "Monde", "Graines", "Durée", "Seuil")
VALEURS = {"Genre": ("nouveauté", "non-régression"),
           "Preuve": ("machine", "image", "Nico"),
           "État": ("à tester", "passe", "échoue", "non observable", "à jouer par Nico")}
DISPENSES = ("Coupure", "Graine neuve")   # facultatifs
CREUX = re.compile(r"^(|[-?.…\s]+|(à (définir|préciser|voir)|todo|tbd|sans objet)\b.*)$", re.I)


def controle_exigences(epic):
    cas, exigences, sprints = lire_epic(epic)
    fautes = [] if cas and exigences else ["aucun use case ou aucune exigence lisible"]
    vus = [b["id"] for b in cas + exigences]
    fautes += [f"{i} : identifiant en double" for i in sorted({i for i in vus if vus.count(i) > 1})]
    servis = {c["id"]: set() for c in cas}
    for e in exigences:
        champs, ex = e["champs"], e["id"]
        for nom in PROTOCOLE:
            valeur = champs.get(nom, "")
            # Seul Nico peut juger sans mesure ; « sans objet » ne vaut que pour lui.
            if CREUX.match(valeur) and not (champs.get("Preuve") == "Nico"
                                            and valeur == "sans objet"):
                fautes.append(f"{ex} : protocole incomplet, « {nom} » vide")
        if champs.get("Preuve") != "Nico" and not re.search(r"\d", champs.get("Graines", "")):
            fautes.append(f"{ex} : aucune graine chiffrée")
        for nom, permis in VALEURS.items():
            if champs.get(nom) not in permis:
                fautes.append(f"{ex} : {nom} = {champs.get(nom)!r}, attendu {permis}")
        for nom in DISPENSES:
            if nom in champs and CREUX.match(dispense(e, nom) or ""):
                fautes.append(f"{ex} : {nom} = {champs[nom]!r}, attendu « non, <raison> »")
        if champs.get("Sprint", "").strip("`") not in sprints:
            fautes.append(f"{ex} : sprint absent de 00_epic.md ({champs.get('Sprint')!r})")
        sert = champs.get("Sert", "")
        if not ids(sert, "UC") and not re.match(r"règle : \S", sert):
            fautes.append(f"{ex} : ne sert ni un UC ni une « règle : … »")
        for uc in ids(sert, "UC"):
            if uc in servis:
                servis[uc].add(ex)
            else:
                fautes.append(f"{ex} : {uc} n'existe pas")
    for c in cas:
        for nom in ("Situation", "Nico fait", "Nico voit"):
            if CREUX.match(c["champs"].get(nom, "")):
                fautes.append(f"{c['id']} : « {nom} » vide")
        cites = set(ids(c["champs"].get("Exigences", ""), "EX"))
        if not servis[c["id"]]:
            fautes.append(f"{c['id']} : aucune exigence ne le sert")
        elif cites != servis[c["id"]]:
            fautes.append(f"{c['id']} : cite {sorted(cites)}, servi par {sorted(servis[c['id']])}")
    return fautes


# ── (c) exigences essayées avant l'accord ──────────────────────────────────
AVIS = "avertissement : "   # se lit, ne refuse pas
IMPOSSIBLE = re.compile(r"impossible avant le code\s*[,:]\s*(.*)$", re.I)
REPERE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b(?:EX|DEC|UC)-\d+\b")   # des chiffres, pas une mesure

BANC = re.compile(r"\bbanc\b|tuile d'essai", re.I)
IMPOSE = re.compile(r"temps_impose|\b(?:impos|command)ée?s?\b", re.I)
JARDIN = re.compile(r"\b(?:full|propre)\b")
PLANTE = r"(?:plante|pied|arbre|arbuste|vivace|herbacée|levée)s?\b"
PART = re.compile(rf"(?:\b(?:part|proportion|moitié|tiers|quart)|%)\s+des?\s+(?:\w+\s+)?{PLANTE}", re.I)
# « au moins 20 plantes », « 20 jeunes plantes au moins » ; « au moins 20 % des plantes » n'en est pas un.
MINIMUM = re.compile(rf"(?:au moins|minimum|≥)\W*\d+ (?:[^\W\d]+ )?{PLANTE}"
                     rf"|\d+ (?:[^\W\d]+ )?{PLANTE} au (?:moins|minimum)", re.I)


def _protocole(e):
    return " ; ".join(e["champs"].get(nom, "") for nom in PROTOCOLE)


def faute_essai(valeur):
    """Ce qui manque au champ « Essayé », ou None s'il est recevable."""
    if CREUX.match(valeur):
        return "pas d'essai, « Essayé » absent ou vide"
    if valeur.lower().startswith("impossible"):
        raison = IMPOSSIBLE.match(valeur)
        if not raison or CREUX.match(raison[1]):
            return "« impossible » sans raison, attendu « impossible avant le code, <raison> »"
    elif not re.search(r"\d", REPERE.sub("", valeur)):
        return "« Essayé » sans mesure chiffrée"
    return None


def avertissements(exigences):
    """Deux leçons d'audit : une preuve vraie au banc seulement, une part comptée sur trop peu."""
    def artificielle(e):
        return BANC.search(e["champs"].get("Monde", "")) or IMPOSE.search(_protocole(e))

    def ordinaire(e):
        return JARDIN.search(e["champs"].get("Monde", "")) and not artificielle(e)

    def liees(a, b):   # une jumelle se déclare en citant l'autre, dans un champ quelconque
        return (b["id"] in ids(" ".join(a["champs"].values()), "EX")
                or a["id"] in ids(" ".join(b["champs"].values()), "EX"))

    avis = []
    for e in exigences:
        champs, protocole = e["champs"], _protocole(e)
        if champs.get("Preuve") == "Nico" or champs.get("Monde", "").startswith("sans monde"):
            continue
        if champs.get("Genre") == "nouveauté" and artificielle(e) \
                and not any(ordinaire(j) and liees(e, j) for j in exigences):
            avis.append(f"{AVIS}{e['id']} : banc ou temps imposé, sans jumelle dans un jardin ordinaire")
        if PART.search(protocole) and not MINIMUM.search(protocole):
            avis.append(f"{AVIS}{e['id']} : part comptée sur des plantes, sans nombre minimal écrit")
    return avis


def controle_essais(epic):
    _, exigences, _ = lire_epic(epic)
    fautes = [] if exigences else ["aucune exigence lisible"]
    a_essayer = [e for e in exigences if e["champs"].get("Preuve") != "Nico"]
    for e in a_essayer:
        if faute := faute_essai(e["champs"].get("Essayé", "")):
            fautes.append(f"{e['id']} : {faute}")
    nouveautes = [e for e in a_essayer if e["champs"].get("Genre") == "nouveauté"]
    impossibles = [e["id"] for e in nouveautes if IMPOSSIBLE.match(e["champs"].get("Essayé", ""))]
    if 3 * len(impossibles) > len(nouveautes):   # seuil choisi le 2027-01-01, à revoir après deux epics
        fautes += [f"{ex} : « impossible avant le code », comme {len(impossibles)} nouveautés sur "
                   f"{len(nouveautes)} ; un tiers au plus" for ex in impossibles]
    return fautes + avertissements(exigences)


# ── (d) verif/ inchangé ────────────────────────────────────────────────────
def controle_inchange(epic, commit):
    """Compare le DISQUE au commit : attrape le modifié, le commité depuis, le nouveau."""
    dossier = Path(epic).resolve()

    def git(*args):
        r = subprocess.run(["git", "-C", str(dossier), *args], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(r.stderr.strip())
        return r.stdout.splitlines()

    if not git("ls-tree", "-r", "--name-only", commit, "--", "verif"):
        raise ValueError(f"verif/ n'existe pas au commit {commit} : rien à comparer")
    return ([f"modifié depuis {commit} : {li}" for li in
             git("diff", "--name-status", "--no-renames", commit, "--", "verif")]
            + [f"nouveau, non commité : {li}" for li in
               git("ls-files", "--others", "--exclude-standard", "--", "verif")])


CONTROLES = {"imports": (controle_imports, 1), "exigences": (controle_exigences, 1),
             "inchange": (controle_inchange, 2), "essais": (controle_essais, 1)}


def main(argv):
    if not argv or argv[0] not in CONTROLES or len(argv) - 1 != CONTROLES[argv[0]][1]:
        print(__doc__)
        return 2
    try:
        lignes = CONTROLES[argv[0]][0](*argv[1:])
    except (OSError, ValueError, SyntaxError) as e:
        print(f"contrôle {argv[0]} impossible : {e}")
        return 2
    fautes = [li for li in lignes if not li.startswith(AVIS)]
    print("\n".join(lignes + ([] if fautes else [f"contrôle {argv[0]} : conforme"])))
    return 1 if fautes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
