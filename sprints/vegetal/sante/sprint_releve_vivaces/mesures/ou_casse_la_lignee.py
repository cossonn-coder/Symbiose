"""
Où se casse la lignée des plantes de lumière ? (tronçon 08) Monde `full`, sans jardiner.

Depuis `data/code/` :
  python3 -B <ce fichier> <graine> <semaines> <sortie.jsonl> [reglage...]
Un `reglage` change une valeur en mémoire : `trefle.longevity_years=3` (trait d'une fiche) ou
`sim.releve:PORTEE_CM=300` (constante d'un module).
`sauver=7` écrit le jardin entier à la fin de l'an 7 dans `<sortie>.an7` ; `reprendre=<fichier>` repart
de là : on règle ainsi autour de la cassure sans rejouer les années d'avant.

Une ligne par année, écrite et vidée au fil de l'eau (semaine 52 du calendrier), puis une ligne `fin`.
Par espèce suivie, dans l'ordre de la vie d'une graine :
  `pieds`, `clair_pieds` (clair moyen là où ils sont), `meres` (pieds en âge de semer), `fecond` (part de
  fleurs fécondées), `semees`, `allee` (tombées hors des tuiles), `chute_clair` / `chute_plein` (perdues à la
  chute : besoin de la fiche, ou trois graines déjà là), `mulot` (mangées), `perimees`, `levees` ;
  `essais` : semaines-graines assez chaudes au printemps, `freins` : valeur moyenne de chaque facteur de
  la levée sur ces semaines, `file` : semaines-graines passées derrière une autre graine ;
  `ramets`, `morts` : [né comment, âge, ce qui le freinait, cause au journal].
`clair` : part des parcelles au-dessus de 0,35, 0,4, 0,7 et 0,8, et moyenne, monde puis par tuile.
Lecture seule. Les temps (`ms`) ne se comparent qu'avec une référence lancée en même temps.
"""
import importlib
import json
import os
import pickle
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.getcwd())
import sim.mulot as mulot
import sim.releve as releve
import sim.succession
from calendrier import wiy_de
from fields.ecofields import T_GERM_FLOOR, bell
from fields.population.spec import TrophicSpec
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE, neutre
from tools.simserver.chronique import Chronique, _cle
from tools.simserver.server import SimServer

succession = sys.modules["sim.succession"]   # `sim.succession` désigne aussi une fonction
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
LUMIERE = [k for k, c in PLANT_CATALOGUE.items() if c.clair_requis]
TEMOINS = ["menthe", "fraisier"]
SUIVIES = LUMIERE + TEMOINS
FREINS = ("lumiere", "tapis", "remue", "sol_vieux", "ph", "chaleur", "allelo", "niche")


def regler(texte):
    ou, valeur = texte.split("=")
    valeur = json.loads(valeur)
    if ":" in ou:
        module, nom = ou.split(":")
        cible = importlib.import_module(module)
    else:
        cle, nom = ou.split(".")
        cible = CAT[cle]
    assert hasattr(cible, nom), f"{ou} n'existe pas"
    setattr(cible, nom, tuple(valeur) if isinstance(valeur, list) else valeur)


class Ecrire(pickle.Pickler):
    """Les fiches des bêtes portent des fonctions, qui ne s'écrivent pas : on note leur nom."""

    def persistent_id(self, x):
        return x.name if isinstance(x, TrophicSpec) else None


class Relire(pickle.Unpickler):
    fiches = {}

    def persistent_load(self, nom):
        return self.fiches[nom]


def relire(chemin, serveur):
    """Le jardin écrit par `sauver=` : (moteur, an, espèces posées). `serveur` prête ses fiches de bêtes."""
    Relire.fiches = {c.spec.name: c.spec for e in serveur.engine.game_state["eco"].values()
                     for c in e.populations.values() if hasattr(c, "spec")}
    with open(chemin, "rb") as f:
        return Relire(f).load()


class Compte:
    """Les compteurs de l'année, remplis en se glissant devant les fonctions du moteur."""

    def __init__(self):
        self.vider()
        self._brancher()

    def vider(self):
        self.n = defaultdict(Counter)
        self.freins = defaultdict(lambda: defaultdict(float))

    def _brancher(self):
        semer, tomber, nombre = releve.semer, releve._tomber, releve.nombre_de_graines
        manger, lever = mulot.mulot_tuile, succession._lever_grains_en_attente
        import sim.engine.mortalite as mortalite

        def nombre_(mere, tile, taux, seed, week):
            n = nombre(mere, tile, taux, seed, week)
            c = self.n[_cle(mere)]
            c["meres"] += 1
            c["fecond"] += mere.fecondation
            c["semees"] += n
            return n

        def tomber_(cls, tile, eco, r, c, tirage, graine):
            k = self.n[graine.species]
            k["tombees"] += 1
            if tirage >= releve.chance_de_prendre(cls, eco, r, c):
                k["chute_clair"] += 1
            avant = len(tile.grains_en_attente.get((r, c), ()))
            tomber(cls, tile, eco, r, c, tirage, graine)
            k["posees"] += len(tile.grains_en_attente.get((r, c), ())) - avant

        def especes(tile):
            return Counter(g.species for lot in tile.grains_en_attente.values() for g in lot
                           if g.origine != "joueur")

        def manger_(tile, eco, seed, week):
            avant = especes(tile)
            rendu = manger(tile, eco, seed, week)
            for k, v in (avant - especes(tile)).items():
                self.n[k]["mulot"] += v
            return rendu

        def lever_(gs, tile, eco, week, seed, niche_mult, hash_canal):
            self._freins(tile, eco, week)
            for lot in tile.grains_en_attente.values():
                for g in lot:
                    if g.perime_a is not None and week >= g.perime_a:
                        self.n[g.species]["perimees"] += 1
            avant = especes(tile)
            log = lever(gs, tile, eco, week, seed, niche_mult=niche_mult, hash_canal=hash_canal)
            for k, v in (avant - especes(tile)).items():
                self.n[k]["sorties"] += v          # levées + périmées
            return log

        mortalite.nombre_de_graines = nombre_
        releve._tomber = tomber_
        mulot.mulot_tuile = manger_
        succession._lever_grains_en_attente = lever_

    def _freins(self, tile, eco, week):
        for (r, c), lot in tile.grains_en_attente.items():
            prets = [g for g in lot if week >= g.levee_des
                     and (g.perime_a is None or week < g.perime_a)]
            if not prets or eco.temperature_sol.at_plot(r, c) < T_GERM_FLOOR:
                continue
            for g in prets[1:]:
                self.n[g.species]["file"] += 1
            g = prets[0]
            if g.species not in SUIVIES:
                continue
            cls = CAT[g.species]
            gene = g.genes.get("germination_thermique")
            gene = neutre("germination_thermique", cls) if gene is None else gene
            tol = cls.shade_tolerance_base() * g.genes.get("tolerance_ombre", 1.0)
            f = dict(
                lumiere=min(1.0, eco.lumiere.at_plot(r, c) * tol),
                tapis=max(0.0, 1.0 - eco.couverture_sol.at_plot(r, c)),
                remue=eco.disturbance.at_plot(r, c),
                sol_vieux=max(0.0, 1.0 - 0.5 * eco.soil_memory_deep.at_plot(r, c)),
                ph=bell(eco.ph.at_plot(r, c), cls.ph_opt, cls.ph_tol),
                chaleur=bell(eco.temperature_sol.at_plot(r, c), cls.t_germ_opt - gene, cls.t_germ_tol),
                allelo=succession._f_allelo(eco.allelo_effectif(r, c, cls),
                                            cls.allelopathie_sensibilite))
            niche = 1.0
            for v in f.values():
                niche *= v
            f["niche"] = niche if niche >= 0.01 else 0.0
            self.n[g.species]["essais"] += 1
            for k, v in f.items():
                self.freins[g.species][k] += v


def clair(ecos):
    v = [x for e in ecos for ligne in (e.clair or ()) for x in ligne]
    return ([round(sum(x > s for x in v) / len(v), 3) for s in (.35, .4, .7, .8)]
            + [round(sum(v) / len(v), 3)]) if v else None


def main():
    graine, n, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    options = dict(x.split("=") for x in sys.argv[4:] if x.startswith(("sauver=", "reprendre=")))
    for texte in sys.argv[4:]:
        if texte.split("=")[0] not in options:
            regler(texte)
    compte = Compte()
    serveur = SimServer()
    assert serveur.cmd_init({"config": "full", "seed": graine})["ok"]
    if "reprendre" in options:
        serveur.engine, an, posees = relire(options["reprendre"], serveur)
    moteur, gs, chrono = serveur.engine, serveur.engine.game_state, Chronique()
    if "reprendre" not in options:
        an, posees = 0, {_cle(p) for t in gs["tiles"] for p in t.plants
                         if p.plant_class.life_cycle == "perennial"}
    suivis, morts, ramets, ms, naissances = {}, defaultdict(list), Counter(), [], Counter()
    with open(sortie, "w") as f:
        def ecrire(**d):
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            f.flush()
        ecrire(graine=graine, reglages=sys.argv[4:], posees=sorted(posees))
        for i in range(1, n + 1):
            semaine = gs["week"]
            chrono.avant_tick(moteur)
            t0 = time.process_time()
            log = list(moteur.tick_semaine())
            ms.append(1000 * (time.process_time() - t0))
            chrono.apres_tick(moteur, log)
            clones = {(m.split("Ramet")[1].split(" : ")[1].split("[")[0].strip())
                      for m in log if "🌿 Ramet" in m}
            gs["log"].clear()
            vus = {}
            for t in gs["tiles"]:
                for p in t.plants:
                    k = _cle(p)
                    if p.is_alive and k in SUIVIES:
                        if id(p) in suivis:
                            ne = suivis[id(p)][1]
                        elif i == 1:
                            ne = "posé"
                        else:
                            ne = ("ramet" if f"{p.plant_class.name} @{p.position}" in clones
                                  else "graine")
                            naissances[k, ne] += 1
                        vus[id(p)] = (p, ne, k, round(p.age_years, 1), p.limitant)
            for cle, (p, ne, k, age, lim) in suivis.items():
                if cle not in vus:
                    morts[k].append([ne, age, lim])
            suivis = vus
            if wiy_de(semaine) == 52 or i == n:
                an += 1
                vivants = [(p, gs["eco"][t.tile_id]) for t in gs["tiles"] for p in t.plants
                           if p.is_alive]
                pieds = Counter(_cle(p) for p, _ in vivants)
                detail = {}
                for k in SUIVIES:
                    c = compte.n[k]
                    lieu = [e.clair[p.position[0]][p.position[1]] for p, e in vivants
                            if _cle(p) == k and e.clair]
                    e = max(1, c["essais"])
                    detail[k] = dict(
                        pieds=pieds[k], clair_pieds=round(sum(lieu) / max(1, len(lieu)), 2),
                        meres=c["meres"], fecond=round(c["fecond"] / max(1, c["meres"]), 2),
                        semees=c["semees"], allee=c["semees"] - c["tombees"],
                        chute_clair=c["chute_clair"],
                        chute_plein=c["tombees"] - c["chute_clair"] - c["posees"],
                        mulot=c["mulot"], perimees=c["perimees"],
                        levees=c["sorties"] - c["perimees"], nes=naissances[k, "graine"],
                        ramets=naissances[k, "ramet"], essais=c["essais"], file=c["file"],
                        freins={x: round(compte.freins[k][x] / e, 3) for x in FREINS},
                        morts=morts[k])
                ecrire(an=an, sem=i, plantes=len(vivants), premiere=pieds.most_common(3),
                       posees_la=len(posees & set(pieds)), perdues=sorted(posees - set(pieds)),
                       especes=dict(pieds), jeunes=dict(Counter(
                           _cle(p) for p, _ in vivants if p.age_years < 3.0)),
                       clair=clair(gs["eco"].values()),
                       clair_tuiles={t.tile_id: clair([gs["eco"][t.tile_id]]) for t in gs["tiles"]},
                       ms=round(sum(ms) / len(ms)), detail=detail)
                compte.vider()
                morts.clear()
                naissances.clear()
                ms = []
                if str(an) == options.get("sauver"):
                    with open(f"{sortie}.an{an}", "wb") as g:
                        Ecrire(g).dump((moteur, an, posees))
        ecrire(fin=True, chronique=chrono.brut())


if __name__ == "__main__":
    main()
