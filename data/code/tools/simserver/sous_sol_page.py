"""
SYMBIOSE — tools/simserver/sous_sol_page.py
La PAGE « sous-sol » (sprint rapports courts ②) : ce que l'epic promet, en 4 Ko au plus pour
160 ans de jeu. Fonctions PURES du brut de `sous_sol_mesures.py` : la même page se refait plus
tard, du seul fichier JSON d'une partie.

  - `series(brut)`  : {année: {mesure: valeur}}, une valeur par ligne du tableau. Lues aussi
    par `tools/comparer_parties.py` : la page et la comparaison ne peuvent pas se contredire ;
  - `page(brut)`    : le texte.

📖 Pédagogie — pourquoi juger une année sur son ÉTÉ ? L'hiver, les annuelles sont mortes et la
terre est pleine d'eau, tous les jardins se ressemblent. La même saison chaque année, c'est ce
qui rend deux années, ou deux parties, comparables. Deux choses se lisent ailleurs, et leur ligne
le dit : le pourpre, qui vient surtout avec le froid, et l'étouffement, avec les pluies.
"""
from __future__ import annotations

from fields.sous_sol.fiches_reseaux import FICHES

from .chronique import PAS_TABLEAU, _nom
from .chronique_resume import ARBRES
from .sous_sol_mesures import JAMAIS, OCCUPEE, SIGNE_PLEIN, TRANCHES

ETE = "ete"
SAISONS = {"printemps": "printemps", ETE: "été", "automne": "automne", "hiver": "hiver"}
SEMAINES_SAISON = 13
PREMIERES_ANNEES = (1, 5)
PEU = 20                              # moins de plantes que ça : le nombre est dit
ARBRES_LISTES = 3                     # ceux qui ont le plus de racines hors de leur tuile
NOM_TRANCHE = {"moins_de_3_mois": "depuis moins de 3 mois", "3_a_12_mois": "depuis 3 à 12 mois",
               "plus_d_un_an": "depuis plus d'un an"}

NOM_CAUSE = {"dessechee": "desséché", "gelee": "gelé", "racines": "racines perdues",
             "age": "grand âge"}        # clés de `sim/causes_bilan.voix_cause`

# (clé, libellé, en pour cent ?, dans la page ?), dans l'ordre du tableau. La page montre de
# quoi juger d'un coup d'œil ; `comparer_parties` les montre toutes. « hors mare » : sans la
# tuile qui porte une source, où l'eau reste et où étouffer est normal.
MESURES = (
    ("plantes", "plantes vivantes", False, True),
    ("especes_durables", "vivaces et arbres posés, espèces encore là", False, True),
    ("avec_jeunes", "  avec un pied de moins d'un an", False, True),
    ("posees", "pieds posés à l'ouverture, encore vivants", False, False),
    ("premiere", "espèce la plus nombreuse, % des plantes", True, True),
    ("eau_haut", "eau du haut, % de la réserve, hors mare", True, True),
    ("eau_milieu", "eau du milieu, % de la réserve, hors mare", True, False),
    ("eau_fond", "eau du fond, % de la réserve, hors mare", True, False),
    ("soif", "ont soif, % des plantes, hors mare", True, True),
    ("soif_pire", "ont soif, % la pire semaine, hors mare", True, False),
    ("etouffent", "étouffent, % des plantes, toute l'année, hors mare", True, False),
    ("etouffent_pire", "étouffent, % la pire semaine, hors mare", True, True),
    ("racines", "champignons des racines, densité %", True, True),
    ("bois", "champignons du bois, densité %", True, False),
    ("humus", "champignons de l'humus, densité %", True, False),
    ("parasite", "parasite, % des parcelles prises", True, True),
    ("pourpres_printemps", "pourpres au printemps, % des plantes en feuilles", True, True),
    ("pourpres_ete", "pourpres l'été, % des plantes en feuilles", True, False),
    ("pourpres_automne", "pourpres l'automne, % des plantes en feuilles", True, False),
    ("pourpres_hiver", "pourpres l'hiver, % des plantes en feuilles", True, True),
    ("azote", "azote du haut, % d'une terre au repos", True, True),
    ("phosphore", "phosphore du haut, % d'une terre au repos", True, True),
)


# --- Les nombres -------------------------------------------------------------------------
def _somme(tuiles: list[dict], cle: str) -> int:
    return sum(t[cle] for t in tuiles)


def _part(tuiles: list[dict], combien: str, de: str) -> float | None:
    """Part de plantes, toutes semaines et tuiles ensemble ; None s'il n'y en avait aucune."""
    total = _somme(tuiles, de)
    return _somme(tuiles, combien) / total if total else None


def _par_parcelle(releve: dict, terres: dict, lire, hors_mare: bool = False) -> float | None:
    """Moyenne des tuiles, chacune comptée pour son nombre de parcelles."""
    tuiles = [(lire(t), terres[nom]["parcelles"]) for nom, t in releve["tuiles"].items()
              if not (hors_mare and terres[nom]["mare"])]
    total = sum(n for _, n in tuiles)
    return sum(x * n for x, n in tuiles) / total if total else None


def _par_saison(saisons: dict, combien: str, de: str) -> list[float | None]:
    """La même part aux quatre saisons, toutes tuiles ensemble ; None si pas jouée."""
    return [_part(list(saisons[s]["tuiles"].values()), combien, de) if s in saisons else None
            for s in SAISONS]


def _seches(releve: dict, terres: dict) -> list[dict]:
    return [t for nom, t in releve["tuiles"].items() if not terres[nom]["mare"]]


def reseau(releve: dict, nom: str, rang: int) -> float:
    """Un réseau sur toutes les parcelles, bêchées ou non. `rang` : 0 = part des parcelles
    prises, 1 = densité moyenne."""
    paquets = releve["reseaux"].values()
    return (sum(p[nom][rang] * p["parcelles"] for p in paquets)
            / sum(p["parcelles"] for p in paquets))


def par_annee(brut: dict) -> dict[int, dict]:
    """{année: {saison: relevé}}."""
    annees: dict = {}
    for r in brut["releves"]:
        annees.setdefault(r["an"], {})[r["saison"]] = r
    return annees


def repere(saisons: dict) -> dict:
    """Le relevé qui juge l'année : l'été, sinon la dernière saison jouée."""
    return saisons.get(ETE) or max(saisons.values(), key=lambda r: r["semaine"])


def _une_annee(saisons: dict, terres: dict, posees: dict) -> dict:
    ici = repere(saisons)
    seches = _seches(ici, terres)
    annee = [t for r in saisons.values() for t in _seches(r, terres)]
    pieds = {cle: ici["releve"][cle] for cle in posees}

    def pire(signe):
        return max((x for r in saisons.values()
                    if (x := r["pire_hors_mare"][signe]) is not None), default=None)

    def eau(etage):
        return _par_parcelle(ici, terres, lambda t: t["eau"][etage], hors_mare=True)

    return {
        "plantes": ici["plantes"],
        "especes_durables": sum(n > 0 for n, *_ in pieds.values()),
        "avec_jeunes": sum(jeunes > 0 for _, jeunes, *_ in pieds.values()),
        "posees": sum(debout for _, _, debout, _ in pieds.values()),
        "premiere": ici["premiere"][1] / ici["plantes"] if ici["premiere"] else None,
        "eau_haut": eau(0), "eau_milieu": eau(1), "eau_fond": eau(2),
        "soif": _part(seches, "soif", "plantes"), "soif_pire": pire("soif"),
        "etouffent": _part(annee, "etouffent", "plantes"), "etouffent_pire": pire("etouffent"),
        "racines": reseau(ici, "racines", 1), "bois": reseau(ici, "bois", 1),
        "humus": reseau(ici, "humus", 1), "parasite": reseau(ici, "parasite", 0),
        **{f"pourpres_{s}": x for s, x in
           zip(SAISONS, _par_saison(saisons, "pourpres", "en_feuilles"))},
        "azote": _par_parcelle(ici, terres, lambda t: t["azote"][0]),
        "phosphore": _par_parcelle(ici, terres, lambda t: t["phosphore"][0])}


def series(brut: dict) -> dict[int, dict]:
    """{année: {clé de `MESURES`: valeur}}. Les parts vont de 0 à 1 ; None = sans objet."""
    c = brut["conditions"]
    return {an: _une_annee(saisons, c["tuiles"], c["posees"])
            for an, saisons in par_annee(brut).items()}


def annees_montrees(ans: list[int]) -> list[int]:
    """Les années 1 et 5, une tous les dix ans, et la dernière."""
    return [an for an in ans
            if an in PREMIERES_ANNEES or an % PAS_TABLEAU == 0 or an == ans[-1]]


# --- Le texte ----------------------------------------------------------------------------
def cent(x: float | None) -> str:
    """Une part en pour cent, sans décimale. « <1 » : il y en a, mais moins d'un demi."""
    if x is None:
        return "-"
    return "<1" if 0.0 < x < 0.005 else str(round(100 * x))


def _court(cle: str) -> str:
    """Le premier mot du nom : aucune espèce du catalogue ne le partage."""
    return _nom(cle).split()[0]


def page(brut: dict) -> str:
    c, annees = brut["conditions"], par_annee(brut)
    lignes = [f"[sous-sol] graine {c['graine']}, monde {c['monde']}, commit {c['commit']}, "
              f"lancé le {c['date']}", _automate(c)]
    if not annees:
        return "\n".join([*lignes, "(aucune semaine jouée)"])
    # Un printemps joué seul ne se compare à aucune autre année : la page s'arrête à l'été d'avant.
    ans = [an for an in annees if ETE in annees[an]] or [max(annees)]
    fin = annees[ans[-1]]
    dernier = repere(fin)
    saison = SAISONS[dernier["saison"]]
    entamee = f" [{dernier['semaines']} semaines]" if dernier.get("en_cours") else ""
    arbres = [dict(zip(brut["colonnes"]["arbres"], a)) for a in dernier["arbres"]]
    return "\n".join([
        *lignes, *_tableau(brut, annees_montrees(ans), saison),
        f"DÉTAIL : {saison} de l'an {ans[-1]}{entamee}", *_releve(dernier["releve"]),
        *_tuiles(dernier, c["tuiles"]), *_nourriture(fin, c["tuiles"]),
        *_champignons(dernier["reseaux"]), *_bord(arbres)])


def _automate(c: dict) -> str:
    if not c["semaines_automate"]:
        return f"{c['semaines']} semaines jouées, jardinier automate éteint"
    return (f"{c['semaines_automate']} semaines sur {c['semaines']} avec le jardinier automate : "
            "la relève ne se juge pas ici")


def _tableau(brut: dict, ans: list[int], juge: str) -> list[str]:
    # Les chiffres d'abord, le libellé ensuite : les colonnes s'alignent sans remplissage.
    valeurs, lignes = series(brut), [m for m in MESURES if m[3]]
    colonnes = [[str(an)] + [cent(valeurs[an][cle]) if part else str(valeurs[an][cle])
                             for cle, _, part, _ in lignes] for an in ans]
    larges = [max(map(len, col)) for col in colonnes]
    suites = {"especes_durables": f", sur {len(brut['conditions']['posees'])}"}
    debut = brut["releves"][0]
    if debut["semaines"] < SEMAINES_SAISON:       # le jardin de jeu s'ouvre à la fin de mai
        suites["pourpres_printemps"] = f" [an 1 : {debut['semaines']} semaines]"
    libelles = [f"ANNÉE, son {juge}"] + [nom + suites.get(cle, "") for cle, nom, *_ in lignes]
    return [" ".join(col[i].rjust(n) for col, n in zip(colonnes, larges)) + f" | {nom}"
            for i, nom in enumerate(libelles)]


def _releve(releve: dict) -> list[str]:
    def ligne(cles):
        return ", ".join(f"{_court(e)} {'/'.join(str(round(x)) for x in releve[e])}"
                         for e in sorted(cles, key=_nom)) or "-"
    la = {e for e, (pieds, *_) in releve.items() if pieds}
    return ["Pieds/moins d'un an/posés à l'ouverture/âge du plus vieux",
            f" vivaces : {ligne(la - ARBRES)}", f" arbres : {ligne(la & ARBRES)}",
            " disparues : " + (", ".join(_court(e) for e in sorted(set(releve) - la, key=_nom))
                               or "aucune")]


def _tuiles(releve: dict, terres: dict) -> list[str]:
    lignes = ["Tuile, terre haut/milieu/fond : eau % des trois, soif % (pire semaine), "
              "étouffent %"]
    for nom, t in releve["tuiles"].items():
        soif, noyees = (f"{cent(_part([t], s, 'plantes'))} ({cent(t['pire'][s])})"
                        for s in ("soif", "etouffent"))
        plantes = round(t["plantes"] / releve["semaines"])
        lignes.append(f" {nom} {'/'.join(terres[nom]['terre'])}"
                      + (", mare" if terres[nom]["mare"] else "")
                      + (f" [{plantes} plantes]" if plantes < PEU else "")
                      + f" : {' '.join(map(cent, t['eau']))}, {soif}, {noyees}")
    return lignes


def _nourriture(saisons: dict, terres: dict) -> list[str]:
    ici = repere(saisons)
    azote, phosphore = (" ".join(cent(_par_parcelle(ici, terres, lambda t: t[nom][e]))
                                 for e in range(3)) for nom in ("azote", "phosphore"))
    lignes = [f"Terre haut/milieu/fond, % du haut au repos : azote {azote}, "
              f"phosphore {phosphore}"]
    pourpres, pleins, froid = ("/".join(map(cent, _par_saison(saisons, *quoi))) for quoi in (
        ("pourpres", "en_feuilles"), ("pleins", "pourpres"), ("froid", "pourpres")))
    return [*lignes, f"Pourpres, {'/'.join(SAISONS.values())} : {pourpres} % des plantes en "
            f"feuilles, dont {pleins} % ont le signe au-dessus de {cent(SIGNE_PLEIN)} %, "
            f"{froid} % le doivent au froid, pas à une terre pauvre"]


def _champignons(reseaux: dict) -> list[str]:
    lignes = [f"Champignons, {', '.join(FICHES)} : % des parcelles prises "
              f"[densité {cent(OCCUPEE)} % ou plus] (densité moyenne)"]
    for tranche in (JAMAIS, *(nom for _, nom in TRANCHES)):
        if tranche in reseaux:
            p = reseaux[tranche]
            nom = "jamais bêchées" if tranche == JAMAIS else f"bêchées {NOM_TRANCHE[tranche]}"
            lignes.append(f" {p['parcelles']} {nom} : " + ", ".join(
                f"{cent(p[r][0])} ({cent(p[r][1])})" for r in FICHES))
    return lignes


def _bord(arbres: list[dict]) -> list[str]:
    """Les arbres qui ont le plus de racines sous l'allée ou chez la tuile voisine."""
    dehors = sorted((a for a in arbres if a["allee"] is not None and a["allee"] + a["voisine"]),
                    key=lambda a: -a["allee"] - a["voisine"])
    lignes = [f"Arbres du bord, {len(dehors)} sur {len(arbres)} : % des racines "
              "sous l'allée + chez la voisine, minéral qui manque (% trouvé), frein du moment"]
    for a in dehors[:ARBRES_LISTES]:
        manque = f"{a['manque']} ({cent(a['part_trouvee'])})" if a["manque"] else "rien"
        lignes.append(f" {_court(a['espece'])} {a['tuile']} {round(a['age'])} ans : "
                      f"{cent(a['allee'])} + {cent(a['voisine'])}, {manque}, "
                      f"{NOM_CAUSE.get(a['cause']) or a['limitant'] or 'aucun'}")
    return lignes
