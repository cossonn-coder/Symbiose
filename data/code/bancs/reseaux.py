"""
SYMBIOSE — bancs/reseaux.py
Bancs des RÉSEAUX DE CHAMPIGNONS (sprint réseaux fongiques ④, exigences EX-24, EX-28 à
EX-30 et EX-45). Cinq bancs, une question chacun. Aucun n'agit en cours de partie : ce
que le joueur doit faire est écrit dans l'« Usage ». Une parcelle = 50 cm ; la parcelle
(r, c) d'une tuile a son milieu en `x_cm = 50 c + 25`, `y_cm = 50 r + 25`. Les semaines se
comptent en `step_week` joués depuis l'ouverture.

`moutarde_ble` — que laisse la moutarde à la culture d'après ?
  Usage : `init config="moutarde_ble"` (semaine 1, mars). Deux carrés jumeaux de 7 × 7,
  semés en plein, un pied par parcelle : MOUTARDE et BLE.
    1. 52 semaines. Les deux cultures sont annuelles : elles meurent seules dans l'année.
    2. AVANT la 53ᵉ (mars de l'an 2) : `deraciner` ce qui vivrait encore, puis `planter` un
       `plantain` sur neuf parcelles, r et c valant 1, 3 ou 5, des deux côtés. La banque du
       joueur a les graines, toutes pareilles.
    3. Après la 56ᵉ : `fields` `reseau_racines`, moyenne de chaque carré (EX-28).
    4. Semaines 56 à 78 : somme de `plants[].bilan`, et compte des plantains qui portent le
       signe `pourpre` dans `plants[].leaf_symptoms` (EX-29).
  📖 La moutarde ne s'associe pas aux champignons des racines : un an sans hôte, et leur
  réseau dépérit. Le plantain d'après démarre sans eux, et il rougit, faute de phosphore.
  Les SUCRES qu'il perd viennent surtout d'ailleurs : le blé laisse trois à quatre fois plus
  de paille [semaine 28, trois graines], qui rend son azote tout l'automne. Un plantain ne le
  sent que si l'azote lui manque. D'où une terre USÉE, qui n'a plus ni azote, ni phosphore dans
  le dessus. Partie avec tout son azote, elle ouvrait l'an 2 juste au seuil où un plantain
  commence à en manquer : la pluie de la graine et le nombre de pieds décidaient du résultat.
  Neuf pieds ou dix-huit, espacés ou serrés : la COULEUR répond pareil. Les sucres aussi, depuis
  que la limace refuse le plantain (`fields/population/menu.py`) : serrés, l'écart allait de −22 à
  +5 % selon la graine (DEC-55), il va de −23 à −12 % [12 graines, une partie chacune]. Un réseau ne
  livre que le phosphore qui manque (DEC-53). Quand il en livrait aussi aux plantes rassasiées, dix-huit
  pieds serrés vidaient le dessus en un été, même après le blé, et l'écart de sucres se refermait
  à certaines graines. Aucune terre de départ n'y changeait rien (quinze essayées).

`moutarde_puis_plantain` — la même leçon, prête à regarder.
  Usage : `init config="moutarde_puis_plantain"`, puis regarder à ×4 : plantains pourpres sur
  MOUTARDE, verts sur BLE. C'est `moutarde_ble` joué par le vrai moteur jusqu'à la semaine
  `SEMAINE_LECON`, gestes 1 et 2 compris, faits à temps. Rien n'est posé à la main : planté un an
  trop tard, le même essai ne montre plus rien (recette du 2026-12-31).

`moutarde_ble_couvert` — à quoi sert une terre couverte l'hiver ?
  Usage : `init config="moutarde_ble_couvert"` (semaine 24, septembre), 28 semaines sans
  rien toucher ; `fields` `n_milieu` et `n_fond` (EX-30). MOUTARDE et NUE.

`souches` — qui arrive le premier garde la place ?
  Usage : `init config="souches"`, 104 semaines sans rien toucher ; `fields`
  `reseau_parasite` et `reseau_bois`, moyenne des neuf parcelles de la souche, r et c
  valant 2, 3 ou 4 (EX-24).
  OCCUPEE et LIBRE, la même souche ; la première est déjà prise par les champignons du bois.
  Le parasite attend au bord ouest des deux.

`souches_arbres` — le parasite tue-t-il les arbres ?
  Usage : `init config="souches_arbres"` (semaine 14, juin), 26 semaines sans rien toucher ;
  `plants[].reserves` (EX-45 ; la clé manque sur un arbre mort). Quatre pommiers du même
  âge, un par coin du monde : SAIN, SAIN_PARASITE, AFFAIBLI, AFFAIBLI_PARASITE.

Ce que ces mondes ont de FORCÉ, à dire quand on les compare au jardin :

  | banc                                    | jardin `full`                                   |
  |-----------------------------------------|-------------------------------------------------|
  | deux terres jumelles, posées en miroir  | chaque tuile a son humus, sa structure et son   |
  | de part et d'autre du milieu du monde   | dessous                                         |
  | `moutarde_ble` : ni azote, ni phosphore | phosphore du haut : 1,0 au départ, 0 à 0,4 par  |
  | dans le dessus ; dessous, les trois     | endroits après deux ans                         |
  | quarts du phosphore. La roche en rend : |                                                 |
  | l'an 2 s'ouvre entre 0,5 et 0,6 de      |                                                 |
  | l'équilibre, là où le réseau fait la    |                                                 |
  | différence entre une feuille verte et   |                                                 |
  | une pourpre                             |                                                 |
  | `moutarde_ble` : pas de gelée tardive,  | elles tombent, et tuent des semis de mars : ici |
  | le reste du ciel est celui de la graine | la moutarde entière, et la question avec elle   |
  | `souches` : bois occupé à 1, le plein   | 0,35 à 0,53 au mieux sur le bois mort, la       |
  |                                         | première année [graines 42, 7, 2026]. À 0,6, le |
  |                                         | parasite prendrait 0,55 de l'autre, et non 0,38 |
  |                                         | [mêmes graines]                                 |
  | `souches_arbres` : réserves × 0,1       | un arbre s'affaiblit de faim, de soif, de coupes|
  | ni herbes sauvages ni ceinture          | les deux                                        |

Pure COMPOSITION d'un état : golden NEUTRE (jamais monté pour smoke/full).
"""
from __future__ import annotations

from constants import PLOT_CM
from fields.ecofields.constants import ALT_BASE, OM_STABLE_INIT, STRUCTURE_INIT_PAR_SOL
from fields.sous_sol import ouvrir_haut
from plants import AppleTree, Mustard, Wheat
from plants.genetics import GENE_NAMES, neutre
from plants.species import PlantainLanceole
from sim.actions import deraciner, planter
from sim.engine import Engine
from sim.seeds import PlayerSeedBank, Seed
from sim.weather import fenetre_evenement, weather_at
from .base import build_banc_tile, monde
from .racines import JARDIN, post_init  # noqa: F401  (pas d'herbes sauvages, comme là-bas)
from .sous_sol import AGE_ARBRES_DEMO, _installee

MONDE_CM = 2000.0
COTE = 7                                 # parcelles : 3,5 m, un petit carré de potager
ALLEE_CM = 100.0                         # entre les deux carrés, au milieu du monde
OY = 1550.0                              # au sud, loin de l'ombre de la maison
TOUT = [(r, c) for r in range(COTE) for c in range(COTE)]
PLANTAINS = [(r, c) for r in (1, 3, 5) for c in (1, 3, 5)]

PHOSPHORE_DESSOUS = 0.75                 # part de ce que cette terre a d'ordinaire
GELEE = "Gelée tardive"
SEMAINE_COUVERT = 24                     # septembre
SEMAINES_CULTURE = 52                    # la moutarde et le blé ; le plantain suit aussitôt
SEMAINE_LECON = 58                       # semaines jouées à l'ouverture (l'écran dit 59)

SOUCHE = [(r, c) for r in (2, 3, 4) for c in (2, 3, 4)]
BORD = [(r, 1) for r in (2, 3, 4)]       # où le parasite attend
BOIS, DIAMETRE_CM = 3.0, 30.0            # la plus grosse souche du jardin (`bois_initial`)
OCCUPEE = 1.0
PARASITE = 0.3                           # à 0,6, le pommier affaibli de la graine 7 meurt

COTE_ARBRE = 8
AFFAIBLI = 0.1                           # part des réserves qui reste à l'arbre
SEMAINE_ARBRES = 14                      # juin : l'arbre affaibli a déjà ses feuilles


def _jumelle(nom: str, cote: int, ox: float, oy: float, **ecarts):
    """Une tuile de terre aux valeurs du jardin. Humus, structure et foyers du parasite se
    tirent d'ordinaire du NOM de la tuile : ici on les pose, sinon les jumelles diffèrent.
    Reste, de ce tirage, le grain fin de l'eau, de la vie et de l'épaisseur du sol."""
    tile, eco = build_banc_tile(nom, "terre", cote, cote, ox, oy,
                                **{**JARDIN["terre"], "altitude": ALT_BASE,
                                   "om_stable": OM_STABLE_INIT,
                                   "structure_sol": STRUCTURE_INIT_PAR_SOL["terre"], **ecarts})
    ouvrir_haut(eco)
    eco.reseaux["parasite"] = [[0.0] * cote for _ in range(cote)]
    return tile, eco


def _deux_carres(ordre, **ecarts):
    """Deux carrés jumeaux, d'ouest en est dans l'`ordre` donné, en miroir autour du milieu
    du monde : la maison et le vent les traitent presque pareil. `ordre` retourné = les
    carrés échangés, pour vérifier que la place ne fait pas la réponse."""
    ouest = (MONDE_CM - ALLEE_CM) / 2 - COTE * PLOT_CM
    return {nom: _jumelle(nom, COTE, ouest + i * (COTE * PLOT_CM + ALLEE_CM), OY, **ecarts)
            for i, nom in enumerate(ordre)}


def _monde(tuiles, banque=None):
    return monde([tile for tile, _ in tuiles.values()],
                 {nom: eco for nom, (_, eco) in tuiles.items()}, banque=banque)


def _plantains_pareils(combien: int) -> PlayerSeedBank:
    """Des graines aux gènes de l'espèce : sans gènes, chacune en tirerait de sa place."""
    banque = PlayerSeedBank()
    for _ in range(combien):
        banque.add(Seed(species="plantain",
                        genes={gene: neutre(gene, PlantainLanceole) for gene in GENE_NAMES}))
    return banque


def moutarde_ble(ordre=("MOUTARDE", "BLE")):
    tuiles = _deux_carres(ordre, n=0.0, p=0.0)
    for nom, (tile, eco) in tuiles.items():
        for azote, phosphore, _ in eco.mineraux:         # ceux du milieu, puis du fond
            azote[:] = [[0.0] * COTE for _ in range(COTE)]
            phosphore[:] = [[p * PHOSPHORE_DESSOUS for p in ligne] for ligne in phosphore]
        for place in TOUT:
            tile.add_plant({"MOUTARDE": Mustard, "BLE": Wheat}[nom], *place)
    return _monde(tuiles, _plantains_pareils(4 * len(PLANTAINS)))


def post_init_moutarde_ble(game_state: dict, player: str) -> None:
    """Pas d'herbes sauvages, et du beau temps à la place des gelées tardives, les deux
    printemps. Une gelée de mars tue tout le semis de moutarde : on comparerait alors une
    terre nue à du blé. Ce qu'impose l'`init` passe devant."""
    post_init(game_state, player)
    debut, fin = fenetre_evenement(GELEE)
    sans_gelee = {semaine: "beau" for semaine in range(debut, fin + 1)
                  if any(weather_at(game_state["seed"], semaine + an).kind == GELEE
                         for an in (0, 52))}
    game_state["temps_impose"] = {**sans_gelee, **game_state.get("temps_impose", {})}


def post_init_moutarde_puis_plantain(game_state: dict, player: str) -> None:
    """Joue `moutarde_ble` jusqu'à `SEMAINE_LECON` : une année de culture, ce qui vit encore
    arraché, neuf plantains par carré plantés dans la foulée, puis l'attente.

    📖 Pourquoi ici et pas dans la fabrique ? Le temps qu'il fait dépend de la graine de la
    partie, et la fabrique ne la connaît pas ; elle n'existe qu'à ce point de l'`init`. Le
    `Engine` d'ici ne garde rien pour lui : tout l'état est dans `game_state`, que celui du
    serveur reprend tel quel."""
    post_init_moutarde_ble(game_state, player)
    moteur = Engine(game_state)
    for _ in range(SEMAINES_CULTURE):
        moteur.tick_semaine()
        game_state["log"].clear()                        # comme le serveur, chaque semaine
    for tile in game_state["tiles"]:
        eco = game_state["eco"][tile.tile_id]
        faits = [deraciner(game_state, player, plante, eco)
                 for plante in list(tile.plants) if plante.is_alive]
        faits += [planter(game_state, player, tile, eco, "plantain", r, c,
                          x_cm=(c + 0.5) * PLOT_CM, y_cm=(r + 0.5) * PLOT_CM)
                  for r, c in PLANTAINS]
        if not all(faits):
            raise RuntimeError(f"banc moutarde_puis_plantain : geste refusé sur {tile.tile_id}")
    for _ in range(SEMAINE_LECON - SEMAINES_CULTURE):
        moteur.tick_semaine()
        game_state["log"].clear()


def moutarde_ble_couvert(ordre=("MOUTARDE", "NUE")):
    tuiles = _deux_carres(ordre)
    for place in TOUT:
        tuiles["MOUTARDE"][0].add_plant(Mustard, *place)
    return _monde(tuiles)


def souches(ordre=("OCCUPEE", "LIBRE")):
    tuiles = _deux_carres(ordre)
    for nom, (_, eco) in tuiles.items():
        for r, c in SOUCHE:
            eco.deposer_litiere(r, c, "bois", BOIS, DIAMETRE_CM)
            if nom == "OCCUPEE":
                eco.mycelium.set(r, c, OCCUPEE)
        for r, c in BORD:
            eco.reseaux["parasite"][r][c] = PARASITE
    return _monde(tuiles)


def souches_arbres(ordre=("SAIN", "SAIN_PARASITE", "AFFAIBLI", "AFFAIBLI_PARASITE")):
    """Un arbre par coin du monde : 16 m entre deux pieds voisins. Chaque arbre au parasite
    a son témoin en miroir, de l'autre côté du même bord."""
    est = MONDE_CM - COTE_ARBRE * PLOT_CM
    tuiles = {}
    for nom, (ox, oy) in zip(ordre, ((0.0, 0.0), (est, 0.0), (0.0, est), (est, est))):
        tile, eco = tuiles[nom] = _jumelle(nom, COTE_ARBRE, ox, oy)
        arbre = _installee(tile, AppleTree, (COTE_ARBRE // 2, COTE_ARBRE // 2), AGE_ARBRES_DEMO)
        if nom.startswith("AFFAIBLI"):
            arbre.reserves *= AFFAIBLI
        if nom.endswith("PARASITE"):
            for ligne in eco.reseaux["parasite"]:
                ligne[:] = [PARASITE] * COTE_ARBRE
    return _monde(tuiles)
