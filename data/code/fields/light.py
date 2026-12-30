"""
SYMBIOSE — fields/light.py
LightField v2 — ombres-capsules astronomiques calculées analytiquement
(pixel-libre). Position solaire ~49°N, 4 saisons × 3 tranches diurnes +
intégrale journalière, cumul multiplicatif des opacités, auto-ombrage exclu.
"""

from __future__ import annotations
import math

from constants import PLOT_CM
from fields.grids import GridField
from fields.peripherie import occulteurs

# --- Éclairement astronomique (LightField v2 — ombres-capsules analytiques) ---
LATITUDE_DEG = 49.0          # ~Normandie / 49°N
LIGHT_FLOOR  = 0.15          # plancher de lumière diffuse (rien ne descend à 0)

# Déclinaison solaire par saison (équinoxes ≈ 0°, solstices ≈ ±23.4°)
SOLAR_DECLINATION = {"printemps": 0.0, "ete": 23.4, "automne": 0.0, "hiver": -23.4}

# Trois tranches diurnes éclairées (la nuit n'apporte que le plancher diffus).
# Angle horaire H : 0 = midi solaire, négatif le matin, positif le soir.
SOLAR_HOUR_ANGLES = (-45.0, 0.0, 45.0)   # matin · midi · soir

# Échantillons sous la canopée d'une plante pour moyenner sa lumière reçue
# (centre + 4 points à 0.6·rayon) — capte l'ombrage partiel d'un voisin plus haut.
CANOPY_SAMPLE_FRAC = 0.6

# Portée de l'effet espalier : le sol DEVANT un mur ensoleillé reçoit la lumière
# réfléchie (albédo) sur ≈ 2,5 m, falloff linéaire avec la distance au mur (§3).
WALL_ALBEDO_RADIUS_CM = 250.0

# Densité d'ombre d'un squelette post-mortem DEBOUT (décompo·compost ②, phase B.3) :
# un tronc nu + brindilles projette une ombre DÉGRESSIVE, pas la canopée pleine. Le
# squelette `couchee` (au sol) n'ombre plus (exclu des obstacles). Défini ici (et non
# dans ecofields) pour respecter les couches : ecofields importe light, pas l'inverse.
SILHOUETTE_SECHE = 0.30

# --- LOD des émetteurs d'ombre (D67) ---
# Seuil de POUVOIR OMBRAGEANT sous lequel une plante REÇOIT toujours la lumière mais
# n'ÉMET plus d'ombre (retirée des deux boucles géométriques de `compute`). Pouvoir =
# hauteur × rayon canopée × densité foliaire (les 3 déjà dans `infos`, zéro état neuf,
# déterministe). À 0.0 le LOD est DORMANT (`emitters == infos` ordre exact → bit-identique,
# invariant D3 verrouillé par `tests/test_lod_ombre`). Global de module : le banc
# `tools/diag_lod_ombre.py` le monkeypatche (relu à CHAQUE `compute`).
#
# VALEUR ACTIVE = 37.5 (calibrée au tronçon ②, 2026-07-08, `diag_lod_ombre`). La
# distribution du pouvoir à l'an 6 (config=full) montre une falaise nette : ~80 % des
# plantes sont des semis (pouvoir ~26-37, p80=37.4), les structurantes sont ≥ 262 (p90).
# 37.5 coupe TOUT le cluster de semis sans mordre sur les plantes structurantes → gain
# ~+18 % ms/tick, dérive `light_received` moyenne 0.68 % (négligeable), vis B préservée
# (self-thinning intact), N plateau 689 dans la bande D5 [521, 704]. Un seuil plus haut
# (ex. 299) gagne peu de plus mais triple la dérive et divise la vis B par 2 (coupe des
# structurantes) → écarté. Golden RE-FIGÉ ici (dérive localisée, cf. tronçon ②).
SHADING_POWER_MIN = 37.5


def solar_slice(decl_deg: float, hour_angle_deg: float,
                lat_deg: float = LATITUDE_DEG):
    """
    Position solaire pour une (déclinaison, angle horaire) → caractéristiques de
    l'ombre projetée, dans le repère sol top-down (x = Est, y = Sud, Nord en haut).

    Retourne (shadow_dx, shadow_dy, inv_tan, weight) où (shadow_dx, shadow_dy)
    est la direction unitaire de l'ombre, inv_tan = 1/tan(élévation) (longueur
    d'ombre = hauteur × inv_tan), weight = sin(élévation) (intensité solaire).
    Retourne None si le soleil est sous l'horizon (tranche non éclairée).
    """
    phi = math.radians(lat_deg)
    dec = math.radians(decl_deg)
    H   = math.radians(hour_angle_deg)

    sin_elev = math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H)
    if sin_elev <= 1e-3:
        return None                      # soleil sous l'horizon
    elev = math.asin(max(-1.0, min(1.0, sin_elev)))
    cos_elev = math.cos(elev)

    # Azimut depuis le Nord, sens horaire (90°=Est, 180°=Sud, 270°=Ouest).
    cos_az = (math.sin(dec) - sin_elev * math.sin(phi)) / (cos_elev * math.cos(phi))
    az = math.acos(max(-1.0, min(1.0, cos_az)))
    if hour_angle_deg > 0.0:             # après-midi → soleil à l'Ouest
        az = 2.0 * math.pi - az

    # L'ombre pointe à l'opposé du soleil. Sol : x=Est, y=Sud (donc Nord = -y).
    shadow_dx = -math.sin(az)
    shadow_dy =  math.cos(az)            # midi (az=π) → (0,-1) = vers le Nord (haut)
    inv_tan = cos_elev / sin_elev
    return (shadow_dx, shadow_dy, inv_tan, sin_elev)


def _point_in_capsule(px: float, py: float,
                      cx: float, cy: float,
                      dx: float, dy: float, length: float, radius: float) -> bool:
    """Le point (px,py) est-il dans la capsule = disque de rayon `radius` glissé
    du centre C=(cx,cy) le long de (dx,dy)·length ? (distance au segment ≤ rayon)"""
    bx = cx + dx * length
    by = cy + dy * length
    abx = bx - cx
    aby = by - cy
    ab2 = abx * abx + aby * aby
    if ab2 <= 1e-9:
        t = 0.0
    else:
        t = (px - cx) * abx + (py - cy) * aby
        t = 0.0 if t < 0.0 else (ab2 if t > ab2 else t) / ab2
    qx = cx + abx * t
    qy = cy + aby * t
    return (px - qx) ** 2 + (py - qy) ** 2 <= radius * radius


def _dans_capsule(points: list, cx: float, cy: float,
                  dx: float, dy: float, length: float, radius: float) -> list:
    """Les `points` = [(…, x, y)] couverts par la capsule. Même calcul que
    `_point_in_capsule`, au bit près, mais ce qui ne dépend que de la capsule est fait une
    fois pour tous ses points (la boucle la plus parcourue de la lumière)."""
    abx = cx + dx * length - cx
    aby = cy + dy * length - cy
    ab2 = abx * abx + aby * aby
    r2 = radius * radius
    # `x * x` va plus vite que `x ** 2`, mais leur dernier chiffre diffère une fois sur mille :
    # on l'emploie loin du bord de l'ombre, et on refait le calcul d'origine tout contre lui.
    sur, douteux = r2 * (1.0 - 1e-12), r2 * (1.0 + 1e-12)
    if ab2 <= 1e-9:
        return [p for p in points if (p[-2] - cx) ** 2 + (p[-1] - cy) ** 2 <= r2]
    dedans = []
    for point in points:
        px, py = point[-2], point[-1]
        u, v = px - cx, py - cy
        t = u * abx + v * aby
        if t > 0.0:                          # sinon, au plus près de la plante : (u, v)
            t = 1.0 if t > ab2 else t / ab2
            u, v = px - (cx + abx * t), py - (cy + aby * t)
        d2 = u * u + v * v
        if d2 < sur or (d2 <= douteux and u ** 2 + v ** 2 <= r2):
            dedans.append(point)
    return dedans


def _point_in_swept_rect(px: float, py: float,
                         x0: float, y0: float, x1: float, y1: float,
                         dx: float, dy: float, length: float) -> bool:
    """Le point (px,py) est-il dans le rectangle [x0,x1]×[y0,y1] BALAYÉ le long de
    (dx,dy) sur `length` ? (ombre d'un pavé opaque = la maison, §3).

    Analytique, sans raster : le point est dans le balayage ssi il existe
    s∈[0,length] tel que (px−s·dx, py−s·dy) retombe dans le rectangle. Sur chaque
    axe la contrainte donne un intervalle de s ; on intersecte avec [0,length]."""
    s_lo, s_hi = 0.0, length
    if abs(dx) < 1e-12:
        if not (x0 <= px <= x1):
            return False
    else:
        a, b = (px - x1) / dx, (px - x0) / dx
        lo, hi = (a, b) if a <= b else (b, a)
        if lo > s_lo: s_lo = lo
        if hi < s_hi: s_hi = hi
        if s_lo > s_hi:
            return False
    if abs(dy) < 1e-12:
        if not (y0 <= py <= y1):
            return False
    else:
        a, b = (py - y1) / dy, (py - y0) / dy
        lo, hi = (a, b) if a <= b else (b, a)
        if lo > s_lo: s_lo = lo
        if hi < s_hi: s_hi = hi
        if s_lo > s_hi:
            return False
    return s_lo <= s_hi


def _wall_albedo_bonus(wx: float, wy: float,
                       x0: float, y0: float, x1: float, y1: float,
                       albedo: float, radius: float,
                       sun_dx: float, sun_dy: float,
                       parts: dict | None = None) -> float:
    """Surplus de lumière réfléchie sur le sol DEVANT une face de mur ENSOLEILLÉE
    (effet espalier, §3). Repère : x=Est, y=Sud. (sun_dx,sun_dy) = direction du
    soleil (= −direction d'ombre). Une face n'est éclairée que si le soleil la
    frappe (normale·soleil > 0). Contribution bornée, falloff linéaire avec la
    distance perpendiculaire au mur, nulle au-delà de `radius`.

    `parts` (D156 ①, `fields.mur_ombre`) : part éclairée des colonnes de mur
    OMBRÉES par les plantes, clé (face, colonne). Le bonus d'une face est multiplié
    par la part de la colonne EN FACE du plot (abscisse du plot projetée sur le
    mur, pas PLOT_CM). Colonne absente ou `parts` None → ×1 implicite : sans plante
    devant le mur, résultat bit-identique à l'historique."""
    bonus = 0.0
    # face : (nom, normale_x, normale_y, distance_devant_le_mur,
    #         dans_l'extension_latérale, abscisse le long du mur, longueur du mur)
    faces = (
        ("S",  0.0,  1.0, wy - y1, x0 <= wx <= x1, wx - x0, x1 - x0),  # mur y=y1
        ("N",  0.0, -1.0, y0 - wy, x0 <= wx <= x1, wx - x0, x1 - x0),  # mur y=y0
        ("E",  1.0,  0.0, wx - x1, y0 <= wy <= y1, wy - y0, y1 - y0),  # mur x=x1
        ("O", -1.0,  0.0, x0 - wx, y0 <= wy <= y1, wy - y0, y1 - y0),  # mur x=x0
    )
    for nom, nx, ny, perp, in_strip, s, longueur in faces:
        if not in_strip or perp <= 0.0 or perp > radius:
            continue
        lit = nx * sun_dx + ny * sun_dy          # face éclairée si le soleil la frappe
        if lit <= 0.0:
            continue
        b = albedo * lit * (1.0 - perp / radius)
        if parts:
            # Colonne en face du plot (bornée : un plot pile au coin → dernière).
            n_cols = max(1, int(round(longueur / PLOT_CM)))
            k = min(n_cols - 1, int(s // PLOT_CM))
            part = parts.get((nom, k))
            if part is not None:
                b *= part                        # mur ombré → renvoie moins
        bonus += b
    return bonus


# Import placé APRÈS `_point_in_capsule` (dont `mur_ombre` a besoin) : import
# circulaire maîtrisé, `fields.mur_ombre` est un module voisin de même couche.
from fields.mur_ombre import parts_eclairees_murs  # noqa: E402
from fields.ombre_fixe import ombre_atteint, ombre_fixe  # noqa: E402
from fields.ombre_plantes import OmbresPlantes  # noqa: E402


class LightField(GridField):
    """
    Champ de lumière v2 — ombres-capsules astronomiques calculées analytiquement
    (pas de raster pixel : on évalue la lumière aux seuls points utiles).

    Deux produits par tick :
      • lumière-sol par plot (grille héritée, lue via at_plot) → germination, niche,
        banque de graines ; subit TOUTES les ombres + plancher diffus.
      • lumière reçue par plante (self.received, via light_received) → photosynthèse
        et avancement de stade ; filtrée par les seuls voisins PLUS HAUTS (l'algo
        tri-hauteur-décroissante exclut l'auto-ombrage).

    Cumul multiplicatif des opacités (foliage_density), intégrale journalière =
    moyenne des tranches éclairées pondérée par l'intensité solaire (sin élévation).
    """

    def __init__(self, rows: int, cols: int):
        super().__init__(rows, cols, initial=1.0, max_val=1.0)
        self.received: dict[int, float] = {}
        self._sun_cache: dict[str, list] = {}
        self._geom_key = None            # empreinte géométrique du dernier compute
        self._fixe = (None, None)        # (clé, …) de `_ombre_fixe` : maison, ceinture, bâtiments

    def _sun_slices(self, saison: str) -> list:
        """Tranches éclairées (cachées) pour la saison : liste de
        (shadow_dx, shadow_dy, inv_tan, weight)."""
        slices = self._sun_cache.get(saison)
        if slices is None:
            decl = SOLAR_DECLINATION.get(saison, 0.0)
            slices = [s for H in SOLAR_HOUR_ANGLES
                      if (s := solar_slice(decl, H)) is not None]
            self._sun_cache[saison] = slices
        return slices

    def _ombre_fixe(self, saison, slices, house, lisieres, murs_batis, origine) -> list:
        """L'ombre et le reflet de ce qui ne pousse pas, gardés tant que ni la saison, ni la
        maison, ni la ceinture, ni les bâtiments ne changent. Rend (par tranche, les parcelles
        où elle compte : `(numéro, *ombre_fixe)` ; les ombres des plantes, gardées aussi
        longtemps : elles partent de ce que la maison et les lisières laissent passer)."""
        maison = house and (*house.footprint_bounds, house.height_cm, house.wall_albedo)
        cle = (saison, maison, tuple(lisieres), tuple(murs_batis), origine)
        if self._fixe[0] != cle:
            grilles = ombre_fixe(slices, maison, lisieres, murs_batis, origine,
                                 self.rows, self.cols)
            speciales = [[(r * self.cols + c, *parcelle) for r, rang in enumerate(grille)
                          for c, parcelle in enumerate(rang) if any(parcelle)]
                         for grille in grilles]
            self._fixe = (cle, speciales, OmbresPlantes(slices, self.rows, self.cols))
        return self._fixe[1:]

    @staticmethod
    def _avant_les_plantes(points, slices, maison, lisieres, ox, oy) -> list:
        """Pour chaque tranche, la lumière de ces points `(…, x, y)` avant les plantes : 0
        derrière la maison (elle le reste), sinon l'ombre partielle des lisières.
        `maison` = (x0, y0, x1, y1, hauteur) ou None."""
        # Où sont ces points, dans le MONDE : un obstacle dont l'ombre n'y touche pas est
        # écarté d'un coup pour la tranche.
        etendue = (min(x for *_, x, _ in points) + ox, min(y for *_, y in points) + oy,
                   max(x for *_, x, _ in points) + ox, max(y for *_, y in points) + oy)
        par_tranche = []
        for sdx, sdy, inv_tan, _ in slices:
            att = [1.0] * len(points)
            lis_slice = [(x0, y0, x1, y1, lh * inv_tan, 1.0 - lop)
                         for x0, y0, x1, y1, lh, lop in lisieres
                         if ombre_atteint(x0, y0, x1, y1, sdx, sdy, lh * inv_tan, etendue)]
            murs = maison and (*maison[:4], sdx, sdy, maison[4] * inv_tan)
            if murs and not ombre_atteint(*murs, etendue):
                murs = None
            for k, (*_, sx, sy) in enumerate(points) if murs or lis_slice else ():
                if murs and _point_in_swept_rect(sx + ox, sy + oy, *murs):
                    att[k] = 0.0
                    continue
                for lx0, ly0, lx1, ly1, l_len, transmit in lis_slice:
                    if _point_in_swept_rect(sx + ox, sy + oy, lx0, ly0, lx1, ly1,
                                            sdx, sdy, l_len):
                        att[k] *= transmit   # ombre PARTIELLE de lisière (②)
            par_tranche.append(att)
        return par_tranche

    def light_received(self, plant) -> float:
        """Intégrale journalière de lumière reçue par la plante (défaut plein soleil)."""
        return self.received.get(id(plant), 1.0)

    def compute(self, plants: list, saison: str,
                house=None, tile_origin: tuple = (0.0, 0.0),
                ceinture=None, batis: tuple = ()) -> list[str]:
        """Recalcule lumière-sol (grille) + lumière reçue par plante pour ce tick.

        `house` : config `House` (pavé opaque, obstacle GLOBAL, option B §1)
        ou None. Si fournie, son **ombre** (rectangle balayé §3) et l'**albédo** de
        ses murs ensoleillés (espalier §3) sont injectés, en convertissant chaque
        plot/échantillon en coordonnées MONDE via `tile_origin` (offset cm de la
        tuile). **None → comportement historique strictement inchangé** (le golden
        smoke test des autres scénarios reste bit-identique).

        `ceinture` : les 4 secteurs de périphérie (`fields.peripherie`) ou None
        (sprint PÉRIPHÉRIE ②, D73). Chaque secteur boisé/rocheux devient un SECOND
        obstacle global du même type que la maison — rectangle balayé en coordonnées
        MONDE — à ceci près que son ombre est PARTIELLE (multipliée par l'opacité,
        là où la maison masque à 0). Aucune règle saisonnière n'est écrite : à 49°N
        `solar_slice` donne tout seul 47 m d'ombre en hiver et 7 m en été. Une
        ceinture absente ou neutre (prairie rase) → aucun occulteur → inchangé.

        `batis` (sprint ATELIER BÂTI ②) : bâtiments posés par le joueur,
        `(x0, y0, x1, y1, hauteur_cm, opacité, albédo)` MONDE (`sim.atelier_milieu`).
        Leur ombre rejoint les occulteurs de lisière (même balayage) ; leur albédo de
        façade réutilise `_wall_albedo_bonus` (sans ombrage plante des murs). Vide →
        inchangé au bit près."""
        slices = self._sun_slices(saison)
        # Occulteurs de lisière (x0,y0,x1,y1,hauteur,opacité) en coordonnées MONDE.
        lisieres = occulteurs(ceinture)
        if batis:                            # ② : l'Atelier ombre comme une lisière
            lisieres = lisieres + [b[:6] for b in batis]
        murs_batis = [b for b in batis if b[6] > 0.0]   # (x0,y0,x1,y1,h,op,albédo)
        alive = [p for p in plants if p.is_alive]

        # Snapshot géométrique de chaque plante : (plante, x, y, hauteur, rayon, densité)
        infos = []
        for p in alive:
            cls = p.plant_class
            infos.append((p, p.x_cm, p.y_cm, p.current_height,
                          cls.canopy_radius_at(p), cls.foliage_density_at(p, saison)))
        # Squelettes post-mortem DEBOUT (②B.3) : ombre dégressive d'un tronc nu
        # (densité SILHOUETTE_SECHE), pas la canopée pleine. Les couchés (au sol) et
        # les morts non marqués sont exclus → ombre nulle. Sans squelette ligneux
        # debout (cas du golden 2 ans), `infos` est strictement inchangé.
        for p in plants:
            if getattr(p, "morte", False) and p.stade_mort == "seche":
                cls = p.plant_class
                infos.append((p, p.x_cm, p.y_cm, p.current_height,
                              cls.canopy_radius_at(p), SILHOUETTE_SECHE))

        # --- LOD émetteur/récepteur (D67) ---
        # `receivers` = TOUTES les plantes (la réception ne change jamais) ;
        # `emitters` = celles dont le pouvoir ombrageant (h × rayon × densité) atteint
        # le seuil (préserve l'ORDRE de `infos`). Seuls les émetteurs projettent une
        # ombre : les scatters (boucle reçue et lumière-sol) itèrent `emitters`,
        # la boucle reçue applique à `receivers`. À SHADING_POWER_MIN = 0.0,
        # `emitters == infos` dans l'ordre exact → bit-identique (invariant D3).
        receivers = infos
        emitters = [t for t in infos if t[3] * t[4] * t[5] >= SHADING_POWER_MIN]

        # --- Géométrie maison (espace MONDE), si présente ---
        ox, oy = tile_origin
        hx0 = hy0 = hx1 = hy1 = h_height = wall_albedo = 0.0
        if house is not None:
            hx0, hy0, hx1, hy1 = house.footprint_bounds
            h_height    = house.height_cm
            wall_albedo = house.wall_albedo

        # --- Cache géométrique (temps figé) ---
        # Empreinte PURE de l'état géométrique : saison, maison, offset de tuile,
        # et pour chaque obstacle (x, y, hauteur, rayon, densité — flottants bruts
        # reproductibles, ORDRE de `infos` déterministe). Pas de `id()`. En temps
        # figé (planification) rien ne bouge → HIT → on réutilise self.data /
        # self.received tels quels. En saison la croissance change la géométrie
        # chaque semaine → MISS → recompute → golden neutre par construction.
        # `lisieres` ENTRE dans la clé (quelques scalaires par secteur) : sans ça une
        # coupe forestière (tronçon ④) ne serait jamais prise en compte. La ceinture
        # étant quasi statique, le cache reste HIT → coût ≈ 0 en régime permanent.
        geom_key = (saison, ox, oy, hx0, hy0, hx1, hy1, h_height, wall_albedo,
                    tuple(lisieres), tuple(batis),
                    tuple((x, y, h, r, d) for _, x, y, h, r, d in infos))
        if geom_key == self._geom_key:
            return []                        # géométrie inchangée : champ réutilisé
        self._geom_key = geom_key

        self.received = {}
        if not slices:                       # nuit polaire théorique : plancher partout
            for r in range(self.rows):
                for c in range(self.cols):
                    self.data[r][c] = LIGHT_FLOOR
            for p, *_ in receivers:
                self.received[id(p)] = LIGHT_FLOOR
            return []

        total_w = sum(w for _, _, _, w in slices)

        # Où tombe l'ombre de chaque émetteur, au sol et sur les points des autres plantes
        # (relève des vivaces ⑦ : gardé d'une semaine à l'autre, `ombre_plantes.py`). Une
        # ombre ne VISITE que ce que touche sa boîte (scatter, D32) : hors d'elle, le test de
        # la capsule répondait non de toute façon.
        fixe, ombres = self._ombre_fixe(saison, slices, house, lisieres, murs_batis, tile_origin)
        places = ombres.placer(receivers, lambda neufs: self._avant_les_plantes(
            neufs, slices, (hx0, hy0, hx1, hy1, h_height) if house is not None else None,
            lisieres, ox, oy))
        feuillus = [(t[3], 1.0 - t[5], *ombres.ombre(*t[1:5])) for t in emitters if t[5] > 0.0]

        # --- Lumière reçue par plante (ombres des voisins plus hauts + maison) ---
        # L'ordre des facteurs compte (dernier chiffre d'un produit flottant) : du plus haut
        # au plus bas pour les plantes, celui de `emitters` pour le sol.
        order = sorted(feuillus, key=lambda t: t[0], reverse=True)  # plus haut → plus bas
        acc = [0.0] * len(receivers)
        for i, (_, _, _, w) in enumerate(slices):
            att = ombres.depart[i][:]        # maison et lisières, puis chaque émetteur
            for _, factor, _, touches in order:
                for k in touches[i]:
                    att[k] *= factor
            # Moyenne par récepteur : somme des 5 points / 5 (les masqués comptent 0).
            for j, k in enumerate(places):
                a, b, c, d, e = att[k:k + 5]
                acc[j] += max(LIGHT_FLOOR, (a + b + c + d + e) / 5) * w
        for (p, *_), recu in zip(receivers, acc):
            self.received[id(p)] = recu / total_w

        # --- Lumière-sol par plot (ombres plantes + maison + albédo + plancher) ---
        # Pour chaque tranche, l'atténuation MULTIPLICATIVE des plantes par parcelle, puis ce
        # qui ne pousse pas : maison (ombre pleine), lisières, reflets, lu dans `fixe`
        # (`ombre_fixe.py`), qui ne liste que les parcelles concernées.
        rows, cols = self.rows, self.cols
        acc_sol = [0.0] * (rows * cols)
        for i, ((sdx, sdy, inv_tan, w), speciales) in enumerate(zip(slices, fixe)):
            sol = [1.0] * (rows * cols)      # 1.0 = plein soleil
            for _, factor, au_sol, _ in feuillus:
                for k in au_sol[i]:
                    sol[k] *= factor
            # Murs ombrés par les plantes de la tuile (D156 ①) : UNE fois par
            # tranche, élagué par bbox. Dict vide sans plante devant un mur.
            murs = None
            if house is not None and wall_albedo > 0.0:
                murs = parts_eclairees_murs(emitters, (hx0, hy0, hx1, hy1),
                                            h_height, (ox, oy), sdx, sdy, inv_tan)
            for k, masque, lisiere, reflet, batis_chauds in speciales:
                att = 0.0 if masque else sol[k]      # sous la maison : ombre pleine
                # Lisières (②) : occulteurs GLOBAUX à ombre PARTIELLE, appliqués
                # multiplicativement APRÈS les plantes et la maison.
                for transmit in lisiere:
                    att *= transmit
                if reflet > 0.0 and murs:    # des plantes devant un mur : il renvoie moins
                    r, c = divmod(k, cols)
                    reflet = _wall_albedo_bonus(
                        c * PLOT_CM + PLOT_CM / 2 + ox, r * PLOT_CM + PLOT_CM / 2 + oy,
                        hx0, hy0, hx1, hy1,
                        wall_albedo, WALL_ALBEDO_RADIUS_CM, -sdx, -sdy, murs)
                att += reflet
                for bonus in batis_chauds:   # ② mur chaud
                    att += bonus
                sol[k] = att
            acc_sol = [a + att * w for a, att in zip(acc_sol, sol)]
        # Plafond [LIGHT_FLOOR, 1.0] : préserve le contrat [0,1] de la lumière-sol
        # (no-op sans maison, acc/total_w ≤ 1).
        for r in range(rows):
            row_acc = acc_sol[r * cols:(r + 1) * cols]
            dst = self.data[r]
            for c in range(cols):
                v = row_acc[c] / total_w
                dst[c] = 1.0 if v > 1.0 else (LIGHT_FLOOR if v < LIGHT_FLOOR else v)
        return []

    def filtrer(self, facteur: float) -> None:
        """Lumière FILTRÉE par une vitre (départ du jardin ④, pot dans la maison) :
        multiplie la lumière-sol et la lumière reçue par plante du DERNIER `compute`
        par `facteur` ∈ ]0, 1]. Le cache géométrique est invalidé : le `compute`
        suivant recalcule la lumière pleine au lieu de re-filtrer un champ déjà
        filtré. Jamais appelée par la boucle des tuiles (golden NEUTRE)."""
        for row in self.data:
            for c in range(len(row)):
                row[c] *= facteur
        for k in self.received:
            self.received[k] *= facteur
        self._geom_key = None
