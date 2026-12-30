"""
SYMBIOSE — fields/sous_sol/eau.py
L'EAU d'une tuile sur trois étages de terre : le haut (0-20 cm), le milieu (20-60) et le
fond (60-200). Conception : `docs/champs/sol/conception_trois_profondeurs.md`.

📖 Pédagogie — une terre n'est pas un seau. Elle a deux sortes de trous :
  - les PETITS gardent l'eau contre son poids : c'est la RÉSERVE, ce que les racines
    boivent. Pleine, la terre est « à sa capacité au champ » ;
  - les GROS ne la retiennent pas : l'eau y passe, puis descend à l'étage du dessous.
    Tant qu'ils sont pleins, la terre est gorgée et l'air n'y entre plus.
La pluie entre par le haut, l'air ne vide que le haut, l'excès descend et sort par le
fond. L'été vide donc la terre par le dessus, l'hiver la remplit jusqu'en bas.

DEUX UNITÉS. Le calcul se fait en millimètres d'eau. Le haut reste rangé dans
`eco.humidite`, sur l'échelle 0 à 3 que tout le moteur lit : 0,1 = réserve vide,
`capacite_champ` = réserve pleine, 3 = gros pores pleins. `en_mm` et `en_h` passent de
l'une à l'autre, par une droite en deux morceaux. Le milieu et le fond sont rangés en
mm (`eco.mm_milieu`, `eco.mm_fond`).

L'AIR DES RACINES se lit autrement : le même chiffre, sur 0 à 3, veut dire « pleine » dans
une terre et « gorgée » dans une autre. `eau_et_air` ramène toutes les terres à une échelle
commune, celle que lisent les seuils de l'excès d'eau.

NAPPE : mare, source, rive poussée. L'eau y affleure, le dessous est plein et le reste.
Un marais n'en est une que sur une tuile qui a une source : ailleurs, c'est une lame de
pluie posée sur l'argile, avec une terre ordinaire dessous, et elle finit par descendre.

Les pots n'ont qu'un étage et gardent leur calcul (`fields/ecofields/hydrologie.py`).
"""

from __future__ import annotations
from functools import lru_cache
from math import cos, fsum, pi

from fields.ecofields.constants import (ALT_AMPLITUDE, ALT_BASE, BASE_RAIN,
                                        DRAINAGE_PERTE_REF, EPAISSEUR_NORM_REF, HUM_CAP,
                                        PLUIE_APPORT, RELIEF_APPORT_COEF)
from .mineraux import descendre

# Le SEUL réglage de vitesse (DEC-9) : la pluie et l'air vont à la moitié du rythme réel.
RYTHME = 0.5

# --- La terre ----------------------------------------------------------------------
EPAISSEUR_CM = (20, 40, 140)          # haut, milieu, fond
# Réserve utile, en mm d'eau par cm de terre [table AFES, sous 10 cm ; roche supposée].
MM_PAR_CM = {"terre": 1.40, "argile": 1.24, "sable": 0.88, "roche": 0.10}
# Part de l'excès qui descend en une semaine [supposé].
PART = {"terre": 0.8, "argile": 0.5, "sable": 1.0, "roche": 0.5}
# Gros pores, en part de la réserve [supposé].
TROUS = {"terre": 0.6, "argile": 0.35, "sable": 1.0, "roche": 1.0}
# Réserve pleine du haut, sur l'échelle 0 à 3 [supposé, essayé dix ans].
CAPACITE_CHAMP = {"terre": 1.9, "argile": 2.2, "sable": 1.3, "roche": 1.5}
CC_HUMUS, CC_EPAISSEUR = 0.2, 0.1     # ce que l'humus et l'épaisseur y ajoutent, au plus
OM_PLEIN = 5.0                        # humus qui donne tout `CC_HUMUS`
HUM_VIDE = 0.1                        # réserve vide, sur l'échelle 0 à 3

# --- Le ciel (mm par semaine, à la vitesse réelle) -----------------------------------
PLUIE_FOND_MM = 7.0                   # toute semaine, sauf sécheresse
PLUIE_AVERSE_MM = 28.0                # en plus, les semaines d'averse
# Sur le NOM : Tempête et Grêle ont un petit apport dans `PLUIE_APPORT`, la Neige aucun.
AVERSES = frozenset(("Pluie prolongée", "Orage", "Neige"))
SANS_PLUIE = "Sécheresse"
# L'égout d'un toit arrive dans l'ancienne unité (`sim/atelier_milieu.egout`) : la même
# semaine de pluie y vaut 0,146.
MM_PAR_LAME = ((PLUIE_FOND_MM + PLUIE_AVERSE_MM)
               / (BASE_RAIN + PLUIE_APPORT["Pluie prolongée"]))

# --- L'air ---------------------------------------------------------------------------
AIR_FERME = 0.15                      # part de la demande qui atteint un sol couvert ou à l'ombre
FREIN_PAILLIS = 0.7                   # frein d'un paillis plein (× sa nature)
AIR_FREIN = 0.5                       # sous cette part de réserve, l'air tire de moins en moins
AIR_PLANCHER = 0.4                    # … et plus rien sous celle-ci
VENT_SECHE = 0.8                      # surcroît de soif de l'air par force de vent 1

LESSIVAGE_PLEIN_MM = 10.0             # descente qui emporte autant d'azote qu'elle le peut,
                                      # à chaque étage

# Une dose d'arrosoir : 10 litres sur une parcelle de 50 × 50 cm (DEC-10).
DOSE_MM = 40.0

# L'air des racines (`eau_et_air`) : gros trous vides, sur l'échelle commune à toutes les
# terres ; ils sont pleins à `HUM_CAP`.
GROS_TROUS_VIDES = 2.0


def etp(semaine: int) -> float:
    """Ce que l'air de Grenoble peut boire, en mm par semaine (`semaine` de l'année,
    1 = équinoxe de printemps) : 1,3 en plein hiver, 28,5 en plein été, vitesse réelle."""
    return 16.9 - 13.6 * cos(2.0 * pi * (semaine - 43) / 52.0) - 2.0


def vent_seche(vent: float) -> float:
    """Par combien le vent qui souffle LÀ multiplie la soif de l'air : 1 à l'abri complet,
    1,8 à force 1. Le vent emporte l'air humide posé sur la terre et sur les feuilles, et
    l'air sec qui le remplace boit de nouveau."""
    return 1.0 + VENT_SECHE * vent


# --- Conversions et réserves ---------------------------------------------------------
def capacite_champ(eco, r: int, c: int) -> float:
    """Réserve pleine du haut d'une parcelle, sur l'échelle 0 à 3. L'humus et une terre
    épaisse l'agrandissent."""
    humus = eco.om_stable.data[r][c] / OM_PLEIN
    epaisseur = eco.epaisseur_sol.data[r][c] / EPAISSEUR_NORM_REF
    return (CAPACITE_CHAMP[eco.soil_type]
            + CC_HUMUS * (humus if humus < 1.0 else 1.0)
            + CC_EPAISSEUR * (epaisseur if epaisseur < 1.0 else 1.0))


def bornes_haut(eco, r: int, c: int) -> tuple[float, float, float]:
    """(capacité au champ sur 0-3, réserve en mm, gros pores en mm) du haut."""
    sol = eco.soil_type
    cc = capacite_champ(eco, r, c)
    reserve = EPAISSEUR_CM[0] * MM_PAR_CM[sol] * cc / CAPACITE_CHAMP[sol]
    return cc, reserve, reserve * TROUS[sol]


def en_mm(h: float, cc: float, reserve: float, trous: float) -> float:
    """Échelle 0 à 3 → mm d'eau dans le haut."""
    if h <= HUM_VIDE:
        return 0.0
    if h <= cc:
        return (h - HUM_VIDE) / (cc - HUM_VIDE) * reserve
    return reserve + (h - cc) / (HUM_CAP - cc) * trous


def en_h(w: float, cc: float, reserve: float, trous: float) -> float:
    """mm d'eau dans le haut → échelle 0 à 3."""
    if w <= reserve:
        return HUM_VIDE + w / reserve * (cc - HUM_VIDE)
    return min(HUM_CAP, cc + (w - reserve) / trous * (HUM_CAP - cc))


def part_reserve(eco, r: int, c: int) -> float:
    """L'eau du haut d'une parcelle, en part de sa réserve : 0 = vide, 1 = pleine, au-delà
    l'eau est dans les gros pores. Se compare d'une terre à l'autre, à l'inverse de
    l'échelle 0 à 3."""
    bornes = bornes_haut(eco, r, c)
    return en_mm(eco.humidite.data[r][c], *bornes) / bornes[1]


def parts_du_haut(eco) -> list[list[float]]:
    """`part_reserve` de TOUTES les parcelles d'une tuile, rang par rang. Même calcul, au bit
    près (`tests/test_vitesse_semaine.py`), mais ce qui ne tient qu'à la terre est lu une fois
    (relève des vivaces ⑦ : trois cartes par tuile et par semaine)."""
    sol = eco.soil_type
    base, trous, plein = CAPACITE_CHAMP[sol], TROUS[sol], EPAISSEUR_CM[0] * MM_PAR_CM[sol]
    grille = []
    for eaux, stables, epaisseurs in zip(eco.humidite.data, eco.om_stable.data,
                                         eco.epaisseur_sol.data):
        rang = []
        for h, stable, epaisseur in zip(eaux, stables, epaisseurs):
            humus, epaisseur = stable / OM_PLEIN, epaisseur / EPAISSEUR_NORM_REF
            cc = (base + CC_HUMUS * (humus if humus < 1.0 else 1.0)
                  + CC_EPAISSEUR * (epaisseur if epaisseur < 1.0 else 1.0))
            reserve = plein * cc / base
            if h <= HUM_VIDE:
                mm = 0.0
            elif h <= cc:
                mm = (h - HUM_VIDE) / (cc - HUM_VIDE) * reserve
            else:
                mm = reserve + (h - cc) / (HUM_CAP - cc) * (reserve * trous)
            rang.append(mm / reserve)
        grille.append(rang)
    return grille


def eau_et_air(h: float, cc: float) -> float:
    """L'eau du haut (`h`, échelle 0 à 3) vue par des racines qui RESPIRENT, sur une échelle
    commune à toutes les terres : 2,0 = les gros trous sont vides, 3,0 = ils sont pleins.
    `cc` = la réserve pleine de CETTE terre, sur 0 à 3.

    📖 C'est par les gros trous que l'air descend aux racines. Tant que la réserve `cc` n'est
    pas dépassée, ils sont vides et la terre respire, même pleine : une argile à 2,2 va bien.
    Au-delà, seule compte la part des gros trous que l'eau a prise.

    Sous `cc`, l'humidité telle quelle, 2,0 au plus. Une terre qui retient peu (sable,
    `cc` = 1,3) saute donc à 2,0 en passant `cc` : sans effet, aucun lecteur ne s'en sert
    au-dessous de `HUM_EXCES` (2,3)."""
    if h <= cc:
        return min(h, GROS_TROUS_VIDES)
    return GROS_TROUS_VIDES + (h - cc) / (HUM_CAP - cc) * (HUM_CAP - GROS_TROUS_VIDES)


@lru_cache(maxsize=None)
def etages_dessous(profil: tuple) -> tuple[float, ...]:
    """(K1, K2, M1, M2, v0, v1, v2) d'un profil : réserve et plafond (réserve + gros
    pores) du milieu et du fond, en mm ; part de l'excès qui quitte en une semaine le
    haut, le milieu et le fond. L'eau passe à la vitesse du plus lent des deux étages."""
    haut, milieu, fond = profil
    k1 = MM_PAR_CM[milieu] * EPAISSEUR_CM[1]
    k2 = MM_PAR_CM[fond] * EPAISSEUR_CM[2]
    return (k1, k2, k1 * (1.0 + TROUS[milieu]), k2 * (1.0 + TROUS[fond]),
            min(PART[haut], PART[milieu]), min(PART[milieu], PART[fond]), PART[fond])


# --- Une semaine ---------------------------------------------------------------------
def semaine_parcelle(eau: tuple, pluie: float, air: float, reserve: float, trous: float,
                     dessous: tuple, nappe: bool) -> tuple[tuple, tuple]:
    """Une semaine d'eau sur UNE parcelle, tout en mm. `eau` = (haut, milieu, fond),
    `air` = ce que l'air demande quand le haut est bien pourvu.
    Rend l'eau de la semaine suivante et les flux (bu par l'air, descendu du haut, sorti
    par le fond, débordé en surface, amené par la nappe) : rien ne se perd en route."""
    w, w1, w2 = eau
    k1, k2, m1, m2, v0, v1, v2 = dessous
    w += pluie
    bu = min(air * min(1.0, w / (AIR_FREIN * reserve)),
             max(0.0, w - AIR_PLANCHER * reserve))
    w -= bu
    descendu = sorti = amene = 0.0
    if nappe:
        amene = (m1 - w1) + (m2 - w2)
        w1, w2 = m1, m2
    else:                      # de bas en haut : chaque étage fait d'abord sa place
        sorti = max(0.0, w2 - k2) * v2
        w2 -= sorti
        passe = min(max(0.0, w1 - k1) * v1, m2 - w2)
        w1 -= passe
        w2 += passe
        descendu = min(max(0.0, w - reserve) * v0, m1 - w1)
        w -= descendu
        w1 += descendu
    deborde = max(0.0, w - reserve - trous)
    if deborde:
        w = reserve + trous
    return (w, w1, w2), (bu, descendu, sorti, deborde, amene)


def semaine_tuile(eco, semaine: int, evenement: str, plots_secs=None,
                  apport_plots: dict | None = None, soif: float | None = None,
                  vent_partout: float | None = None) -> list:
    """Une semaine d'eau sur toute une tuile : écrit `humidite`, `mm_milieu`, `mm_fond`,
    `eau_surface` (ce qui ne tient plus dans le haut) et `drainage_last` (ce qui descend
    du haut, lu par le lessivage). L'eau qui passe du milieu au fond, puis dehors, emporte
    leurs minéraux (`mineraux.descendre`). Rend `drainage_last` en liste `[(r, c, perte)]`.

    `soif` = ce que l'air de CETTE semaine peut boire, en mm sans vent
    (`sim/soif_air.py`) ; chaque parcelle y ajoute le vent qui l'atteint (`eco.vent`, l'abri
    compris). Absente, l'air boit la moyenne de la `semaine` de l'année, sans vent.
    `vent_partout` (option d'`init` `sans_abri`, un instrument de mesure) : ce vent-là sur
    toutes les parcelles, comme si rien ne l'arrêtait ; `eco.vent` n'est alors pas lu.
    `evenement` donne la pluie. Sous un toit (`plots_secs`) il ne pleut pas ; son égout
    (`apport_plots`, ancienne unité) s'ajoute."""
    fond_mm = 0.0 if evenement == SANS_PLUIE else PLUIE_FOND_MM * RYTHME
    averse_mm = PLUIE_AVERSE_MM * RYTHME if evenement in AVERSES else 0.0
    soif_air = etp(semaine) * RYTHME if soif is None else soif
    dessous = etages_dessous(eco.profil)
    nappe = {(r, c) for r, c, _ in eco.sources or ()} | eco.nappe_berge
    mare = bool(eco.sources)
    pertes = []
    for r in range(eco.rows):
        hum, milieu, fond = eco.humidite.data[r], eco.mm_milieu[r], eco.mm_fond[r]
        lumiere, couvert = eco.lumiere.data[r], eco.couverture_sol.data[r]
        paillis, structure = eco.paillage.data[r], eco.structure_sol.data[r]
        altitude, marais = eco.altitude.data[r], eco.marais_etat[r]
        vent = (None if soif is None else eco.vent.data[r] if vent_partout is None
                else [vent_partout] * eco.cols)
        for c in range(eco.cols):
            cc, reserve, trous = bornes_haut(eco, r, c)
            if plots_secs and (r, c) in plots_secs:
                pluie = 0.0
            else:
                pluie = fond_mm
                if averse_mm:
                    # L'averse court des bosses vers les creux ; un sol battu en perd.
                    topo = (altitude[c] - ALT_BASE) / ALT_AMPLITUDE
                    pluie += (averse_mm * (1.0 - RELIEF_APPORT_COEF * topo)
                              * (0.5 + 0.5 * structure[c]))
            if apport_plots:
                pluie += apport_plots.get((r, c), 0.0) * MM_PAR_LAME * RYTHME
            air = soif_air * (AIR_FERME + (1.0 - AIR_FERME) * (1.0 - couvert[c]) * lumiere[c])
            if vent is not None:
                air *= vent_seche(vent[c])
            if paillis[c] > 0.0:
                air *= 1.0 - FREIN_PAILLIS * paillis[c] * eco.nature_at(r, c)["humidite_w"]
            avant = milieu[c]
            (w, milieu[c], fond[c]), (_, descendu, sorti, deborde, _) = semaine_parcelle(
                (en_mm(hum[c], cc, reserve, trous), milieu[c], fond[c]), pluie, air,
                reserve, trous, dessous, (mare and marais[c]) or (r, c) in nappe)
            # Passé du milieu au fond = ce que le milieu avait, plus ce qui lui est venu du
            # haut, moins ce qu'il garde. Sous une nappe, l'eau monte : rien ne passe.
            passe = max(0.0, avant + descendu - milieu[c])
            if passe or sorti:
                descendre(eco.mineraux, r, c, passe / LESSIVAGE_PLEIN_MM,
                          sorti / LESSIVAGE_PLEIN_MM)
            if deborde:
                eco.eau_surface.add(r, c, deborde / trous * (HUM_CAP - cc))
            hum[c] = en_h(w, cc, reserve, trous)
            perte = descendu / LESSIVAGE_PLEIN_MM * DRAINAGE_PERTE_REF
            eco.drainage_last.data[r][c] = perte
            pertes.append((r, c, perte))
    return pertes


# --- L'eau versée d'un coup ------------------------------------------------------------
def verser(eco, r: int, c: int, mm: float) -> float:
    """Verse `mm` d'eau d'un coup sur une parcelle de tuile (arrosoir, tonne renversée).

    📖 Le haut remplit d'abord sa réserve. Le reste descend tout de suite, par les gros
    pores : au milieu, puis au fond, chacun jusqu'à son plafond. Ce qui ne trouve plus de
    place dessous reste dans les gros pores du haut, puis en lame à la surface. Peu
    d'eau ne mouille que le dessus ; beaucoup d'un coup nourrit les racines profondes.

    Rend ce qui file, en mm : l'eau qu'aucun étage ni la lame ne peut plus tenir."""
    m1, m2 = etages_dessous(eco.profil)[2:4]
    bornes = cc, reserve, trous = bornes_haut(eco, r, c)
    haut = en_mm(eco.humidite.data[r][c], *bornes)
    pris = min(mm, max(0.0, reserve - haut))
    haut, reste = haut + pris, mm - pris
    for etage, plafond in ((eco.mm_milieu, m1), (eco.mm_fond, m2)):
        pris = min(reste, max(0.0, plafond - etage[r][c]))
        etage[r][c] += pris
        reste -= pris
    pris = min(reste, max(0.0, reserve + trous - haut))
    haut, reste = haut + pris, reste - pris
    eco.humidite.set(r, c, en_h(haut, *bornes))
    par_mm = (HUM_CAP - cc) / trous            # la lame se compte sur l'échelle du haut
    lame = min(reste * par_mm, HUM_CAP - eco.eau_surface.data[r][c])
    eco.eau_surface.add(r, c, lame)
    return reste - lame / par_mm


# --- L'eau en trop, et son départ --------------------------------------------------------
def eau_en_trop(eco, r: int, c: int) -> float:
    """L'eau logée dans les GROS trous du haut et du milieu d'une parcelle de tuile, en mm :
    celle qui dépasse la réserve et prend la place de l'air. 0 = la terre respire."""
    bornes = bornes_haut(eco, r, c)
    return (max(0.0, en_mm(eco.humidite.data[r][c], *bornes) - bornes[1])
            + max(0.0, eco.mm_milieu[r][c] - etages_dessous(eco.profil)[0]))


def ressuyer(eco, r: int, c: int) -> None:
    """Vide d'un coup les gros trous du haut et du milieu (geste `drainer`). 📖 Un fossé
    n'emporte que l'eau qui coule : celle des petits trous, la RÉSERVE, la terre la retient.
    La parcelle garde donc de quoi boire, et l'air redescend aux racines. Le fond, sous
    60 cm, est plus bas que le fossé : il ne change pas."""
    eco.humidite.set(r, c, min(eco.humidite.data[r][c], capacite_champ(eco, r, c)))
    eco.mm_milieu[r][c] = min(eco.mm_milieu[r][c], etages_dessous(eco.profil)[0])


# --- L'ouverture d'un jardin, et la terre hors des tuiles ----------------------------
def ouvrir_haut(eco) -> None:
    """Le haut d'une tuile à l'ouverture d'un jardin, fin du printemps : réserve pleine.
    La tuile de la mare garde l'eau posée par `poser_mare`, sans dépasser cette réserve
    hors du marais."""
    for r in range(eco.rows):
        for c in range(eco.cols):
            if eco.marais_etat[r][c]:
                continue
            cc = capacite_champ(eco, r, c)
            eco.humidite.set(r, c, min(eco.humidite.data[r][c], cc) if eco.sources else cc)


def parts_moyennes(ecos) -> tuple[float, float, float]:
    """Part de réserve (1 = pleine) de chaque étage, en moyenne sur ces tuiles. Sommes
    exactes : l'ordre des tuiles ne décide rien."""
    parts = ([], [], [])
    for eco in ecos:
        k1, k2 = etages_dessous(eco.profil)[:2]
        for haut, milieu, fond in zip(parts_du_haut(eco), eco.mm_milieu, eco.mm_fond):
            parts[0].extend(haut)
            parts[1].extend([mm / k1 for mm in milieu])
            parts[2].extend([mm / k2 for mm in fond])
    return tuple(fsum(p) / len(p) if p else 0.0 for p in parts)


def eau_hors_tuile(parts: tuple, facteur: float) -> dict:
    """L'eau d'une cellule hors tuile (terre ordinaire, sans humus compté) : celle des
    tuiles (`parts_moyennes`) × `facteur` en haut. Dessous, l'écart est moitié moindre.
    `eau` sur l'échelle 0 à 3, `mm_milieu` et `mm_fond` en mm."""
    cc, trous = CAPACITE_CHAMP["terre"], TROUS["terre"]
    haut, milieu, fond = (min(1.0 + trous, part * f) for part, f in
                          zip(parts, (facteur, (1.0 + facteur) / 2.0, (1.0 + facteur) / 2.0)))
    r0, r1, r2 = (cm * MM_PAR_CM["terre"] for cm in EPAISSEUR_CM)
    return {"eau": en_h(haut * r0, cc, r0, r0 * trous),
            "mm_milieu": milieu * r1, "mm_fond": fond * r2}
