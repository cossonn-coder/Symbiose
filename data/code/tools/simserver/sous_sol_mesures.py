"""
SYMBIOSE — tools/simserver/sous_sol_mesures.py
Ce que l'epic SOUS-SOL promet, MESURÉ pendant une partie (sprint rapports courts ②) : la
relève, l'eau, les champignons, la nourriture, les racines des arbres. Ici on relève et on
range ; `sous_sol_page.py` en tire la page, `tools/comparer_parties.py` compare deux parties.

📖 Pédagogie — deux rythmes, parce que deux sortes de choses :
  - ce qui change d'une SEMAINE à l'autre (l'eau, la soif, l'étouffement, le pourpre) se
    compte chaque semaine et se rend par saison : une seule semaine dirait surtout s'il
    vient de pleuvoir ;
  - ce qui change lentement (les pieds, les champignons, les minéraux, les racines) se lit
    une fois, la dernière semaine de la saison.
Les parts de plantes sont rangées en COMPTES (plantes × semaines), pas en pourcentages :
des comptes s'additionnent d'une tuile à l'autre, des pourcentages non.

LIRE SANS ÉCRIRE — deux lectures du moteur écrivent : `SousSol.cellule` peut créer une
cellule, et `racines_de` refait la liste d'une plante et passe par `cellule`. Une mesure qui
s'en servirait changerait la partie qu'elle mesure. On relit donc les racines que le tick
vient de poser sur la plante (`_racines`), et rien si elles manquent.

Hors serveur ou sans relevé, rien ne tourne : golden neutre. Les pots ne sont pas comptés.
"""
from __future__ import annotations

import json
import zlib
from collections import Counter
from math import fsum

from calendrier import est_fin_saison, saison_de, wiy_de
from fields.ecofields.nutriments import equilibre_roche
from fields.sous_sol.fiches_reseaux import FICHES
from plants.physiologie import forme_de_vie
from sim.causes_bilan import voix_cause
from sim.semiologie import asphyxie, cause_pourpre, pourpre, secheresse

from .chronique import _an, _cle
from .eau_pont import CHAMPS_EAU, carte_eau
from .lancement import LANCEMENT

DURABLES = ("vivace", "arbuste", "arbre")   # celles qu'on attend encore dix ans après
SIGNE_PLEIN = 0.9        # pourpre au-dessus : presque toutes les feuilles sont teintes
OCCUPEE = 0.01           # densité d'un réseau à partir de laquelle on dit la parcelle prise
# Semaines passées depuis la DERNIÈRE bêche (`eco.coupes` : None = jamais bêchée, 0 = à
# l'instant, un de plus à chaque tick) → nom de la tranche. Le réseau met des mois à revenir.
TRANCHES = ((13, "moins_de_3_mois"), (52, "3_a_12_mois"), (float("inf"), "plus_d_un_an"))
JAMAIS = "jamais"

# Deux listes du brut sont des lignes de tableau, pas des dictionnaires : répéter les noms à
# chaque arbre de chaque saison doublait le fichier. Le brut porte leurs colonnes.
COLONNES = {
    "releve": ["pieds", "moins_d_un_an", "poses_a_l_ouverture", "age_du_plus_vieux"],
    "arbres": ["espece", "tuile", "age", "allee", "voisine", "ceinture", "cause", "limitant",
               "manque", "part_trouvee"]}

_COMPTES = ("plantes", "soif", "etouffent", "en_feuilles", "pourpres", "pleins", "froid")


def _vivants(gs: dict) -> list[tuple]:
    return [(t.tile_id, p) for t in gs["tiles"] for p in t.plants if p.is_alive]


def _signes(plantes, eco) -> Counter:
    """Combien de ces plantes ont soif, étouffent, sont pourpres. Une plante sans feuilles, ou
    née cette semaine, n'a pas de mémoire du phosphore : elle ne compte pas `en_feuilles`."""
    n = Counter(dict.fromkeys(_COMPTES, 0))
    for p in plantes:
        n["plantes"] += 1
        n["soif"] += secheresse(p, eco, None) > 0.0
        n["etouffent"] += asphyxie(p, eco, None) > 0.0
        if p.phosphore_memoire is not None:
            n["en_feuilles"] += 1
            signe = pourpre(p, eco, None)
            if signe > 0.0:
                n["pourpres"] += 1
                n["pleins"] += signe > SIGNE_PLEIN
                n["froid"] += cause_pourpre(p) == "froid"      # sinon : terre pauvre
    return n


def _moyenne(carte) -> float:
    return fsum(x for rang in carte for x in rang) / sum(len(rang) for rang in carte)


def _terre(eco) -> dict:
    """Azote et phosphore du haut, du milieu et du fond, en part de l'équilibre du HAUT de
    cette terre (1 = sa richesse au repos) : un sable et une argile se comparent."""
    eq_n, eq_p, _ = equilibre_roche(eco.soil_type)
    milieu, fond = eco.mineraux
    return {nom: [round(_moyenne(carte) / eq, 3) for carte in (haut, milieu[i], fond[i])]
            for nom, eq, haut, i in (("azote", eq_n, eco.n.data, 0),
                                     ("phosphore", eq_p, eco.p.data, 1))}


def _tranche(depuis: int | None) -> str:
    if depuis is None:
        return JAMAIS
    return next(nom for fin, nom in TRANCHES if depuis < fin)


def _reseaux(ecos) -> dict:
    """{tranche: {parcelles, réseau: [part des parcelles prises, densité moyenne]}}, les
    tranches vides en moins. La densité est la moyenne de TOUTES les parcelles, prises ou non."""
    lus: dict = {}
    for eco in ecos:
        for r in range(eco.rows):
            for c in range(eco.cols):
                nom = _tranche(eco.coupes[r][c] if eco.coupes is not None else None)
                lus.setdefault(nom, []).append([eco.reseau_au_plot(r, c, f) for f in FICHES])
    return {tranche: {"parcelles": len(rangs), **{
                nom: [round(sum(d >= OCCUPEE for d in ds) / len(ds), 3),
                      round(fsum(ds) / len(ds), 3)]
                for nom, ds in zip(FICHES, zip(*rangs))}}
            for tranche, rangs in lus.items()}


def _ailleurs(plant, eco) -> list[float] | None:
    """Part de ses racines sous l'allée, chez la tuile voisine, dans la ceinture. None si le
    tick n'a pas encore posé ses racines (née cette semaine, repiquée à l'instant)."""
    fen = eco.sous_sol
    if fen is None or plant._racines is None or plant._racines[0][-1] != fen.jeton:
        return None
    sol, parts = fen.sous_sol, [0.0, 0.0, 0.0]
    for cellule, poids in plant._racines[1]:
        if cellule >= len(sol.lieux):
            cote = sol.hors[cellule - len(sol.lieux)]["cote"]
            parts[0 if cote is None else 2] += poids
        elif sol.lieux[cellule][0] is not eco:
            parts[1] += poids
    return [round(x, 3) for x in parts]


def _arbre(tuile: str, plant, eco) -> list:
    """Une ligne de `COLONNES["arbres"]` : où sont ses racines, et ce qui le freine.
      allee, voisine, ceinture : part de ses racines sous chacune ;
      cause    : la voix de l'info-bulle (`cause_bilan` au pont), qui ne parle que d'un arbre
                 miné ;
      limitant : ce qui a le plus bridé sa dernière semaine, vide si rien ;
      manque, part_trouvee : le minéral qui freine sa croissance, et la part qu'il en trouve ;
                 None tous les deux si sa terre lui suffit."""
    _, manque, parts, _ = plant.nutrition_sentie or (None,) * 4
    return [_cle(plant), tuile, round(plant.age_years, 1),
            *(_ailleurs(plant, eco) or (None,) * 3), voix_cause(plant), plant.limitant,
            manque, manque and round(parts["NPK".index(manque)], 3)]


def _serrer(releve: dict) -> bytes:
    """Une saison finie ne sert plus qu'au rapport : on la garde en JSON comprimé, sans rien en
    perdre (`comparer_parties` peut demander n'importe quelle année). En dictionnaires, elle
    pesait bien plus lourd et la mémoire montait d'année en année (D206 g)."""
    return zlib.compress(json.dumps(releve, separators=(",", ":")).encode())


def _desserrer(releve: bytes) -> dict:
    return json.loads(zlib.decompress(releve))


class MesuresSousSol:
    """Une partie, saison par saison. Bâtie à l'ouverture (elle retient qui était là),
    nourrie par `apres_tick`, rendue par `brut`."""

    def __init__(self, engine, monde: str):
        gs = engine.game_state
        self._posees = [p for _, p in _vivants(gs)
                        if forme_de_vie(p.plant_class) in DURABLES]
        self._conditions = {
            "graine": gs["seed"], "monde": monde, **LANCEMENT,
            "semaine_depart": gs["week"], "semaines": 0, "semaines_automate": 0,
            "posees": dict(sorted(Counter(map(_cle, self._posees)).items()))}
        self._releves: list[bytes] = []        # saisons finies, serrées (`_serrer`)
        self._ouvrir_saison()

    def _ouvrir_saison(self) -> None:
        self._semaines = 0
        self._comptes: dict[str, Counter] = {}
        self._pires: dict[str, dict] = {}      # tuile (ou `jardin`) → pire semaine
        self._eau: dict[str, list] = {}

    def apres_tick(self, engine, automate: bool) -> None:
        """Après `tick_semaine()`. `automate` : le jardinier est allumé et jouera ensuite."""
        gs = engine.game_state
        semaine = gs["week"] - 1               # `week` est déjà incrémenté
        self._conditions["semaines"] += 1
        self._conditions["semaines_automate"] += automate
        self._compter(gs)
        if est_fin_saison(wiy_de(semaine)):
            self._releves.append(_serrer(self._relever(gs)))
            debout = {id(p) for _, p in _vivants(gs)}      # les mortes ne sont plus tenues
            self._posees = [p for p in self._posees if id(p) in debout]
            self._ouvrir_saison()

    def _compter(self, gs: dict) -> None:
        self._semaines += 1
        jardin = Counter()
        for tile in gs["tiles"]:
            eco, nom = gs["eco"][tile.tile_id], tile.tile_id
            n = _signes([p for p in tile.plants if p.is_alive], eco)
            self._comptes.setdefault(nom, Counter()).update(n)
            self._noter_pire(nom, n)
            if not eco.sources:                # la mare noie ses rives, et c'est son rôle
                jardin.update(n)
            total = self._eau.setdefault(nom, [0.0] * 3)
            for i, champ in enumerate(CHAMPS_EAU):
                total[i] += _moyenne(carte_eau(eco, champ, 4))
        self._noter_pire("jardin", jardin)

    def _noter_pire(self, nom: str, n: Counter) -> None:
        """La plus forte part de plantes en peine, en une semaine ; None sans aucune plante."""
        pire = self._pires.setdefault(nom, {"soif": None, "etouffent": None})
        if n["plantes"]:
            for signe, avant in pire.items():
                pire[signe] = max(avant or 0.0, round(n[signe] / n["plantes"], 3))

    def _relever(self, gs: dict) -> dict:
        """La saison entière : ses comptes de chaque semaine, et l'état de la dernière."""
        semaine, vivants, ecos = gs["week"] - 1, _vivants(gs), gs["eco"]
        pieds = Counter(_cle(p) for _, p in vivants)
        return {
            "an": _an(semaine), "saison": saison_de(wiy_de(semaine)), "semaine": semaine,
            "semaines": self._semaines,
            "plantes": len(vivants), "especes": len(pieds),
            "premiere": min(pieds.items(), key=lambda en: (-en[1], en[0]), default=None),
            "releve": self._releve(vivants),
            "tuiles": {nom: {**n, "pire": self._pires[nom],
                             "eau": [round(x / self._semaines, 3) for x in self._eau[nom]],
                             **_terre(ecos[nom])} for nom, n in self._comptes.items()},
            "pire_hors_mare": self._pires["jardin"],
            "reseaux": _reseaux(ecos.values()),
            "arbres": [_arbre(tuile, p, ecos[tuile]) for tuile, p in vivants
                       if forme_de_vie(p.plant_class) == "arbre"]}

    def _releve(self, vivants: list[tuple]) -> dict:
        """{espèce durable: une ligne de `COLONNES["releve"]`} ; une espèce posée et disparue y
        reste, à zéro."""
        posees = {id(p) for p in self._posees}
        par_espece: dict = {cle: [] for cle in self._conditions["posees"]}
        for _, p in vivants:
            if forme_de_vie(p.plant_class) in DURABLES:
                par_espece.setdefault(_cle(p), []).append(p)
        return {cle: [len(ps), sum(p.age_years < 1.0 for p in ps),
                      sum(id(p) in posees for p in ps),
                      round(max((p.age_years for p in ps), default=0.0), 1)]
                for cle, ps in sorted(par_espece.items())}

    def brut(self, engine) -> dict:
        """`conditions`, `colonnes`, et `releves`, un par saison. La saison entamée vient en
        dernier, avec `en_cours` ; ses `semaines` disent sur combien elle porte."""
        gs = engine.game_state
        terres = {nom: {"terre": list(eco.profil), "mare": bool(eco.sources),
                        "parcelles": eco.rows * eco.cols} for nom, eco in gs["eco"].items()}
        entamee = [{**self._relever(gs), "en_cours": True}] if self._semaines else []
        return {"conditions": {**self._conditions, "tuiles": terres},
                "colonnes": COLONNES, "releves": [*map(_desserrer, self._releves), *entamee]}
