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
from fields.light_index import ReceiverIndex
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
    dedans = []
    for point in points:
        px, py = point[-2], point[-1]
        if ab2 <= 1e-9:
            t = 0.0
        else:
            t = (px - cx) * abx + (py - cy) * aby
            t = 0.0 if t < 0.0 else (ab2 if t > ab2 else t) / ab2
        if (px - (cx + abx * t)) ** 2 + (py - (cy + aby * t)) ** 2 <= r2:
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
        self._fixe = (None, None)        # (clé, `ombre_fixe`) : maison, ceinture, bâtiments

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
        maison, ni la ceinture, ni les bâtiments ne changent."""
        maison = house and (*house.footprint_bounds, house.height_cm, house.wall_albedo)
        cle = (saison, maison, tuple(lisieres), tuple(murs_batis), origine)
        if self._fixe[0] != cle:
            self._fixe = (cle, ombre_fixe(slices, maison, lisieres, murs_batis, origine,
                                          self.rows, self.cols))
        return self._fixe[1]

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

        # --- Lumière reçue par plante (ombres des voisins plus hauts + maison) ---
        # SCATTER (tronçon ②, miroir de la lumière-sol D32) — au lieu de faire
        # parcourir à CHAQUE échantillon TOUS les émetteurs plus hauts (gather,
        # O(N²)), chaque émetteur ne VISITE que les échantillons de la bbox de sa
        # capsule, via un `ReceiverIndex` construit sur les échantillons ACTIFS de
        # la tranche. Un échantillon hors bbox renvoyait de toute façon
        # `_point_in_capsule == False` → l'élaguer est BIT-IDENTIQUE (golden intact).
        #
        # Ordre des facteurs : on itère `order` (hauteur décroissante) tel quel,
        # donc chaque échantillon accumule ses (1-qd) dans l'ORDRE EXACT du gather
        # (qui re-triait les candidats par rang de `order`) → produit `att` inchangé.
        order = sorted(emitters, key=lambda t: t[3], reverse=True)  # plus haut → plus bas

        # Les 5 échantillons de chaque récepteur, une fois pour toutes les tranches (relève des
        # vivaces ④ ; avant, un index neuf par tranche) : `(hauteur, rang, x, y)`, cinq rangs
        # de suite par plante.
        points = []
        for p, px, py, ph, pr, pd in receivers:
            d = pr * CANOPY_SAMPLE_FRAC
            for sx, sy in ((px, py), (px + d, py), (px - d, py), (px, py + d), (px, py - d)):
                points.append((ph, len(points), sx, sy))
        rindex = ReceiverIndex(points)
        # Où sont ces points, dans le MONDE : un obstacle dont l'ombre n'y touche pas est
        # écarté d'un coup pour la tranche.
        etendue = points and (min(x for *_, x, _ in points) + ox, min(y for *_, y in points) + oy,
                              max(x for *_, x, _ in points) + ox, max(y for *_, y in points) + oy)

        acc = [0.0] * len(receivers)
        for sdx, sdy, inv_tan, w in slices:
            h_len = h_height * inv_tan
            # Longueur d'ombre + facteur de transmission de chaque lisière pour CETTE
            # tranche solaire (pré-calcul : une multiplication par secteur, pas par
            # échantillon). Liste VIDE sans ceinture → boucles ci-dessous no-op.
            lis_slice = [(x0, y0, x1, y1, lh * inv_tan, 1.0 - lop)
                         for x0, y0, x1, y1, lh, lop in lisieres
                         if ombre_atteint(x0, y0, x1, y1, sdx, sdy, lh * inv_tan, etendue)]
            maison = house is not None and ombre_atteint(hx0, hy0, hx1, hy1, sdx, sdy, h_len,
                                                         etendue)
            # 1+2. Lumière de chaque point avant les plantes : 0 derrière la maison (il le
            # reste), sinon l'ombre partielle des lisières.
            att = [1.0] * len(points)
            for _, k, sx, sy in points if maison or lis_slice else ():
                if maison and _point_in_swept_rect(
                        sx + ox, sy + oy, hx0, hy0, hx1, hy1, sdx, sdy, h_len):
                    att[k] = 0.0
                    continue
                for lx0, ly0, lx1, ly1, l_len, transmit in lis_slice:
                    if _point_in_swept_rect(sx + ox, sy + oy, lx0, ly0, lx1, ly1,
                                            sdx, sdy, l_len):
                        att[k] *= transmit   # ombre PARTIELLE de lisière (②)
            # 3. Chaque émetteur (déjà hauteur décroissante) atténue les
            # échantillons couverts par sa capsule.
            for q, qx, qy, qh, qr, qd in order:
                if qd <= 0.0:
                    continue
                length = qh * inv_tan
                bx = qx + sdx * length
                by = qy + sdy * length
                xmin = (qx if qx < bx else bx) - qr
                xmax = (qx if qx > bx else bx) + qr
                ymin = (qy if qy < by else by) - qr
                ymax = (qy if qy > by else by) + qr
                factor = 1.0 - qd
                # Auto-ombrage exclu (même test que gather) : il faut dépasser le récepteur.
                candidats = [e for e in rindex.in_bbox(xmin, xmax, ymin, ymax) if qh > e[0]]
                for _, key, _, _ in _dans_capsule(candidats, qx, qy, sdx, sdy, length, qr):
                    att[key] *= factor
            # 4. Moyenne par récepteur : somme des 5 points / 5 (les masqués comptent 0).
            for i in range(len(receivers)):
                a, b, c, d, e = att[5 * i:5 * i + 5]
                acc[i] += max(LIGHT_FLOOR, (a + b + c + d + e) / 5) * w
        for (p, *_), recu in zip(receivers, acc):
            self.received[id(p)] = recu / total_w

        # --- Lumière-sol par plot (ombres plantes + maison + albédo + plancher) ---
        # SCATTER (D32) — au lieu de tester chaque plot contre chaque plante
        # (gather, aucun élagage), chaque ombre ne VISITE que les plots de sa
        # bounding-box de capsule. Un plot hors bbox renvoie de toute façon False
        # dans `_point_in_capsule` → l'élaguer est BIT-IDENTIQUE (golden intact).
        #
        # Pour chaque tranche, on accumule par plot l'atténuation MULTIPLICATIVE
        # des plantes (init 1.0), en parcourant `infos` dans l'ordre EXACT de la
        # version gather (produit de facteurs (1-qd) dans le même ordre par plot →
        # mêmes flottants bit à bit). Maison (ombre pleine), albédo et plancher
        # restent des termes PAR-PLOT indépendants des plantes → passe finale.
        rows, cols = self.rows, self.cols
        acc_grid = [[0.0] * cols for _ in range(rows)]
        sol = [[(r, c, c * PLOT_CM + PLOT_CM / 2, r * PLOT_CM + PLOT_CM / 2)
                for c in range(cols)] for r in range(rows)]       # centres des parcelles
        fixe = self._ombre_fixe(saison, slices, house, lisieres, murs_batis, tile_origin)
        for (sdx, sdy, inv_tan, w), grille_fixe in zip(slices, fixe):
            # Produit des ombres-plantes par plot (1.0 = plein soleil).
            att_grid = [[1.0] * cols for _ in range(rows)]
            for q, qx, qy, qh, qr, qd in emitters:
                if qd <= 0.0:
                    continue
                length = qh * inv_tan
                factor = 1.0 - qd
                bx = qx + sdx * length            # extrémité de la capsule
                by = qy + sdy * length
                xmin = (qx if qx < bx else bx) - qr   # bbox = sur-ensemble strict
                xmax = (qx if qx > bx else bx) + qr   # (marge ±qr sur x ET y)
                ymin = (qy if qy < by else by) - qr
                ymax = (qy if qy > by else by) + qr
                c0 = int(xmin // PLOT_CM); c1 = int(xmax // PLOT_CM)
                r0 = int(ymin // PLOT_CM); r1 = int(ymax // PLOT_CM)
                if c0 < 0: c0 = 0
                if r0 < 0: r0 = 0
                if c1 > cols - 1: c1 = cols - 1
                if r1 > rows - 1: r1 = rows - 1
                proches = [p for rang in sol[r0:r1 + 1] for p in rang[c0:c1 + 1]]
                for r, c, _, _ in _dans_capsule(proches, qx, qy, sdx, sdy, length, qr):
                    att_grid[r][c] *= factor
            # Passe par-plot : maison (ombre pleine AVANT le produit plantes →
            # un plot sous la maison ignore les capsules), lisières, albédo, pondération.
            # Tout ce qui ne dépend pas des plantes est lu dans `grille_fixe` (`ombre_fixe.py`,
            # relève des vivaces ④ ; avant, recalculé ici chaque semaine).
            # Murs ombrés par les plantes de la tuile (D156 ①) : UNE fois par
            # tranche, élagué par bbox. Dict vide sans plante devant un mur.
            murs = None
            if house is not None and wall_albedo > 0.0:
                murs = parts_eclairees_murs(emitters, (hx0, hy0, hx1, hy1),
                                            h_height, (ox, oy), sdx, sdy, inv_tan)
            for r in range(rows):
                row_acc = acc_grid[r]
                for c, (att, (masque, lisiere, reflet, batis_chauds)) in enumerate(
                        zip(att_grid[r], grille_fixe[r])):
                    if masque:
                        att = 0.0            # sous la maison : ombre pleine
                    # Lisières (②) : occulteurs GLOBAUX à ombre PARTIELLE, appliqués
                    # multiplicativement APRÈS les plantes et la maison.
                    for transmit in lisiere:
                        att *= transmit
                    if reflet > 0.0 and murs:    # des plantes devant un mur : il renvoie moins
                        reflet = _wall_albedo_bonus(
                            c * PLOT_CM + PLOT_CM / 2 + ox, r * PLOT_CM + PLOT_CM / 2 + oy,
                            hx0, hy0, hx1, hy1,
                            wall_albedo, WALL_ALBEDO_RADIUS_CM, -sdx, -sdy, murs)
                    att += reflet
                    for bonus in batis_chauds:   # ② mur chaud
                        att += bonus
                    row_acc[c] += att * w
        # Plafond [LIGHT_FLOOR, 1.0] : préserve le contrat [0,1] de la lumière-sol
        # (no-op sans maison, acc/total_w ≤ 1).
        for r in range(rows):
            row_acc = acc_grid[r]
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
