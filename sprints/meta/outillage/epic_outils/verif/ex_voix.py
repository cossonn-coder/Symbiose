"""EX-22 et EX-23 : ce que les êtres du jardin disent à qui a mangé un psilocybe."""
import re
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from client_pont import Pont
from commun import bilan, juger, memo
from verdict import graines_visees, moteur_vise

MOTEUR = moteur_vise()
DEUX, TROIS = graines_visees(42, 7), graines_visees(42, 7, 2026)


def manger_psilocybe(p):
    """En fait pousser un (commande `debug`), le mange, et rend la réponse du jeu."""
    pousses = p.envoyer("debug", op="carpophore", tile="E", r=3, c=3)["carpophores"]["E"]
    r, c, *_, place, _ = [x for x in pousses if x[6] == "psilocybe"][-1]
    return p.action("manger", {"tile": "E", "carpophore": [r, c, place]})


# ── EX-22 ──────────────────────────────────────────────────────────────────
def tour(g):
    with Pont(MOTEUR) as p:
        p.init("full", g)
        for _ in range(30):
            p.semaine()
        avant = p.envoyer("journal_plantes")
        geste = manger_psilocybe(p)
        s = p.snapshot()
        return {"avant": avant, "geste": geste, "apres": p.envoyer("journal_plantes"),
                "plantes": [{k: a[k] for k in ("name", "tile", "x_cm", "y_cm", "vitalite")}
                            for a in s["plants"] if not a["dead"]],
                "en_pot": sum(not a["dead"] for c in s["containers"] for a in c["plants"])}


def ou(x):
    return x["tile"], round(x["x_cm"], 1), round(x["y_cm"], 1)


def ex22():
    with ThreadPoolExecutor() as fils:
        tours = list(fils.map(lambda g: memo(MOTEUR, ["tour", g], lambda: tour(g)), DEUX))
    points = {}
    for g, t in zip(DEUX, tours):
        if t["geste"].get("vision") != "vision":
            return None, f"pas de vision : {t['geste']['message']}"
        lignes, vivantes = t["apres"]["lignes"], {ou(a): a for a in t["plantes"]}
        places = Counter(ou(li) for li in lignes if ou(li) in vivantes)
        graves = [li["gravite"] for li in lignes]
        vit = [vivantes[ou(li)]["vitalite"] for li in lignes if ou(li) in vivantes]
        quart = max(1, len(vit) // 4)
        # Les plantes en pot n'ont pas de tuile dans le snapshot : une ligne pour elles est permise.
        en_trop = len(lignes) - sum(places.values())
        points |= {f"graine {g} : {nom}": ok for nom, ok in {
            "une ligne par plante vivante": set(places) == set(vivantes)
                and set(places.values()) == {1} and 0 <= en_trop <= t["en_pot"],
            "nom français": all(vivantes[ou(li)]["name"].lower() in li["nom"].lower()
                                for li in lignes if ou(li) in vivantes),
            "place, ressenti, depuis quand": bool(lignes) and all(
                str(li["place"]).strip() and li["phrases"] and all(li["phrases"])
                and li["depuis"] >= 0 for li in lignes),
            "les plus graves d'abord": graves == sorted(graves, reverse=True),
            "et ce sont bien les plus mal en point":
                bool(vit) and sum(vit[:quart]) <= sum(vit[-quart:]),
            "la page écrite les nomme toutes": all(li["nom"] in t["apres"]["texte"] for li in lignes),
            "vide sans psilocybe": not t["avant"]["vision"] and t["avant"]["lignes"] == []
                and t["avant"]["texte"] == ""}.items()}
    ok, mesure = bilan(points)
    return ok, (f"{mesure} ; {[len(t['apres']['lignes']) for t in tours]} lignes pour "
                f"{[len(t['plantes']) for t in tours]} plantes")


# ── EX-23 ──────────────────────────────────────────────────────────────────
# Une bête qui se plaît, dans les mots que le jeu emploie.
CONTENTE = re.compile(r"me convient|de quoi vivre|suis bien|me va\b|me pla[iî]|rien ne me manque"
                      r"|ne change rien|ne manque de rien", re.I)
ARTICLE = re.compile(r"(?:\b(?:le|la|les|un|une|des|du|au|aux|ce|cet|cette|ces|mon|ma|mes|chaque)\s+"
                     r"(?:(?:autre|jeune|vieux|vieil|vieille|grand|grande)\s+)?|\bl['’])$")


def sans_accent(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def noms_nus(phrase, motif):
    """Les noms d'êtres du jardin que la phrase cite sans article."""
    p = sans_accent(phrase)
    return [m[0] for m in motif.finditer(p) if not ARTICLE.search(p[:m.start()])]


def ecoute(g):
    """Chaque semaine d'une année, toutes les plantes et toutes les bêtes parlent."""
    with Pont(MOTEUR) as p:
        p.init("full", g)
        legende = p.envoyer("legende")
        rare = legende["nourriture"]["suffisante"]
        compte, exemples, noms, phrases = Counter(), {}, set(legende["faune"]), set()
        for _ in range(52):
            s = p.semaine()
            if not s["player"]["vision"]["active"]:
                manger_psilocybe(p)
                if not p.snapshot()["player"]["vision"]["active"]:
                    return {"muet": s["week"]}

            def parler(**cible):
                dites = p.envoyer("parler", **cible)["phrases"]
                phrases.update(dites)
                return dites

            for a in s["plants"]:
                if a["dead"]:
                    continue
                noms.add(a["name"])
                dit = parler(tile=a["tile"], x_cm=a["x_cm"], y_cm=a["y_cm"])
                soif = [x["intensity"] for x in a["leaf_symptoms"] if x["cause"] == "secheresse"]
                if soif:
                    compte["flétries"] += 1
                    if not any("soif" in f.lower() for f in dit):
                        compte["soif tue"] += 1
                        compte["soif tue, signe ≥ 0,3"] += soif[0] >= 0.3
                        exemples.setdefault("soif", f"{a['name']} semaine {s['week']} : {dit}")
            for tuile, betes in s["sprites"].items():
                for espece, individus in betes.items():
                    for r, c in {(x[0], x[1]) for x in individus if x[4] < rare}:
                        dit = parler(espece=espece, tile=tuile, r=r, c=c)
                        compte["bêtes affamées"] += 1
                        if any(CONTENTE.search(f) for f in dit):
                            compte["affamées contentes"] += 1
                            exemples.setdefault("bête", f"{espece} semaine {s['week']} : {dit}")
        motif = re.compile(r"\b(?:" + "|".join(sorted((re.escape(sans_accent(n)) for n in noms),
                                                      key=len, reverse=True)) + r")\b")
        nus = {f: n for f in sorted(phrases) if (n := noms_nus(f, motif))}
        compte["noms sans article"] = sum(map(len, nus.values()))
        if nus:
            exemples["nom"] = next(iter(nus))
        return {"compte": compte, "exemples": exemples}


def ex23():
    with ThreadPoolExecutor() as fils:
        rendus = list(fils.map(lambda g: memo(MOTEUR, ["ecoute", g], lambda: ecoute(g)), TROIS))
    if any("muet" in r for r in rendus):
        return None, "une semaine s'est passée sans vision"
    c = sum((Counter(r["compte"]) for r in rendus), Counter())
    if not c["flétries"] or not c["bêtes affamées"]:
        return None, f"aucune plante flétrie ou aucune bête affamée : {dict(c)}"
    exemples = {k: v for r in rendus for k, v in r["exemples"].items()}
    return (c["affamées contentes"] == c["soif tue"] == c["noms sans article"] == 0,
            f"{c['affamées contentes']} bêtes affamées sur {c['bêtes affamées']} se plaisent ; "
            f"{c['soif tue']} flétries sur {c['flétries']} ne disent pas soif, dont "
            f"{c['soif tue, signe ≥ 0,3']} au signe ≥ 0,3 ; {c['noms sans article']} noms sans article "
            f"(phrases différentes) [n={len(TROIS)} graines]"
            + (f" ; {' ; '.join(f'{v[:110]}' for v in exemples.values())}" if exemples else ""))


juger("EX-22", DEUX, "full", "un psilocybe", ex22)
juger("EX-23", TROIS, "full", "vision chaque semaine", ex23)
