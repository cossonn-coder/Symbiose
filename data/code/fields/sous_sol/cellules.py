"""
SYMBIOSE — fields/sous_sol/cellules.py
Les CELLULES du monde : l'index qui relie les parcelles de toutes les tuiles, la
terre qui les entoure, et les racines d'une plante exprimées en cellules.

📖 Pédagogie — une cellule est un carré de 50 cm repéré dans le MONDE, par (ligne,
colonne) :
  - dans une tuile, la cellule EST la parcelle existante : rien n'est recopié, on
    garde seulement le chemin vers elle (tuile, r, c) ;
  - hors des tuiles (allée, ceinture), elle n'existe pas tant qu'aucune racine n'y
    va ; créée à la demande, elle ne porte que de l'eau et du N, P, K, à trois étages, et
    les champignons qui y passent (`reseaux.py`) ;
  - sous la maison, il n'y a pas de cellule du tout.

Une cellule est désignée par un simple numéro : d'abord toutes les parcelles des
tuiles, puis les cellules hors tuile, dans l'ordre de leur création. Cet ordre dépend
de la première plante qui les atteint ; il ne décide RIEN (chaque cellule est servie
seule, `service.py`).

L'état qui dure (terre hors tuile) vit dans `game_state["sous_sol"]`, en listes et
dictionnaires simples, prêts pour le JSON. L'index, lui, se reconstruit : chaque
`EcoFields` y accède par `eco.sous_sol` (sa `Fenetre`), donc un appelant qui ne connaît
que `(plante, eco)` trouve les mêmes racines que le tick.
"""

from __future__ import annotations
from itertools import count
from math import fsum, sqrt

from constants import PLOT_CM
from fields.ecofields.constants import PH_PAR_SOL, STRUCTURE_INIT_PAR_SOL
from fields.ecofields.nutriments import dispo, equilibre_roche, recharge
from fields.ecofields.uptake import FacteursSol, facteur_asphyxie
from fields.peripherie import NORD, EST, SUD, OUEST
from .eau import CAPACITE_CHAMP, eau_et_air, eau_hors_tuile, parts_moyennes
from .mineraux import (mineraux_hors_tuile, prise_a_froid, prise_moyenne,
                       revenir_hors_tuile)
from .profils import etages_a_racines
from .reseaux import reseaux_hors_tuile
from .voisinage import Voisinage

# Terre hors tuile : (part de l'eau des tuiles, part de l'équilibre de la terre en minéraux)
# [facteurs supposés, essayés dix ans, n=3 graines] (conception, point 2). Une allée
# tassée est sèche et maigre ; un sol de forêt est riche ; une berge est humide.
# Allée 0,4 → 0,6 en minéraux (DEC-44) : un arbre du bord y a un tiers de ses racines, et le
# pommier de la tuile S tombait à 0,57 de nourriture, réseau compris [3 graines, cinq ans].
ALLEE = "allee"
TERRE_HORS_TUILE = {ALLEE: (0.7, 0.6), "foret": (0.9, 1.2), "riviere": (1.3, 1.0),
                    "falaise": (0.6, 0.5), "prairie": (1.0, 1.0), "friche": (1.0, 0.9)}
RECHARGE_HORS = 0.03     # part de l'écart à l'équilibre regagnée par semaine (N, P, K)
_EQUILIBRE = equilibre_roche("terre")

# Poids d'une racine : 1 à la tige, décroît jusqu'au bout du rayon, jamais sous ce
# plancher (il reste quelques racines au loin). Ensuite la somme est ramenée à 1.
POIDS_LOIN = 0.05

_JETONS = count(1)       # identité d'une fenêtre : périme les listes de racines gardées


class Fenetre:
    """Une tuile vue du sous-sol : où elle est dans le monde, où sont ses numéros."""
    __slots__ = ("sous_sol", "eco", "ox", "oy", "ligne0", "colonne0", "base",
                 "isolee", "equilibre", "jeton")

    def __init__(self, sous_sol, eco, ox, oy, base, isolee):
        self.sous_sol, self.eco, self.ox, self.oy = sous_sol, eco, ox, oy
        self.ligne0, self.colonne0 = int(oy // PLOT_CM), int(ox // PLOT_CM)
        self.base, self.isolee = base, isolee
        self.equilibre = equilibre_roche(eco.soil_type)
        self.jeton = next(_JETONS)

    def parcelle(self, r: int, c: int) -> int | None:
        """Numéro de la parcelle (r, c) de CETTE tuile, None hors de sa grille."""
        if 0 <= r < self.eco.rows and 0 <= c < self.eco.cols:
            return self.base + r * self.eco.cols + c
        return None

    def parcelles(self):
        """((r, c), numéro) de chaque parcelle de cette tuile."""
        plots = ((r, c) for r in range(self.eco.rows) for c in range(self.eco.cols))
        return zip(plots, count(self.base))


def _se_chevauchent(a, b) -> bool:
    """Deux tuiles `(eco, ox, oy)` partagent-elles du terrain ?"""
    (ea, xa, ya), (eb, xb, yb) = a, b
    return (xa < xb + eb.cols * PLOT_CM and xb < xa + ea.cols * PLOT_CM
            and ya < yb + eb.rows * PLOT_CM and yb < ya + ea.rows * PLOT_CM)


def _isolees(tuiles) -> list[bool]:
    """Les tuiles sans voisinage possible : celles qui se chevauchent (beaucoup de bancs
    et de tests en montent plusieurs à la même origine) et celles qui ne sont pas
    calées sur la grille de 50 cm. Chacune reste alors dans son propre repère."""
    return [x % PLOT_CM != 0 or y % PLOT_CM != 0
            or any(_se_chevauchent((eco, x, y), b)
                   for j, b in enumerate(tuiles) if j != i)
            for i, (eco, x, y) in enumerate(tuiles)]


class SousSol:
    """L'index des cellules du monde."""

    def __init__(self, tuiles, maison=None, ceinture=None, etat=None, seule=False):
        """`tuiles` = [(eco, origin_x_cm, origin_y_cm)], `maison` = emprise au sol
        (x0, y0, x1, y1) ou None, `etat` = `game_state["sous_sol"]`. `seule` : tuile
        sans monde autour (pot, eco monté à la main)."""
        self.maison = maison
        self.signature = _signature(tuiles, maison)
        self.etat = etat if etat is not None else {"hors": []}
        self.lieux: list[tuple] = []      # numéro → (eco, r, c), parcelles des tuiles
        self.monde: list[tuple] = []      # numéro → (ligne, colonne) dans le monde
        self.fenetres: list[Fenetre] = []
        self.releves: dict = {}           # racines de tout le jardin, figées par le tick
        self._voisinage = None            # qui touche qui, bâti au premier besoin
        self._numeros: dict = {}          # (ligne, colonne) → numéro, None sous la maison
        for (eco, ox, oy), isolee in zip(tuiles, [True] if seule else _isolees(tuiles)):
            fen = eco.sous_sol = Fenetre(self, eco, ox, oy, len(self.lieux), isolee)
            self.fenetres.append(fen)
            for r in range(eco.rows):
                for c in range(eco.cols):
                    q = (fen.ligne0 + r, fen.colonne0 + c)
                    if not isolee:
                        self._numeros[q] = (None if self._couverte(*q)
                                            else len(self.lieux))
                    self.lieux.append((eco, r, c))
                    self.monde.append(q)
        reliees = [f for f in self.fenetres if not f.isolee]
        self.etendue = reliees and (           # rectangle des tuiles reliées
            min(f.ligne0 for f in reliees),
            max(f.ligne0 + f.eco.rows for f in reliees) - 1,
            min(f.colonne0 for f in reliees),
            max(f.colonne0 + f.eco.cols for f in reliees) - 1)
        # Terre hors tuile déjà connue de la partie : une cellule qu'une tuile neuve ou
        # la maison recouvre disparaît, les autres gardent leur stock.
        self.hors = self.etat["hors"]
        gardees = [h for h in self.hors
                   if (h["ligne"], h["colonne"]) not in self._numeros
                   and not self._couverte(h["ligne"], h["colonne"])]
        self.hors.clear()
        for h in gardees:
            h["cote"] = self._cote(h["ligne"], h["colonne"])
            self._ajouter(h)
        self._suivre(ceinture)

    # --- géométrie ---------------------------------------------------------------
    def sous_maison(self, x_cm: float, y_cm: float) -> bool:
        """Le point (repère monde, cm) est-il sous la maison ?"""
        if self.maison is None:
            return False
        x0, y0, x1, y1 = self.maison
        return x0 <= x_cm < x1 and y0 <= y_cm < y1

    def _couverte(self, ligne: int, colonne: int) -> bool:
        return self.sous_maison((colonne + 0.5) * PLOT_CM, (ligne + 0.5) * PLOT_CM)

    def _cote(self, ligne: int, colonne: int) -> int | None:
        """Côté de la ceinture où tombe une cellule hors tuile ; None = allée. Un coin
        revient au nord ou au sud."""
        l0, l1, c0, c1 = self.etendue
        if ligne < l0:
            return NORD
        if ligne > l1:
            return SUD
        if colonne > c1:
            return EST
        if colonne < c0:
            return OUEST
        return None

    def cellule(self, ligne: int, colonne: int) -> int | None:
        """Numéro de la cellule du monde, créée au besoin ; None sous la maison."""
        q = (ligne, colonne)
        if q in self._numeros:
            return self._numeros[q]
        if self._couverte(ligne, colonne):
            self._numeros[q] = None
            return None
        cote = self._cote(ligne, colonne)
        part_eau, part_min = self.terre_hors(cote)
        n, p, k = (e * part_min for e in _EQUILIBRE)
        return self._ajouter({"ligne": ligne, "colonne": colonne, "cote": cote,
                              **eau_hors_tuile(self._eau, part_eau),
                              "n": n, "p": p, "k": k, **mineraux_hors_tuile(part_min),
                              **reseaux_hors_tuile()})

    def connue(self, ligne: int, colonne: int) -> int | None:
        """Numéro d'une cellule du monde si elle existe déjà. Ne crée rien."""
        return self._numeros.get((ligne, colonne))

    def voisinage(self) -> Voisinage:
        """Qui touche qui, à jour des cellules nées depuis la dernière lecture."""
        if self._voisinage is None:
            self._voisinage = Voisinage(self)
        self._voisinage.prolonger()
        return self._voisinage

    def _ajouter(self, h: dict) -> int:
        numero = len(self.lieux) + len(self.hors)
        self._numeros[(h["ligne"], h["colonne"])] = numero
        self.hors.append(h)
        self.monde.append((h["ligne"], h["colonne"]))
        return numero

    # --- terre hors tuile --------------------------------------------------------
    def border(self, ceinture) -> None:
        """Retient ce qui borde le jardin. Relu à chaque accès à l'index : un banc pose sa
        ceinture APRÈS le moteur, et une cellule naît avec la terre de son côté."""
        self._types = {s["cote"]: s["type"] for s in ceinture or ()}
        self._sans_eau = {s["cote"] for s in ceinture or () if s.get("eau_coupee")}

    def _suivre(self, ceinture) -> None:
        self.border(ceinture)
        ecos = [f.eco for f in self.fenetres if not f.isolee]
        self._eau, self._froid = parts_moyennes(ecos), prise_moyenne(ecos)

    def terre_hors(self, cote: int | None) -> tuple[float, float]:
        """(part d'eau, part de minéraux) d'une allée ou d'un côté de la ceinture. Sans
        ceinture (golden, bancs), le jardin est entouré de prairie. Berge d'une rivière dont
        l'eau est coupée (`peripherie.couper_eau_rivieres`) : l'eau d'une terre ordinaire."""
        part_eau, part_min = TERRE_HORS_TUILE[self.type_hors(cote)]
        return (1.0 if cote in self._sans_eau else part_eau), part_min

    def type_hors(self, cote: int | None) -> str:
        """Clé de `TERRE_HORS_TUILE` d'une allée (`cote` nul) ou d'un côté de la ceinture."""
        return ALLEE if cote is None else self._types.get(cote, "prairie")

    def avancer_semaine(self, ceinture) -> None:
        """Une semaine passe sur la terre hors tuile : son eau suit celle des tuiles, étage
        par étage, ses minéraux remontent lentement vers l'équilibre de leur côté."""
        self._suivre(ceinture)
        for h in self.hors:
            part_eau, part_min = self.terre_hors(h["cote"])
            h.update(eau_hors_tuile(self._eau, part_eau))
            for nut, eq in zip("npk", _EQUILIBRE):
                h[nut] = recharge(h[nut], eq * part_min, RECHARGE_HORS)
            revenir_hors_tuile(h, part_min)

    # --- lectures par cellule ----------------------------------------------------
    def adresse(self, cellule: int) -> tuple:
        """(eco, r, c) d'une parcelle ; (None, ligne, colonne) du monde hors tuile."""
        if cellule < len(self.lieux):
            return self.lieux[cellule]
        return (None, *self.monde[cellule])

    def etages(self, cellule: int) -> int:
        """Combien d'étages y portent des racines, de 1 à 3 : la roche les arrête. Un pot
        n'en a qu'un. C'est l'indice de `racines_vivantes.etages_de`."""
        if cellule >= len(self.lieux):
            return 3
        eco = self.lieux[cellule][0]
        return 1 if eco.en_pot else etages_a_racines(eco.profil)

    def mineraux(self, cellule: int) -> tuple:
        """(N, P, K) bruts du haut, du milieu et du fond."""
        if cellule < len(self.lieux):
            eco, r, c = self.lieux[cellule]
            (n1, p1, k1), (n2, p2, k2) = eco.mineraux
            return ((eco.n.data[r][c], eco.p.data[r][c], eco.k.data[r][c]),
                    (n1[r][c], p1[r][c], k1[r][c]), (n2[r][c], p2[r][c], k2[r][c]))
        h = self.hors[cellule - len(self.lieux)]
        return (h["n"], h["p"], h["k"]), h["npk_milieu"], h["npk_fond"]

    def reseau(self, cellule: int, nom: str = "racines") -> float:
        """Densité (0 à 1) d'un réseau de champignons dans la cellule, allée et ceinture
        comprises. Tout ce qui lit un réseau sous des racines passe par ici."""
        if cellule < len(self.lieux):
            eco, r, c = self.lieux[cellule]
            return eco.reseau_au_plot(r, c, nom)
        return self.hors[cellule - len(self.lieux)]["reseaux"][nom]

    def chimie(self, cellule: int) -> tuple:
        """(microbiome, réseau des racines, pH) bruts du haut. Hors tuile : pas de vie."""
        eco, r, c = self.adresse(cellule)
        if eco is not None:
            return eco.microbiome.data[r][c], self.reseau(cellule), eco.ph.data[r][c]
        return 0.0, self.reseau(cellule), PH_HORS

    def facteurs(self, cellule: int) -> FacteursSol:
        """Ce que la terre de la cellule laisse prendre (cf. `EcoFields.facteurs_sol`).
        Hors tuile : une terre ordinaire, à ciel ouvert, sans vie comptée."""
        if cellule < len(self.lieux):
            eco, r, c = self.lieux[cellule]
            return eco.facteurs_sol(r, c)
        eau = eau_et_air(self.hors[cellule - len(self.lieux)]["eau"], CAPACITE_CHAMP["terre"])
        return FacteursSol(facteur_asphyxie(eau, STRUCTURE_INIT_PAR_SOL["terre"]),
                           1.0, 1.0, _DISPO_HORS, 1.0, self.reseau(cellule))

    def froid(self, cellule: int) -> float:
        """Part du phosphore du HAUT que la terre laisse prendre cette semaine (1 = terre
        douce, `mineraux.prise_a_froid`). Hors tuile, la moyenne des tuiles. Un pot n'est
        pas freiné : son prélèvement (`plant_uptake`) ne connaît pas le froid."""
        if cellule >= len(self.lieux):
            return self._froid
        eco, r, c = self.lieux[cellule]
        return 1.0 if eco.en_pot else prise_a_froid(eco.temperature_sol.data[r][c])

    def richesse(self, cellule: int) -> tuple:
        """((N, P, K) du haut, du milieu et du fond, réseau des racines brut, nombre d'étages à
        racines, prise du phosphore du haut selon le froid : au lecteur de l'appliquer).
        Chaque étage est rapporté à l'équilibre du HAUT de sa terre : un milieu à 0,5 nourrit
        moitié moins qu'un haut plein. Hors tuile, à celui d'une terre ORDINAIRE : une allée,
        à 0,4, se sent donc pauvre, et une lisière de forêt, à 1,2, riche."""
        n, p, k = (self.lieux[cellule][0].sous_sol.equilibre if cellule < len(self.lieux)
                   else _EQUILIBRE)
        (n0, p0, k0), (n1, p1, k1), (n2, p2, k2) = self.mineraux(cellule)
        return ((n0 / n, p0 / p, k0 / k), (n1 / n, p1 / p, k1 / k), (n2 / n, p2 / p, k2 / k),
                self.reseau(cellule), self.etages(cellule), self.froid(cellule))


PH_HORS = PH_PAR_SOL["terre"]      # une terre ordinaire
_DISPO_HORS = tuple(dispo(PH_HORS, nut) for nut in ("N", "P", "K"))


def _signature(tuiles, maison) -> tuple:
    return (maison, tuple((x, y, eco.rows, eco.cols, eco.soil_type)
                          for eco, x, y in tuiles))


def sous_sol_du_monde(game_state: dict) -> SousSol:
    """L'index du jardin, bâti à la première semaine et repris tant que ni les tuiles
    ni la maison ne changent. Pose `game_state["sous_sol"]` s'il manque."""
    ecos = game_state["eco"]
    tuiles = [(ecos[t.tile_id], t.origin_x_cm, t.origin_y_cm)
              for t in game_state["tiles"]]
    maison = game_state.get("house")
    maison = maison.footprint_bounds if maison is not None else None
    etat = game_state.setdefault("sous_sol", {"hors": []})
    fen = tuiles[0][0].sous_sol if tuiles else None
    if (fen is not None and fen.sous_sol.etat is etat
            and fen.sous_sol.signature == _signature(tuiles, maison)
            and all(f.eco is eco and eco.sous_sol is f
                    for f, (eco, _, _) in zip(fen.sous_sol.fenetres, tuiles))):
        fen.sous_sol.border(game_state.get("ceinture"))
        return fen.sous_sol
    return SousSol(tuiles, maison, game_state.get("ceinture"), etat)


def fenetre_de(eco) -> Fenetre:
    """La fenêtre d'un eco. Hors de tout monde (pot, test) : ses seules parcelles."""
    if eco.sous_sol is None:
        SousSol([(eco, 0.0, 0.0)], seule=True)
    return eco.sous_sol


def racines_de(plante, eco) -> list[tuple[int, float]]:
    """Les racines d'une plante : [(cellule, poids)], poids denses au pied, somme 1.
    Gardée sur la plante tant que ni sa place, ni son rayon, ni l'index ne changent
    (sans l'index, un plant repiqué au même endroit d'une AUTRE tuile garderait
    l'ancienne terre). À lire seulement. `eco` hors de tout monde (pot, test) : ses
    seules parcelles."""
    fen = fenetre_de(eco)
    rayon = plante.plant_class.root_radius_at(plante)
    cle = (plante.x_cm, plante.y_cm, rayon, fen.jeton)
    if plante._racines is None or plante._racines[0] != cle:
        plante._racines = (cle, _explorer(plante, fen, rayon))
    return plante._racines[1]


def _explorer(plante, fen: Fenetre, rayon: float) -> list[tuple[int, float]]:
    sol = fen.sous_sol
    # Un pied planté sous l'emprise de la maison (quelques bancs) garde sa tuile.
    pied_couvert = sol.sous_maison(plante.x_cm + fen.ox, plante.y_cm + fen.oy)
    portee = max(rayon, PLOT_CM)
    trouvees = []
    for r, c in plante.root_plots:
        x, y = (c + 0.5) * PLOT_CM, (r + 0.5) * PLOT_CM       # centre, repère tuile
        if not (fen.isolee or pied_couvert):
            cellule = sol.cellule(fen.ligne0 + r, fen.colonne0 + c)
        elif pied_couvert or not sol.sous_maison(x + fen.ox, y + fen.oy):
            cellule = fen.parcelle(r, c)
        else:
            cellule = None
        if cellule is not None:
            d = sqrt((x - plante.x_cm) ** 2 + (y - plante.y_cm) ** 2)
            trouvees.append((cellule, max(POIDS_LOIN, 1.0 - d / portee)))
    if not trouvees:                       # jamais sans terre : au pire, la parcelle du pied
        r, c = plante.position
        trouvees = [(fen.parcelle(min(max(r, 0), fen.eco.rows - 1),
                                  min(max(c, 0), fen.eco.cols - 1)), 1.0)]
    total = fsum(p for _, p in trouvees)
    return [(cellule, p / total) for cellule, p in trouvees]


def moyenne_racines(plante, eco, lire, hors: float = 0.0) -> float:
    """Ce qu'une plante rencontre sous ses racines : moyenne de `lire(eco, r, c)` sur ses
    cellules, pondérée par leurs poids. `hors` = la valeur lue hors des tuiles (une allée
    n'a pas d'allélopathie). Les réseaux de champignons, eux, y passent :
    `reseau_sous_racines`."""
    racines = racines_de(plante, eco)
    sol = eco.sous_sol.sous_sol
    total = 0.0
    lieux = sol.lieux
    for cellule, poids in racines:
        total += poids * (lire(*lieux[cellule]) if cellule < len(lieux) else hors)
    return total


def reseau_sous_racines(plante, eco, nom: str = "racines") -> float:
    """Densité (0 à 1) d'un réseau de champignons sous les racines d'une plante, pondérée par
    leurs poids : tuile voisine, allée et ceinture comprises."""
    racines = racines_de(plante, eco)
    sol = eco.sous_sol.sous_sol
    lieux, hors, vus = sol.lieux, sol.hors, []
    n, chez, grille = len(lieux), None, None            # `SousSol.reseau`, sans l'appel
    for cellule, poids in racines:
        if cellule >= n:
            vus.append(poids * hors[cellule - n]["reseaux"][nom])
            continue
        la, r, c = lieux[cellule]
        if la is not chez:
            chez, grille = la, la.grille_du_reseau(nom)
        vus.append(poids * grille[r][c])
    return sum(vus)
