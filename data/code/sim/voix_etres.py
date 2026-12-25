"""
SYMBIOSE — sim/voix_etres.py
LES ÊTRES PARLENT sous vision (sprint « le sol qui respire » ⑥, D111 §4) : 1 à 3
phrases à la 1ʳᵉ personne, GÉNÉRÉES depuis les vrais besoins mesurés au moteur.

📖 Pédagogie — deux étages, comme un diagnostic :
  1. `besoins_*` MESURE : chaque thème reçoit une intensité ∈ [0,1] lue sur l'état
     persistant (mémoires de sécheresse/ombre/asphyxie de la plante, facteur de
     nutrition N/P/K de sa croissance (D120 ③) et pH sous ses racines,
     allélopathie effective, racines voisines, rongeur/parasite, ravageurs, vent local ; pour une bête : excès de population sur ce que le lieu
     porte, abri, prédateurs, humidité).
     Un thème n'est dit que s'il dépasse SEUIL_DIRE — la voix ne ment jamais.
     Les seuils de PAROLE sont plus bas que ceux de DÉGÂT de la sémiologie : un être
     sent un manque avant d'en porter le signe sur ses feuilles.
  2. `phrases_*` PARLE : les MAX_PHRASES besoins les plus forts, chacun rendu par une
     variante du corpus (`voix_etres_corpus`) choisie par hash (graine, semaine, être,
     thème) → même être, même semaine = mêmes mots ; zéro RNG.
Aucun besoin → une phrase de bien-être.

LECTURE PURE (n'écrit rien), hors tick → golden NEUTRE.
"""
from __future__ import annotations

from fields.noise import _hash_noise, stable_str_hash
from fields.ecofields.allelopathie import allelopathie_sentie
from fields.ecofields.constants import ALLELO_GERM_K
from fields.population import build_pollinator_registry, est_peinte
from fields.sous_sol import racines_de, relever
from sim import semiologie as S
from sim.effects.perturbations import seuil_ombre
from sim.nutrition_plante import nutrition_plante, NUTRITION_PLANCHER
from sim.voix_etres_corpus import (PLANTE, BETE, CHAMPIGNON, NUTRIMENTS, FAMILLES_FR,
                                   NOMS_BETES, BETES_HYGROPHILES)

SEUIL_DIRE = 0.25        # intensité minimale d'un besoin pour qu'il soit dit
MAX_PHRASES = 3
# Faim plante (D120 ③) : intensité = escompte de croissance `1 − facteur_nutrition`,
# pleine au plancher (1 − PLANCHER = 0,6) → dite (≥ SEUIL_DIRE) dès que la carence
# retire ≥ 15 % à la cible de croissance : ce que la plante dit, elle le SUBIT.
FAIM_PLEINE = 1.0 - NUTRITION_PLANCHER
# Faim bête (D120 ③) : part du déclin de la population que le lieu explique
# (`PopulationField.faim`) ; dite dès que le lieu explique une cible ≥ 10 % sous la population (déclin ≥ ~4,5 %/sem.).
FAIM_BETE_APPARITION, FAIM_BETE_PLEINE = 0.0, 0.4
_ramp = S._ramp          # même rampe bornée que la sémiologie (DRY)

# Préférences florales des pollinisateurs (donnée du registre, lue une fois).
_GOUTS = {ps.name: ps.attractivite for ps in build_pollinator_registry()}


# ─────────────────────────────── plantes ──────────────────────────────────────
def racines_voisines(jardin) -> dict:
    """Cellule du sous-sol → [(plante, densité)] dont les racines y vont. `jardin` =
    `fields.sous_sol.jardin_du_monde(…)`, ou une seule tuile `[(eco, plantes)]`."""
    return relever(jardin, lambda plante: plante)


def contexte_tuile(tile, par_cellule: dict | None = None) -> dict:
    """Voisinage d'une tuile calculé UNE fois (mémoïsation, jamais de recalcul par
    plante) : vivantes + hauteurs, et `racines_voisines` du jardin entier, partagées
    entre tuiles par l'appelant (None → la tuile seule, au premier besoin)."""
    return {"hauteurs": [(p, p.current_height) for p in tile.plants if p.is_alive],
            "par_cellule": par_cellule}


def _ombreur(plant, ctx) -> str | None:
    """Le plus haut voisin vivant, plus haut que la plante, dont la couronne la couvre."""
    h, best = plant.current_height, None
    for o, ho in ctx["hauteurs"]:
        if (o is not plant and ho > h
                and (o.x_cm - plant.x_cm) ** 2 + (o.y_cm - plant.y_cm) ** 2 <= o.canopy_radius ** 2):
            h, best = ho, o
    return best.name if best else None


def _concurrents(plant, eco, par_cellule) -> list:
    """Plantes vivantes (distinctes, ordre stable) dont les racines partagent une cellule,
    de l'autre côté de l'allée comprises."""
    vus, out = {id(plant)}, []
    for cellule, _ in racines_de(plant, eco):
        for o, _ in par_cellule.get(cellule, ()):
            if id(o) not in vus:
                vus.add(id(o))
                out.append(o)
    return out


def besoins_plante(plant, tile, eco, saison, ctx: dict | None = None) -> list[tuple]:
    """[(intensité, thème, champs)] des besoins d'une plante vivante (non triés).
    `ctx` = `contexte_tuile(tile)` partagé par un balayage (overdose) ; None → calculé."""
    ctx = ctx or contexte_tuile(tile)
    if ctx["par_cellule"] is None:
        ctx["par_cellule"] = racines_voisines([(eco, tile.plants)])
    cls = plant.plant_class
    out = [(_ramp(plant.drought_memory, 0.2, 0.8), "soif", {}),
           (_ramp(plant.asphyxie_memory, 0.2, 0.8), "noyade", {}),
           (S.ravageurs(plant, eco, saison), "ravageurs", {})]
    ombre = _ramp(plant.shade_memory, 0.2, 0.8)
    if ombre >= SEUIL_DIRE:
        # Relève ligneuse (D130) : un ligneux ombragé SOUS son `seuil_ombre` ne souffre
        # pas encore — il attend une trouée (banque de semis). Au-delà, il souffre :
        # `ombre` comme avant. Une herbacée n'attend pas : toujours `ombre`.
        theme = ("attente" if plant.plant_class.ligneux
                 and plant.shade_memory <= seuil_ombre(plant) else "ombre")
        voisin = _ombreur(plant, ctx)
        out.append((ombre, theme, {"voisin": voisin}) if voisin
                   else (ombre, theme + "_anonyme", {}))
    # Sol : UNE source de vérité avec la croissance (D120 ③) — le facteur de nutrition
    # qui escompte vraiment sa cible (Liebig relatif à la roche, poids du stade, sans N
    # pour une carnivore, P mycorhizé) et le nutriment limitant de ce même calcul.
    facteur, limitant, *_ = nutrition_plante(plant, eco)
    if limitant is not None:
        out.append((_ramp(1.0 - facteur, 0.0, FAIM_PLEINE), "faim",
                    {"nutriment": NUTRIMENTS[limitant.lower()]}))
    ph = S.ph_racines(plant, eco)
    ecart = _ramp(abs(ph - cls.ph_opt) / cls.ph_tol, 0.6, 1.0)
    out.append((max(ecart, S.chlorose(plant, eco, saison)), "ph",
                {"sens": "acide" if ph < cls.ph_opt else "calcaire"}))
    allelo = allelopathie_sentie(plant, eco)
    sens = cls.allelopathie_sensibilite * allelo / (allelo + ALLELO_GERM_K) if allelo > 0 else 0.0
    out.append((_ramp(sens, 0.15, 0.6), "allelopathie", {}))
    rivaux = _concurrents(plant, eco, ctx["par_cellule"])
    if rivaux:
        fort = max(rivaux, key=lambda o: (o.root_radius, o.name))
        out.append((_ramp(len(rivaux), 2, 6), "concurrence", {"voisin": fort.name}))
    rong = S.rongeur_racinaire(plant, eco, saison)
    out.append((rong, "campagnol", {}) if rong > 0
               else (_ramp(max(plant.root_herbivory_memory, plant.pourriture_memory),
                           0.2, 0.8), "parasite", {}))
    if eco.vent is not None:
        out.append((_ramp(eco.vent.at_plot(*plant.plot_foyer), 0.9, 1.5), "vent", {}))
    return out


# ──────────────────────────────── bêtes ───────────────────────────────────────
def _nom(cle: str) -> str:
    return NOMS_BETES.get(cle, cle)


def _peinte(nom: str, tile, eco, cache: dict | None) -> bool:
    """Dit = peint (MARE VIVANTE ①) : une bête n'est NOMMÉE que si l'écran la montre
    sur la tuile (`perception.est_peinte`, seule source). Mémoïsé dans `cache`."""
    key = (tile.tile_id, "peinte", nom)
    if cache is not None and key in cache:
        return cache[key]
    vu = est_peinte(eco.populations[nom])
    if cache is not None:
        cache[key] = vu
    return vu


def besoins_bete(cle: str, tile, eco, r: int, c: int, cache: dict | None = None) -> list[tuple]:
    """[(intensité, thème, champs)] d'une bête au plot (r, c). `cache` (optionnel)
    mémoïse la grille d'habitat par (tuile, espèce) le temps d'un snapshot.
    Proies et prédateurs ne comptent que s'ils sont PEINTS sur la tuile : une faim
    sans proie visible se dit sans nom (« faim »), un prédateur invisible ne rôde pas."""
    field = (eco.populations or {}).get(cle)
    if field is None:
        return []
    spec = field.spec
    out = []
    faim = _ramp(field.faim(r, c), FAIM_BETE_APPARITION, FAIM_BETE_PLEINE)
    proies = sorted(n for n, f in eco.populations.items()
                    if cle in f.spec.predators and _peinte(n, tile, eco, cache))
    if cle in _GOUTS:
        fam = max(sorted(_GOUTS[cle]), key=lambda f: _GOUTS[cle][f])
        out.append((faim, "faim_fleurs", {"famille": FAMILLES_FR.get(fam, fam)}))
    elif proies:
        proie = max(proies, key=lambda n: eco.populations[n].at_plot(r, c))
        out.append((faim, "faim_proies", {"proie": _nom(proie)}))
    else:
        out.append((faim, "faim", {}))
    key = (tile.tile_id, cle)
    if cache is not None and key in cache:
        hab = cache[key]
    else:
        hab = spec.habitat_fn(eco, tile, tile.plants)
        if cache is not None:
            cache[key] = hab
    out.append((_ramp(1.0 - hab[r][c], 0.7, 1.0), "abri", {}))
    preds = [(eco.populations[n].at_plot(r, c), n) for n in spec.predators
             if n in eco.populations and _peinte(n, tile, eco, cache)]
    if preds:
        _, pred = max(preds)
        out.append((_ramp(sum(d for d, _ in preds), 0.2, 0.8), "predation",
                    {"predateur": _nom(pred)}))
    if cle in BETES_HYGROPHILES:
        out.append((_ramp(0.8 - eco.humidite.at_plot(r, c), 0.0, 0.6), "sec", {}))
    return out


# ─────────────────────────────── parole ───────────────────────────────────────
def _variante(variantes: tuple, seed: int, week: int, ident: str, theme: str) -> str:
    u = _hash_noise(seed ^ stable_str_hash(ident), week, stable_str_hash(theme) & 0xFFFF, 0)
    return variantes[min(int(u * len(variantes)), len(variantes) - 1)]


def _parler(corpus: dict, besoins: list, seed: int, week: int, ident: str) -> list[str]:
    dits = sorted((b for b in besoins if b[0] >= SEUIL_DIRE),
                  key=lambda b: (-b[0], b[1]))[:MAX_PHRASES]
    if not dits:
        dits = [(1.0, "bien", {})]
    return [_majuscule(_variante(corpus[t], seed, week, ident, t).format(**champs))
            for _, t, champs in dits]


def _majuscule(phrase: str) -> str:
    """Les noms insérés sont en minuscule (« le moustique ») pour vivre en milieu
    de phrase ; seule la tête de phrase prend la capitale."""
    return phrase[:1].upper() + phrase[1:]


def phrases_plante(plant, tile, eco, saison: str, seed: int, week: int,
                   ctx: dict | None = None) -> list[str]:
    ident = f"{tile.tile_id}|{plant.x_cm:.1f}|{plant.y_cm:.1f}"
    return _parler(PLANTE, besoins_plante(plant, tile, eco, saison, ctx), seed, week, ident)


def phrases_bete(cle: str, tile, eco, r: int, c: int, seed: int, week: int,
                 cache: dict | None = None) -> list[str]:
    ident = f"{tile.tile_id}|{cle}|{r}|{c}"
    return _parler(BETE, besoins_bete(cle, tile, eco, r, c, cache), seed, week, ident)


def phrases_champignon(role: str, tile, r: int, c: int, seed: int, week: int) -> list[str]:
    """Un champignon dit ce que fait son réseau (`sim/champignon_role`, b/r/h/p)."""
    variantes = CHAMPIGNON.get(role, CHAMPIGNON["h"])
    return [_variante(variantes, seed, week, f"{tile.tile_id}|champi|{r}|{c}", role)]
