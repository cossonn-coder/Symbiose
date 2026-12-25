"""
SYMBIOSE — sim/releve.py
LES GRAINES DES VIVACES : une fois l'an, en automne, une vivace sème autour d'elle.
Conception : `docs/vegetal/sante/conception_releve_vivaces.md`, points 1 et 2.

📖 Pédagogie — avant, une vivace mûre posait chaque automne un jeune, tout fait, sur la parcelle la
plus claire à moins d'un mètre cinquante. Maintenant elle lâche des GRAINES, et chacune court sa
chance, deux fois :
  - à la CHUTE : il lui faut du clair au sol, ou du phosphore, selon sa fiche
    (`sim.clonal.chance_de_prendre`, le même besoin que les touffes) ;
  - à la LEVÉE, au printemps d'après : la lumière du moment, un tapis pas trop serré, la chaleur, le
    pH (`sim.succession`, comme toute graine en terre). Entre les deux, le mulot en mange.
Le besoin de lumière compte donc deux fois. Compté une seule fois, l'achillée envahit : 63 à 113
pieds en cinq ans [essai, n=3 graines].

QUI SÈME ICI : les vivaces dont personne d'autre ne porte la relève (`seme_ses_graines`). Les arbres
gardent leur recrue directe, les fruitiers sèment par leurs fruits, les espèces à archétype lèvent de
la réserve du sol. QUAND : à l'âge des premières graines de l'espèce (`graines_des_ans`, sa fiche).

L'ALLÉE. Une graine tombée dessus est perdue ; tombée chez la voisine, elle y attend le printemps.
La voisine a peut-être déjà vécu sa semaine, ou pas encore : ces graines passent donc par un TAMPON
du monde (`game_state`), vidé après la boucle des tuiles (`semer_en_face`), comme les touffes. L'ordre
des tuiles ne décide rien.

INVARIANTS (philo de design) :
  #2 — ni plafond ni bonus par espèce : la place, le clair et la terre décident ;
  #3 — déterministe, aucun hasard vivant : tout tirage passe par `_hash_noise`.

Couche `sim` : lit `fields` et `plants`. Appelé par `sim/engine` (étape 11b, puis fin de tick).
"""
from __future__ import annotations

import math

from fields import _hash_noise
from fields.seedbank import deposer_grain_sauvage, grain_sauvage
from fields.sous_sol import sous_sol_du_monde
from sim.clonal import _plot_of, chance_de_prendre
from sim.reproduction import graine_fertile, recrue_par_fruits

# Graines qu'un pied lâche par an, avant le taux de son espèce et la part fécondée de ses fleurs.
# Un trèfle bien visité en sème une vingtaine, une consoude deux [essai : 60].
GRAINES_PAR_PIED = 60
PORTEE_CM = 150.0                 # elles tombent à un mètre cinquante au plus [essai]
# Qui a semé la graine : le mot lu par la levée (`sim.succession`).
ORIGINE = "mere"

# Clé du tampon monde dans `game_state` : créée au besoin, retirée par `semer_en_face`.
TAMPON = "graines_tampon"
# Canaux de hash : quatre par graine et par an. Le premier rang (0) sert à arrondir leur nombre.
_CANAL, _PAR_AN = 0x6A1E00, 4 * 256
_ANGLE, _DISTANCE, _BESOIN = 0, 1, 2


def seme_ses_graines(cls) -> bool:
    """La relève de l'espèce passe-t-elle par ses graines à elle ? Vivace, sans courbe d'âge (ce
    n'est pas un arbre), sans archétype (elle ne lève pas de la réserve du sol), à graine fertile
    sous ce climat, et sans fruits semeurs. On ne trie pas sur « herbacée » : thym, lavande,
    myrtille, lierre et jasmin sont ligneux dans leur fiche."""
    return (cls.life_cycle == "perennial" and not hasattr(cls, "age_curve")
            and cls.archetype is None and graine_fertile(cls) and not recrue_par_fruits(cls))


def _place(tile, plante) -> tuple:
    """La place d'une plante dans le monde, au centimètre : deux tuiles n'ont pas la même."""
    return int(tile.origin_y_cm + plante.y_cm), int(tile.origin_x_cm + plante.x_cm)


def nombre_de_graines(mere, tile, taux: float, seed: int, week: int) -> int:
    """Graines lâchées cette année. `taux` = part de fleurs devenues graines (taux de l'espèce ×
    fécondation). La fraction de graine est tranchée par hash."""
    attendu = GRAINES_PAR_PIED * taux
    canal = _CANAL + (week - 1) // 52 * _PAR_AN
    return int(attendu) + (_hash_noise(seed, canal, *_place(tile, mere)) < attendu % 1.0)


def semer(mere, n: int, tile, eco, seed: int, week: int, genes: dict, expression: dict, F: float,
          dehors: list) -> None:
    """`mere` lâche `n` graines autour d'elle. Celles qui sortent de la tuile vont dans `dehors`."""
    cls, place = mere.plant_class, _place(tile, mere)
    for k in range(n):
        canal = _CANAL + (week - 1) // 52 * _PAR_AN + 4 * (k + 1)
        angle = 2.0 * math.pi * _hash_noise(seed, canal + _ANGLE, *place)
        # Racine du tirage : autant de graines par mètre carré près de la mère que loin d'elle.
        loin = PORTEE_CM * math.sqrt(_hash_noise(seed, canal + _DISTANCE, *place))
        x, y = mere.x_cm + loin * math.cos(angle), mere.y_cm + loin * math.sin(angle)
        tirage = _hash_noise(seed, canal + _BESOIN, *place)
        # Sans position à elle : elle lèvera quelque part dans sa parcelle, et le mulot peut la
        # déplacer (`sim/mulot.py` change la parcelle, pas les centimètres).
        graine = grain_sauvage(cls, genes, expression, ORIGINE, week, None, None, F)
        r, c = _plot_of(x, y)
        if tile.is_valid_plot(r, c):
            _tomber(cls, tile, eco, r, c, tirage, graine)
        else:
            dehors.append((place, k, tile, cls, x, y, tirage, graine))


def _tomber(cls, tile, eco, r: int, c: int, tirage: float, graine) -> None:
    """La graine touche terre. Elle reste si la parcelle a ce qu'il lui faut, et s'il y reste une
    place (trois graines sauvages au plus, celles des arbres comprises) ; sinon elle est perdue."""
    if tirage < chance_de_prendre(cls, eco, r, c):
        deposer_grain_sauvage(tile, r, c, graine)


def semer_en_face(game_state: dict) -> None:
    """Vide le tampon : les graines sorties de leur tuile tombent chez la voisine, ou se perdent
    (allée, ceinture, maison). Appelé UNE fois, après la boucle des tuiles et avant le mulot."""
    dehors = game_state.pop(TAMPON, None)
    if not dehors:
        return
    fenetres = [(t, fen) for t, fen in zip(game_state["tiles"],
                                           sous_sol_du_monde(game_state).fenetres)
                if not fen.isolee]              # tuiles superposées d'un banc : pas de voisine
    chez = {t.tile_id: fen for t, fen in fenetres}
    for _place_, _k, tile, cls, x, y, tirage, graine in sorted(dehors, key=lambda g: g[:2]):
        depart = chez.get(tile.tile_id)
        if depart is None:
            continue
        for hote, fen in fenetres:
            r, c = _plot_of(depart.ox + x - fen.ox, depart.oy + y - fen.oy)
            if hote is not tile and hote.is_valid_plot(r, c):
                _tomber(cls, hote, fen.eco, r, c, tirage, graine)
                break


def ligne_de_levee(plante, F: float, niche: float) -> str:
    """La ligne du journal quand la graine lève. C'est celle de l'ancienne recrue directe : la voix
    du carnet et la maîtrise de l'espèce (« amener à reproduction ») la lisent (`sim/evenements`).
    `auto` = née d'une mère seule, `biparental` = née d'un croisement."""
    return (f"    🌰 Reproduction : {plante.plant_class.name} @{plante.position} "
            f"[niche={niche:.3f} {'auto' if F > 0.0 else 'biparental'}]")
