"""
SYMBIOSE — fields/sous_sol/reseaux.py
L'AVANCÉE des réseaux de champignons : une fois par semaine, dans tout le jardin à la fois.
Qui ils sont : `fiches_reseaux.py`. Conception : `docs/champs/sol/
conception_reseaux_fongiques.md`, points 2, 3 et 6.

📖 Pédagogie — un réseau de champignons ne naît pas partout : il AVANCE. Un fil pousse d'une
parcelle nourrie vers sa voisine. Une terre qu'on a vidée (la bêche) se regagne donc depuis
le bord intact, en des mois, et le milieu en dernier. Chaque semaine, dans chaque cellule de
50 cm, la densité m (0 = rien, 1 = plein) :
    gagne  vitesse × nourriture × eau × chaleur × (1 − m) × (m + BORD × voisine + SPORES)
    perd   DECLIN × m × (1 − nourriture) × (moins vite au froid)
« voisine » = la plus dense des quatre qui la touchent. Toutes les cellules lisent l'état de
la semaine D'AVANT : ni l'ordre des tuiles ni celui des cellules ne décide rien.

SPORES : le vent en porte partout, mais elles pèsent cent fois moins qu'un bord vivant. Loin de
tout réseau, elles le ramènent en un an ou plus [durée supposée], là où il a de quoi manger.

OÙ : le haut du sol (0-20 cm), dans les tuiles, sous l'allée et dans la ceinture. Hors tuile, une
cellule n'existe que si une racine y va, et le réseau n'en crée pas. Rien sous la maison.
La lisière d'une FORÊT est toujours prise par le parasite (`FicheReseau.en_foret`) : elle le
passe à la parcelle qui la touche, sans qu'il faille y créer une cellule. Une cellule de
plus se verrait au pont comme une terre où va une racine (`racines_pont.bloc_sous_sol`).

L'ÉTAT : `eco.reseaux[nom][r][c]` dans une tuile, `h["reseaux"][nom]` hors tuile, et à côté
des réseaux la mémoire des hôtes affaiblis (`HOTES`). Ni l'un ni l'autre n'est rangé par
numéro de cellule : l'index se reconstruit.

LE BOIS garde son champ, `eco.mycelium`, et sa formule (`fields/ecofields/mycelium.py`) : il
naît et décline tuile par tuile, sur le bois et l'humus. Ici, il y AVANCE en plus : du bois mort
posé contre une souche déjà prise l'est plus vite, d'une tuile à l'autre aussi.

`fields` n'importe pas `sim` : les sucres versés et les hôtes affaiblis arrivent en
paramètres (`sim/engine/reseaux.py`).
"""

from __future__ import annotations
from math import fsum

from fields.noise import stable_str_hash
from .fiches_reseaux import FICHES

# `humidite` au-dessus de laquelle l'eau ne le freine plus. 0,8 à l'essai : la terre d'avril à
# juin est plus sèche que ça, et le réseau vidé par la bêche ne revenait que sur 11 tuiles sur 24
# en 40 semaines. Au plus sec du jeu (0,1) il avance encore, au tiers de sa vitesse.
EAU_PLEINE = 0.3
FROID, DOUX = 2.0, 12.0          # °C de la terre : arrêt, plein régime
HUMUS_PLEIN, BOIS_PLEIN = 2.0, 1.0      # `om_active` et bois mort qui nourrissent à plein
BORD = 0.10                      # poids d'une voisine : 20 semaines au mieux (DEC-23)
SPORES = 0.0005                  # [supposé]
DECLIN = 0.03                    # part perdue en une semaine douce sans rien à manger [essai]
DECLIN_AU_FROID = 0.3            # au froid, il meurt de faim trois fois moins vite [essai]
FAIM = 0.02                      # sous cette nourriture, rien ne commence
# Sous cette densité, plus rien. Bien plus bas que l'essai (0,001) : les spores posent au mieux
# 0,000125 par semaine (vitesse × SPORES), et n'auraient donc jamais rien ramené.
ETEINT = 1e-6
# Un hôte affaibli reste mangeable un temps, même remis ou mort : la souche se vide lentement.
MEMOIRE_HOTE = 0.93              # part gardée d'une semaine à l'autre [essai]
HOTES = "hotes"

_AVANCENT = tuple(fiche for fiche in FICHES.values() if fiche.champ is None)
_ETATS = (HOTES, *(fiche.nom for fiche in _AVANCENT))


def ouvrir(rows: int, cols: int, lieu) -> dict:
    """Les réseaux d'une tuile à sa naissance. `lieu` (la tuile et la graine du monde) place
    les foyers d'un réseau qui n'est pas partout."""
    depart = stable_str_hash(str(lieu))
    etat = {HOTES: [[0.0] * cols for _ in range(rows)]}
    for fiche in _AVANCENT:
        etat[fiche.nom] = [[fiche.ouverture if (depart + r * cols + c) % fiche.une_sur == 0
                            else 0.0 for c in range(cols)] for r in range(rows)]
    return etat


def reseaux_hors_tuile() -> dict:
    """Ceux d'une cellule neuve hors tuile : rien, ils y viendront."""
    return {"reseaux": dict.fromkeys(_ETATS, 0.0)}


def part_coupee(eco, r: int, c: int) -> float:
    """Ce que la bêche trancherait dans cette parcelle, de 0 à 1 : le plus dense des trois
    réseaux à fils blancs. À lire AVANT le geste. Le parasite n'y compte pas : ses cordons sont
    noirs, et ce n'est pas lui qu'on perd en bêchant."""
    return max(eco.reseau_au_plot(r, c, nom) for nom in ("racines", "humus", "bois"))


def couper(eco, r: int, c: int) -> None:
    """La bêche : elle retourne la terre, et plus aucun fil n'y tient, parasite compris. Reste ce
    qu'ils mangeaient : le bois mort, la souche (`HOTES`), l'humus. Ils reviendront donc, depuis
    le bord intact.

    📖 La réserve qui fait les champignons est DANS les fils : coupés, ils la perdent. On note
    donc quand la bêche est passée (`coupes`), et `sorties.py` fait attendre la parcelle comme
    après une sortie. Sans cela, sur une terre riche en humus, le réseau tout juste revenu
    montrait un champignon dès le premier automne."""
    if eco.coupes is None:
        eco.coupes = [[None] * eco.cols for _ in range(eco.rows)]
    eco.coupes[r][c] = 0
    for fiche in FICHES.values():
        if fiche.champ is None:
            eco.reseaux[fiche.nom][r][c] = 0.0
        else:
            eco.get_field(fiche.champ).set(r, c, 0.0)


def avancer(sous_sol, sucres: dict, affaiblis: dict) -> None:
    """Une semaine pour tous les réseaux du jardin. `sucres` et `affaiblis` :
    `{cellule: [apports]}`, ce que versent les plantes hôtes et ce qu'offrent les racines des
    hôtes affaiblis."""
    voisinage = sous_sol.voisinage()
    eau, chaleur, aliments, etat = _relever(sous_sol)
    n = len(eau)
    aliments["sucres"] = [0.0] * n
    for cellule, apports in sucres.items():
        aliments["sucres"][cellule] = min(1.0, fsum(apports))
    aliments[HOTES] = [MEMOIRE_HOTE * x for x in etat[HOTES]]
    for cellule, apports in affaiblis.items():
        aliments[HOTES][cellule] = min(1.0, aliments[HOTES][cellule] + fsum(apports))
    neuf = {HOTES: aliments[HOTES]}
    foret = {cote for cote in voisinage.cotes if sous_sol.type_hors(cote) == "foret"}
    for fiche in _AVANCENT:
        neuf[fiche.nom] = _semaine(fiche, etat[fiche.nom], _nourriture(fiche, aliments, etat),
                                   eau, chaleur, voisinage, foret)
    _ranger(sous_sol, neuf)
    for fiche in FICHES.values():
        if fiche.champ is not None:
            _gagner_du_bord(sous_sol, fiche, etat[fiche.nom],
                            _nourriture(fiche, aliments, etat), eau, chaleur, voisinage)


def _relever(sous_sol) -> tuple:
    """Le jardin mis à plat, par numéro de cellule : ce que l'eau et la chaleur permettent
    (0 à 1), les aliments que porte la terre (0 à 1) et tous les réseaux d'avant."""
    eau, chaleur, humus, bois = [], [], [], []
    etat: dict = {nom: [] for nom in (HOTES, *FICHES)}
    for fen in sous_sol.fenetres:
        eco = fen.eco
        grilles = {**eco.reseaux, **{f.nom: eco.get_field(f.champ).data
                                     for f in FICHES.values() if f.champ}}
        for r in range(eco.rows):
            eau += [min(1.0, h / EAU_PLEINE) for h in eco.humidite.data[r]]
            chaleur += [min(1.0, max(0.0, (t - FROID) / (DOUX - FROID)))
                        for t in eco.temperature_sol.data[r]]
            humus += [min(1.0, om / HUMUS_PLEIN) for om in eco.om_active.data[r]]
            bois += [min(1.0, b / BOIS_PLEIN) for b in eco.bois_semaine[r]]
            for nom, plat in etat.items():
                plat += grilles[nom][r]
    # Hors tuile, ni litière ni humus. Pas de température non plus : celle des tuiles, en
    # moyenne, sinon le réseau y pousserait tout l'hiver.
    hors = sous_sol.hors
    chaleur += [fsum(chaleur) / len(chaleur)] * len(hors)
    humus += [0.0] * len(hors)
    bois += [0.0] * len(hors)
    for h in hors:
        eau.append(min(1.0, h["eau"] / EAU_PLEINE))
        for nom, plat in etat.items():
            plat.append(h["reseaux"].get(nom, 0.0))
    return eau, chaleur, {"humus": humus, "bois": bois}, etat


def _nourriture(fiche, aliments: dict, etat: dict) -> list[float]:
    """Ce que le réseau trouve à manger dans chaque cellule, de 0 à 1 : son meilleur aliment.
    Seuls ceux que son rival mange AUSSI lui sont disputés (DEC-22)."""
    offres = []
    rival = FICHES.get(fiche.cede_a)
    disputes = {nom for nom, _ in rival.mange} if rival else ()
    for nom, part in fiche.mange:
        offre = [part * x for x in aliments[nom]]
        if nom in disputes:
            offre = [x * (1.0 - fiche.part_cedee * m) for x, m in zip(offre, etat[rival.nom])]
        offres.append(offre)
    return offres[0] if len(offres) == 1 else [max(x) for x in zip(*offres)]


def _semaine(fiche, vieux: list, mange: list, eau: list, chaleur: list,
             voisinage, foret: set) -> list[float]:
    """La densité du réseau une semaine plus tard, dans chaque cellule."""
    neuf = [0.0] * len(vieux)
    lisiere = ({i for cote in foret for i in voisinage.pres[cote]} if fiche.en_foret else ())
    for i, (m, s) in enumerate(zip(vieux, mange)):
        if (m == 0.0 and s < FAIM) or i in voisinage.couvertes:
            continue                 # ni réseau ni de quoi en nourrir un, ou sous la maison
        bord = fiche.en_foret if i in lisiere else 0.0
        for j in voisinage.voisines[i]:
            if vieux[j] > bord:
                bord = vieux[j]
        t = chaleur[i]
        x = (m + fiche.vitesse * s * eau[i] * t * (1.0 - m) * (m + BORD * bord + SPORES)
             - DECLIN * m * (1.0 - s) * (DECLIN_AU_FROID + (1.0 - DECLIN_AU_FROID) * t))
        if x > ETEINT:
            neuf[i] = x
    if fiche.en_foret:
        for cote in foret:
            for i in voisinage.dedans[cote]:
                neuf[i] = fiche.en_foret
    return neuf


def _gagner_du_bord(sous_sol, fiche, vieux: list, mange: list, eau: list, chaleur: list,
                    voisinage) -> None:
    """Un réseau qui a déjà sa formule ailleurs : ajoute à son champ le seul terme qui lui
    manque, ce que lui apporte sa plus dense voisine."""
    for fen in sous_sol.fenetres:
        champ = fen.eco.get_field(fiche.champ).data
        for (r, c), i in fen.parcelles():
            if mange[i] < FAIM or i in voisinage.couvertes:
                continue
            bord = max((vieux[j] for j in voisinage.voisines[i]), default=0.0)
            champ[r][c] += (fiche.vitesse * mange[i] * eau[i] * chaleur[i]
                            * (1.0 - vieux[i]) * BORD * bord)


def _ranger(sous_sol, neuf: dict) -> None:
    """Rend chaque densité à sa parcelle ou à sa cellule hors tuile."""
    for fen in sous_sol.fenetres:
        cols = fen.eco.cols
        for nom, plat in neuf.items():
            fen.eco.reseaux[nom] = [plat[i:i + cols] for i in range(
                fen.base, fen.base + fen.eco.rows * cols, cols)]
    n_parcelles = len(sous_sol.lieux)
    for i, h in enumerate(sous_sol.hors, n_parcelles):
        h["reseaux"] = {nom: plat[i] for nom, plat in neuf.items()}
