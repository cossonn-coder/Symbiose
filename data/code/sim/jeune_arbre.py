"""
SYMBIOSE — sim/jeune_arbre.py
UN JEUNE ARBRE PAR CORRESPONDANCE (petits correctifs ③) : commandé au catalogue, livré en
pot la semaine suivante, à planter quand on veut.

Les treize arbres de `PERENNIAL_CATALOGUE`, dès le départ, autant qu'on veut. Le colis pris,
un pot de terreau attend près de la boîte aux lettres, avec dedans un arbre de deux ans :
la charpente de son âge (`precroissance.pre_croitre`), les gènes d'une variété, propres à
chacun. La mise en terre est le geste `repiquer`, déjà écrit : l'arbre garde son identité,
laisse une part de ses radicelles dans le pot et les refait sur ses réserves.

📖 Pourquoi un arbre en pot ne meurt pas : `Container.tick` ne tient ni bilan de sucres, ni
gel, ni âge. Le pot est donc une salle d'attente, comme les godets de l'ouverture. Dehors,
il reçoit la pluie de fond et la lumière de sa place, tuile ou allée : un pot a ses propres
champs. L'arbre boit cette pluie à mesure, sa terre reste sèche ; il en garde la mémoire
(`drought_memory`), pas de blessure.

`origine = "magasin"` : l'arbre n'est ni semé par le joueur ni venu seul, il ne prouve donc
aucun des deux chemins de maîtrise (`maitrise_detection`, `arbre_venu_seul`).

État : rien en propre, l'arbre vit dans `game_state["containers"]`. Zéro RNG : gènes et port
tirés au hash de la place et de la semaine. OPT-IN joueur, hors tick → golden intact.
COUCHES : niveau `sim`.
"""
from __future__ import annotations

from constants import PLOT_CM
from fields import form_seed_at, variete_genes
from plants.catalogue import PERENNIAL_CATALOGUE
from sim import appentis_lieu, puits
from sim.actions.deblocage import marquer_action
from sim.outils_objets import _etendue_monde
from sim.precroissance import pre_croitre
from world import make_container, planter_dans
from world.interieur import est_interieur

TYPE_COLIS = "jeune_arbre"
AGE_ANS = 2.0

# --- Placeholders de calibrage F5 --------------------------------------------------
COUT_COMMANDE = 40.0
ECART_CM = 80.0                    # entre deux pots, et entre un pot et ce qui l'entoure
# Pourquoi un si grand pot. Ce qui tue un arbre repiqué, c'est le CHIGNON : à l'étroit, il
# perd jusqu'à 70 % de ses radicelles (`sim/repiquage.py`), boit au tiers de sa soif et
# paie leur repousse sur des réserves de deux ans d'âge. `Container.serrage` compare la
# hauteur de l'arbre (0,6 à 1,7 m) aux litres : 200 L est le plus petit volume essayé où le
# sapin, le plus fragile, passe à tout coup (mesures : `03` du `00_etat.md` du sprint).
VOLUME_POT_L = 200.0
# Repiqué en été ou en automne, il refait feuilles et racines au premier printemps froid,
# souvent à l'ombre de ses voisins : plusieurs espèces y laissent toutes leurs réserves.
CONSEIL = "à planter au printemps, en pleine lumière"


# --- Offre --------------------------------------------------------------------
def offre(game_state: dict) -> list[dict]:
    """Les treize articles, dans les mondes de JEU seulement (comme `tonne.offerte`)."""
    if appentis_lieu.lire(game_state) is None:
        return []
    return [{"objet": cle, "type": TYPE_COLIS, "cout_vigueur": COUT_COMMANDE,
             "rachat": False, "conseil": CONSEIL} for cle in PERENNIAL_CATALOGUE]


def nom_article(article: dict) -> str:
    """Le nom d'un article dans les phrases du joueur : « chêne », pas la clé `chene`."""
    return (PERENNIAL_CATALOGUE[article["objet"]].name.lower() if article["type"] == TYPE_COLIS
            else article["objet"])


# --- Où poser le pot --------------------------------------------------------------
def _dist2_segment(x: float, y: float, a, b) -> float:
    """Carré de la distance au segment [a, b], parallèle à un axe (le chemin l'est)."""
    dx = max(min(a[0], b[0]) - x, 0.0, x - max(a[0], b[0]))
    dy = max(min(a[1], b[1]) - y, 0.0, y - max(a[1], b[1]))
    return dx * dx + dy * dy


def _libre(game_state: dict, geo: dict, x: float, y: float) -> bool:
    """Ni autre pot, ni boîte, ni chemin, ni puits, ni tronc, ni eau à moins de `ECART_CM`."""
    e, e2 = ECART_CM, ECART_CM ** 2
    voisins = [(geo["x_cm"], geo["y_cm"])] + [
        (c.x_cm, c.y_cm) for c in game_state.get("containers", ())]
    if any((vx - x) ** 2 + (vy - y) ** 2 < e2 for vx, vy in voisins):
        return False
    if (_dist2_segment(x, y, *geo["chemin"]) < e2
            or puits.touche(game_state, x - e, y - e, x + e, y + e)
            or est_interieur(x, y, game_state["house"])):
        return False
    for t in game_state["tiles"]:
        lx, ly = x - t.origin_x_cm, y - t.origin_y_cm
        if any(getattr(p.plant_class, "ligneux", False)
               and (p.x_cm - lx) ** 2 + (p.y_cm - ly) ** 2 < e2 for p in t.plants):
            return False
        r, c = int(ly // PLOT_CM), int(lx // PLOT_CM)
        if t.is_valid_plot(r, c) and (
                (r, c) in t.plots_couverts
                or any((r, c) == (sr, sc)
                       for sr, sc, _ in game_state["eco"][t.tile_id].sources or ())):
            return False
    return True


def place_libre(game_state: dict) -> tuple[float, float]:
    """La place libre la plus proche de la boîte aux lettres, en repère MONDE, sur un
    quadrillage de pas `ECART_CM`. Jardin plein : la case la plus proche quand même (un
    arbre payé est toujours livré, `deplacer_pot` le sortira de là)."""
    from sim.boite_aux_lettres import geometrie     # il importe `sim.catalogue`, qui nous importe
    geo = geometrie(game_state)
    bx, by = geo["x_cm"], geo["y_cm"]
    lx, ly = _etendue_monde(game_state)
    m = ECART_CM / 2.0
    n = int(max(lx, ly) // ECART_CM) + 1
    cases = sorted(((i * i + j * j, bx + i * ECART_CM, by + j * ECART_CM)
                    for i in range(-n, n + 1) for j in range(-n, n + 1)
                    if m <= bx + i * ECART_CM <= lx - m and m <= by + j * ECART_CM <= ly - m
                    and (i or j)))
    return next(((x, y) for _, x, y in cases if _libre(game_state, geo, x, y)), cases[0][1:])


# --- Recevoir -----------------------------------------------------------------
def recevoir(game_state: dict, player: str, espece: str) -> None:
    """Le colis pris : le pot est posé, l'arbre dedans, et `repiquer` s'ouvre (« posséder
    vaut avoir posé », patron des godets ; l'appelant réévalue les déblocages)."""
    x, y = place_libre(game_state)
    seed, semaine = int(game_state.get("seed", 0)), int(game_state.get("week", 0))
    classe = PERENNIAL_CATALOGUE[espece]
    pot = make_container("pot", "terreau", VOLUME_POT_L, x, y,
                         container_id=f"jeune_{espece}_{semaine}_{int(x)}_{int(y)}")
    arbre = planter_dans(pot, classe)
    arbre.genes, arbre.F = variete_genes(classe, seed, semaine, 0, 0, x, y)
    arbre.form_seed = form_seed_at(seed, x, y, semaine)
    arbre.origine = "magasin"
    pre_croitre(arbre, seed, AGE_ANS)
    arbre.age_years = AGE_ANS
    game_state.setdefault("containers", []).append(pot)
    marquer_action(game_state, player, "poser_pot")
