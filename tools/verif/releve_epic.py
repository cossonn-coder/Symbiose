#!/usr/bin/env python3
"""releve_epic — les faits d'un epic, avant / après, pour le skill `/audit-epic`.

    python3 -B tools/verif/releve_epic.py <dossier-epic> [--depuis COMMIT]  → Markdown

Rien n'est jugé ici, tout est compté dans git : l'audit ne part pas du récit de ceux qui ont
fait le travail. « Avant » = la ligne **Départ** de `00_epic.md`, sinon `--depuis`.

Le cœur est la section 2, ce qui a été DÉBRANCHÉ : une fonction ou une constante du jeu que le
code utilisait avant et que plus rien n'utilise. Cas d'école, epic Sous-sol : la chaleur et le
vent ne séchaient plus la terre, écrit dans une consigne, jamais dit à Nico (DEC-39).
"""
import argparse
import ast
import io
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
from exigences import lire_blocs   # noqa: E402

RACINE = Path(__file__).resolve().parents[2]
MOTEUR = "data/code"
# Une perte que l'auteur a écrite sans la crier. On cherche l'aveu, pas l'intention.
AVEU = re.compile(r"supplant|ne (?:sert|servent|pèse|pèsent|lit|lisent|compte|comptent|joue|jouent)"
                  r" plus|n'est plus (?:lu|appel|utilis)|n'agi(?:t|ssent) plus|plus appelé", re.I)
FAMILLES = (("tests", rf"^{MOTEUR}/tests/"), ("pont", rf"^{MOTEUR}/tools/"),
            ("moteur", rf"^{MOTEUR}/"), ("vue Godot", r"\.(cs|gdshader|gdshaderinc|tscn)$"),
            ("outils", r"^(tools|\.claude)/"), ("textes", r"\.md$"))


def git(*args, brut=False):
    r = subprocess.run(["git", "-C", str(RACINE), *args], capture_output=True)
    if r.returncode:
        raise SystemExit(f"git {args[0]} : {r.stderr.decode()[-300:]}")
    return r.stdout if brut else r.stdout.decode("utf-8", "replace")


def depart(epic):
    m = re.search(r"^\*\*Départ\*\* : `([0-9a-f]{7,})`", (epic / "00_epic.md").read_text("utf-8"), re.M)
    if not m:
        raise SystemExit("pas de ligne « **Départ** : `commit` » dans 00_epic.md : donner --depuis")
    return m[1]


# ── Ce qui est débranché ───────────────────────────────────────────────────
def noms(dossier):
    """(définitions {nom: fichier}, usages {nom: nombre}) du jeu, tests exclus. L'arbre
    syntaxique ignore commentaires et docstrings ; un import seul n'est pas un usage."""
    definis, usages = {}, Counter()
    for f in sorted(dossier.rglob("*.py")):
        rel = f.relative_to(dossier)
        if rel.parts[0] == "tests" or rel.name.startswith("test_"):
            continue
        for n in ast.walk(ast.parse(f.read_text("utf-8"))):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                definis.setdefault(n.name, str(rel))
            elif isinstance(n, ast.Name):
                if isinstance(n.ctx, ast.Load):
                    usages[n.id] += 1
                elif n.id.isupper() and len(n.id) > 2:
                    definis.setdefault(n.id, str(rel))
            elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
                usages[n.attr] += 1
    return definis, usages


def debranches(avant, apres):
    (da, ua), (dp, up) = noms(avant), noms(apres)
    lignes = []
    for nom, f in sorted(da.items(), key=lambda x: (x[1], x[0])):
        if ua[nom] and not up[nom] and not nom.startswith("__"):
            etat = "gardé, plus utilisé" if nom in dp else "supprimé"
            lignes.append(f"| `{nom}` | `{f}` | {ua[nom]} | {etat} |")
    return lignes


# ── Ce qui a changé dans les textes et les tests ───────────────────────────
def lignes_diff(debut, *chemins):
    """(fichier, signe, texte) des lignes ajoutées ou retirées depuis `debut`."""
    fichier = ""
    for li in git("diff", "--unified=0", "--no-renames", debut, "HEAD", "--", *chemins).splitlines():
        if li.startswith(("+++ b/", "--- a/")):
            fichier = li[6:]
        elif li[:1] in "+-" and not li.startswith(("+++", "---")):
            yield fichier, li[0], li[1:].strip()


def aveux(debut):
    vus = []
    for f, signe, texte in lignes_diff(debut, MOTEUR, "sprints", "docs", "*.cs"):
        if signe == "+" and AVEU.search(texte) and "/verif/" not in f:
            i = AVEU.search(texte).start()
            vus.append(f"- `{f}` : …{texte[max(0, i - 130):i + 130]}…")
    return vus


def attentes(debut):
    """Vérifications retirées ou réécrites dans des tests qui existaient avant."""
    anciens = set(git("ls-tree", "-r", "--name-only", debut, "--", f"{MOTEUR}/tests").splitlines())
    ote, mis, neufs = Counter(), Counter(), set()
    for f, signe, texte in lignes_diff(debut, f"{MOTEUR}/tests"):
        if f not in anciens:
            neufs.add(f)
        elif re.match(r"(check|assert)\b", texte):
            (mis if signe == "+" else ote)[f] += 1
    finis = [f for f in anciens if not (RACINE / f).exists()]
    return ([f"| `{f}` | {ote[f]} | {mis[f]} |" for f, _ in ote.most_common()],
            sorted(neufs), sorted(finis))


def exigences_changees(epic, debut):
    rel = (epic / "02_exigences.md").resolve().relative_to(RACINE)
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as t:
        t.write(git("show", f"{debut}:{rel}"))
        t.flush()
        avant = {b["id"]: b for b in lire_blocs(t.name)}
    apres = {b["id"]: b for b in lire_blocs(epic / "02_exigences.md")}
    lignes = [f"- **{i}** : {'ajoutée' if i in apres else 'RETIRÉE'} ({(apres.get(i) or avant[i])['phrase']})"
              for i in sorted(avant.keys() ^ apres.keys())]
    for i, b in apres.items():
        for champ, neuf in b["champs"].items():
            vieux = avant.get(i, b)["champs"].get(champ, "")
            if champ != "État" and vieux != neuf:
                lignes.append(f"- **{i}**, {champ} : « {vieux} » → « {neuf} »")
    return lignes


def dettes(debut):
    def lire(texte):
        return {m[1]: m[2] for m in re.finditer(r"^\| (D\d+) \| (.*)$", texte, re.M)}
    avant, apres = lire(git("show", f"{debut}:DETTE.md")), lire((RACINE / "DETTE.md").read_text("utf-8"))
    def closes(d):
        return {k for k, v in d.items() if "CLOSE" in v[:200] or "✅" in v[:60]}
    return (sorted(apres.keys() - avant.keys()), sorted(closes(apres) - closes(avant)),
            sorted(k for k in avant.keys() & apres.keys() if avant[k] != apres[k]))


def tailles(fichiers):
    if not fichiers:
        return []
    r = subprocess.run([sys.executable, "-B", str(RACINE / "tools/compte_ldc.py"), *fichiers],
                       capture_output=True, text=True, cwd=RACINE)
    vus = re.findall(r"^\W*?(\S+\.(?:py|cs))\s+(\d+)\s+(\d+)", r.stdout, re.M)
    return [f"- `{f}` : {code} lignes de code" for f, _, code in vus if int(code) > 300]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("epic")
    p.add_argument("--depuis")
    a = p.parse_args()
    epic = Path(a.epic).resolve()
    debut = a.depuis or depart(epic)
    etat = (epic / "00_epic.md").read_text("utf-8")

    def dire(titre, lignes, vide="rien"):
        print(f"\n## {titre}\n" + ("\n".join(lignes) if lignes else vide))

    print(f"# Relevé de {epic.name}, de `{debut}` à `{git('rev-parse', '--short', 'HEAD').strip()}`")
    familles, touches = Counter(), []
    for li in git("diff", "--numstat", "--no-renames", debut, "HEAD").splitlines():
        plus, moins, f = li.split("\t")
        nom = next((n for n, m in FAMILLES if re.search(m, f)), "autres")
        familles[nom, "f"] += 1
        familles[nom, "+"] += int(plus) if plus.isdigit() else 0
        familles[nom, "-"] += int(moins) if moins.isdigit() else 0
        if f.endswith((".py", ".cs")) and (RACINE / f).exists():
            touches.append(f)
    dire("1. Ampleur", ["| Famille | Fichiers | Lignes + | Lignes - |", "|---|---|---|---|"]
         + [f"| {n} | {familles[n, 'f']} | {familles[n, '+']} | {familles[n, '-']} |"
            for n in dict.fromkeys(k for k, _ in familles)])

    with tempfile.TemporaryDirectory() as t:
        with tarfile.open(fileobj=io.BytesIO(git("archive", debut, MOTEUR, brut=True))) as tar:
            tar.extractall(t, filter="data")
        coupes = debranches(Path(t) / MOTEUR, RACINE / MOTEUR)
    dire("2. Débranché : utilisé par le jeu avant, par rien maintenant (hors tests)",
         coupes and ["| Nom | Fichier d'avant | Usages avant | Aujourd'hui |", "|---|---|---|---|"] + coupes)
    print("Limite : une fonction encore appelée pour les pots seulement, ou un nom porté par deux choses, n'est pas vue.")
    dire("3. Pertes avouées dans les textes ou les commentaires", aveux(debut))
    changees, neufs, finis = attentes(debut)
    dire("4. Vérifications retirées ou réécrites dans des tests d'avant",
         changees and ["| Test | Retirées | Ajoutées |", "|---|---|---|"] + changees)
    print(f"Tests neufs : {len(neufs)}. Tests disparus : {', '.join(finis) or 'aucun'}.")
    dire("5. Exigences changées depuis l'accord", exigences_changees(epic, debut))
    ouvertes, closes, retouchees = dettes(debut)
    dire("6. Dettes", [f"- ouvertes : {', '.join(ouvertes) or 'aucune'}", f"- closes : {', '.join(closes) or 'aucune'}",
                       f"- retouchées : {', '.join(retouchees) or 'aucune'}"])
    sujets = git("log", "--format=%h %s", f"{debut}..HEAD").splitlines()
    dire("7. Golden re-figé", [f"- {s}" for s in sujets if re.search(r"golden re-figé", s)])
    dire("8. Fichiers touchés au-dessus de 300 lignes de code", tailles(touches))
    dire("9. Restes", [f"- mis de côté : {s}" for s in git("stash", "list").splitlines()]
         + [f"- non commité : {s}" for s in git("status", "--short").splitlines()]
         + [f"- `{f}` : {x[:160]}" for f, s, x in lignes_diff(debut, MOTEUR, "*.cs") if s == "+"
            and re.search(r"\b(TODO|FIXME|XXX)\b", x)])
    dire("10. Conduite de l'epic", [f"- commits : {len(sujets)}, dont corrections : "
                                    f"{sum('correction' in s for s in sujets)}"])
    for titre in ("Arrêts de l'epic", "Quota mesuré", "Découvertes triées", "À regarder à la recette"):
        m = re.search(rf"^## {titre}\n(.*?)(?=^## |\Z)", etat, re.M | re.S)
        lignes = [li for li in (m[1] if m else "").splitlines() if li.startswith("|")]
        print(f"- {titre} : {max(0, len(lignes) - 2)} lignes, à lire dans `00_epic.md`")


if __name__ == "__main__":
    main()
