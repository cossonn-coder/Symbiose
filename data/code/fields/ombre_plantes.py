"""
SYMBIOSE — fields/ombre_plantes.py
OÙ TOMBE L'OMBRE DE CHAQUE PLANTE, gardé d'une semaine à l'autre (relève des vivaces ⑦, EX-2).

📖 Pédagogie — sept à neuf plantes sur dix n'ont ni grandi ni bougé depuis la semaine d'avant
[graine 42, an 10] : leur ombre couvre les mêmes parcelles et touche les mêmes voisines. On ne
refait donc que le NEUF : les ombres de celles qui ont changé, et, pour les autres, les seuls points
apparus depuis. Côté embarqué, c'est un écran qu'on ne redessine que là où il a changé.

Rien à prévenir quand le jardin bouge : une ombre est rangée sous la place, la hauteur et le rayon
de sa plante, un point sous ceux de la plante qui le porte. Une plante taillée, repiquée ou arrachée
n'a plus la même clé, son ancienne ombre n'est pas retrouvée. La densité du feuillage n'entre pas dans
la clé : elle dit combien l'ombre est noire (`light.py` la lit chaque semaine), pas où elle tombe.

Un POINT est un endroit où l'on mesure ce qu'une plante reçoit : cinq par plante, au pied et à
mi-rayon aux quatre vents. L'ombre d'une plante ne touche que les points de plus basses qu'elle.
"""

from __future__ import annotations

from constants import PLOT_CM
# Import circulaire MAÎTRISÉ, comme `ombre_fixe` : `light.py` importe ce module en dernier.
from fields.light import CANOPY_SAMPLE_FRAC, _dans_capsule

CASE_CM = 2 * PLOT_CM        # côté des cases où les points sont rangés


def _boite(x: float, y: float, dx: float, dy: float, longueur: float, rayon: float) -> tuple:
    """Le rectangle droit qui contient toute l'ombre : (xmin, xmax, ymin, ymax)."""
    bx, by = x + dx * longueur, y + dy * longueur
    return ((x if x < bx else bx) - rayon, (x if x > bx else bx) + rayon,
            (y if y < by else by) - rayon, (y if y > by else by) + rayon)


class _Points:
    """Des points `(hauteur, numéro, x, y)` rangés par case, pour ne tester que les proches."""

    def __init__(self, points: list):
        self.cases: dict = {}
        for p in points:
            self.cases.setdefault((int(p[2] // CASE_CM), int(p[3] // CASE_CM)), []).append(p)

    def pres_de(self, boite: tuple, hauteur: float) -> list:
        """Ceux des cases que touche la boîte, chez les plantes moins hautes que `hauteur`."""
        c0, c1, r0, r1 = (int(v // CASE_CM) for v in boite)
        return [p for (c, r), lot in self.cases.items() if c0 <= c <= c1 and r0 <= r <= r1
                for p in lot if hauteur > p[0]]


class OmbresPlantes:
    """Les ombres des plantes d'UNE tuile, pour une saison (ses tranches de soleil)."""

    def __init__(self, tranches: list, rows: int, cols: int):
        self.tranches, self.rows, self.cols = tranches, rows, cols
        self.points: list = []          # [(hauteur, numéro, x, y)], cinq de suite par plante
        self.depart: list = [[] for _ in tranches]     # leur lumière avant les plantes
        self._places: dict = {}         # (x, y, hauteur, rayon) → numéro de son premier point
        self._ombres: dict = {}         # (x, y, hauteur, rayon) → [points déjà vus, au sol, sur les points]
        self._sol = [[(r * cols + c, c * PLOT_CM + PLOT_CM / 2, r * PLOT_CM + PLOT_CM / 2)
                      for c in range(cols)] for r in range(rows)]      # centres des parcelles

    def placer(self, plantes: list, avant_les_plantes) -> list[int]:
        """Le numéro du premier point de chaque plante `(plante, x, y, hauteur, rayon, densité)`.
        À appeler avant `ombre`, une fois par semaine. `avant_les_plantes(points)` rend, par
        tranche, ce que la maison et les lisières laissent à des points neufs."""
        # Les points des plantes parties ou changées restent dans les listes, pour ne renuméroter
        # personne, mais plus aucune ombre neuve ne les cherche. On repart de zéro quand les
        # listes s'allongent trop.
        if len(self.points) > 60 * len(plantes):
            self.points, self._places, self._ombres = [], {}, {}
            self.depart = [[] for _ in self.tranches]
        numeros, places = [], {}
        for _, x, y, h, rayon, _ in plantes:
            cle = (x, y, h, rayon)
            k = self._places.get(cle, places.get(cle))
            if k is None:
                k = len(self.points)
                d = rayon * CANOPY_SAMPLE_FRAC
                self.points += [(h, k, x, y), (h, k + 1, x + d, y), (h, k + 2, x - d, y),
                                (h, k + 3, x, y + d), (h, k + 4, x, y - d)]
            places[cle] = k
            numeros.append(k)
        # Une place quittée est oubliée : si une plante y revient, ses points seront NEUFS, donc
        # vus par toutes les ombres, y compris celles nées entre-temps.
        self._places = places
        neufs = self.points[len(self.depart[0]):]
        if neufs:
            for lumiere, suite in zip(self.depart, avant_les_plantes(neufs)):
                lumiere += suite
        self._neufs: dict = {}           # points à partir d'un numéro, rangés par case
        self._avant, self._ombres = self._ombres, {}
        return numeros

    def ombre(self, x: float, y: float, h: float, rayon: float) -> tuple[list, list]:
        """(parcelles, points) couverts par l'ombre d'une plante, une liste de numéros par tranche
        de soleil. Une ombre non redemandée d'une semaine à l'autre est oubliée."""
        cle = (x, y, h, rayon)
        ombre = self._ombres.get(cle) or self._avant.get(cle)
        if ombre is None:
            ombre = [0, self._au_sol(x, y, h, rayon), [[] for _ in self.tranches]]
        self._ombres[cle] = ombre
        vus = ombre[0]
        if vus < len(self.points):
            neufs = self._neufs.get(vus)
            if neufs is None:
                # Une ombre neuve cherche les points d'aujourd'hui, une ancienne ceux qu'elle n'a
                # pas encore vus.
                neufs = self._neufs[vus] = _Points(self.points[vus:] if vus else [
                    p for k in self._places.values() for p in self.points[k:k + 5]])
            for (dx, dy, inv_tan, _), touches in zip(self.tranches, ombre[2]):
                longueur = h * inv_tan
                proches = neufs.pres_de(_boite(x, y, dx, dy, longueur, rayon), h)
                if proches:
                    touches += [p[1] for p in _dans_capsule(proches, x, y, dx, dy, longueur, rayon)]
            ombre[0] = len(self.points)
        return ombre[1], ombre[2]

    def _au_sol(self, x: float, y: float, h: float, rayon: float) -> list:
        par_tranche = []
        for dx, dy, inv_tan, _ in self.tranches:
            longueur = h * inv_tan
            c0, c1, r0, r1 = (int(v // PLOT_CM) for v in _boite(x, y, dx, dy, longueur, rayon))
            proches = [p for rang in self._sol[max(r0, 0):max(r1 + 1, 0)]
                       for p in rang[max(c0, 0):max(c1 + 1, 0)]]
            par_tranche.append([p[0] for p in
                                _dans_capsule(proches, x, y, dx, dy, longueur, rayon)])
        return par_tranche
