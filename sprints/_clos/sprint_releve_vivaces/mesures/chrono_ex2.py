"""
EX-2 : le temps processeur du serveur, monde `full`, automate éteint, sans jardiner.

Depuis un `data/code/` (celui du dépôt, ou une copie du moteur d'avant) :
  python3 -B <ce fichier> <graine> <semaines> <sortie.jsonl> [sauver=<semaine>:<fichier>] [reprendre=<fichier>] [etapes=<fichier>] [delta=oui] [avec=<sortie de la partie jumelle>]
Chaque semaine passe par `cmd_step_week` et se met en JSON, comme dans le jeu. Le temps compté est celui
de tout le processus, sonde comprise, depuis son lancement : c'est ce que lit EX-2.
Une ligne écrite et vidée toutes les 52 semaines (`s` cumul depuis le lancement, `an` cette année-là,
`tick` et `pont` en ms par semaine), et une empreinte du monde servi à chaque semaine (`<sortie>.sha`).
`sauver=468:f` écrit le jardin à cette semaine ; `reprendre=f` repart de là : la dixième année seule.
`delta=oui` : la requête du vrai jeu (segments en delta) ; EX-2, lui, lit le format complet.
`avec=g` : attend chaque semaine la partie qui écrit `g` (lancée avec `avec=<celle-ci>`), pour que les deux
codes jouent la même semaine au même moment.
`etapes=f` : où passe le temps, relevé toutes les 2 ms de processeur, ms par semaine et par fonction (tout
compris, puis en propre, puis par ligne). `sem_ms` : le temps de chaque semaine, pour comparer deux codes
semaine contre semaine. Des temps ne se comparent qu'entre parties lancées EN MÊME TEMPS, chaque paire
sur le même cœur (`taskset`). L'empreinte coûte du temps processeur : elle est retirée du compte.
"""
import gc
import hashlib
import json
import os
import pickle
import signal
import sys
import time
from collections import Counter

sys.path.insert(0, os.getcwd())
from fields.light import LightField
from fields.population.spec import TrophicSpec
from tools.simserver import gc_pont
from tools.simserver.server import SimServer


class Ecrire(pickle.Pickler):
    """Les fiches des bêtes portent des fonctions, qui ne s'écrivent pas : on note leur nom."""

    def persistent_id(self, x):
        return x.name if isinstance(x, TrophicSpec) else None


class Relire(pickle.Unpickler):
    fiches = {}

    def persistent_load(self, nom):
        return self.fiches[nom]


class Etapes:
    """Relève la pile du programme à intervalle régulier de temps processeur."""
    PAS = 0.002

    def __init__(self):
        self.tout, self.propre, self.lignes = Counter(), Counter(), Counter()

    def _relever(self, _, cadre):
        vus = set()
        self.lignes[self._nom(cadre.f_code) + f":{cadre.f_lineno}"] += 1
        self.propre[self._nom(cadre.f_code)] += 1
        while cadre is not None:
            nom = self._nom(cadre.f_code)
            if nom not in vus:
                vus.add(nom)
                self.tout[nom] += 1
            cadre = cadre.f_back

    @staticmethod
    def _nom(code):
        return f"{os.path.relpath(code.co_filename)}.{code.co_qualname}"

    def marche(self, oui):
        signal.signal(signal.SIGPROF, self._relever)
        signal.setitimer(signal.ITIMER_PROF, *((self.PAS, self.PAS) if oui else (0, 0)))

    def ecrire(self, chemin, semaines, total_ms):
        n = max(1, max(self.tout.values()))
        with open(chemin, "w") as f:
            for titre, compte in (("TOUT", self.tout), ("PROPRE", self.propre), ("LIGNES", self.lignes)):
                f.write(titre + "\n")
                for nom, k in compte.most_common(160):
                    f.write(f"{total_ms * k / n / semaines:8.1f}  {nom}\n")


def main():
    graine, semaines, sortie = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    options = dict(x.split("=", 1) for x in sys.argv[4:])
    serveur = SimServer()
    assert serveur.cmd_init({"config": "full", "seed": graine})["ok"]
    if "reprendre" in options:
        Relire.fiches = {c.spec.name: c.spec for e in serveur.engine.game_state["eco"].values()
                         for c in e.populations.values() if hasattr(c, "spec")}
        with open(options["reprendre"], "rb") as f:
            serveur.engine = Relire(f).load()
        for champ in gc.get_objects():
            if isinstance(champ, LightField):
                champ._fixe = (None, None)        # mémoire d'un code à l'autre : à refaire
        gc_pont.regler_gc()
    moteur = serveur.engine
    tick, du_tick = moteur.tick_semaine, [0.0]

    def tick_chronometre():
        t0 = time.process_time()
        log = tick()
        du_tick[0] += time.process_time() - t0
        return log
    moteur.tick_semaine = tick_chronometre
    etapes = Etapes() if "etapes" in options else None
    requete = {"delta": True} if "delta" in options else {}
    autre = options.get("avec") and options["avec"] + ".sha"
    par_semaine = []
    a_part, avant, avant_tick = 0.0, time.process_time(), 0.0
    tout_ms = 0.0
    with open(sortie, "w") as f, open(sortie + ".sha", "w") as sha:
        f.write(json.dumps({"graine": graine, "init_s": round(avant, 2)}) + "\n")
        f.flush()
        for i in range(1, semaines + 1):
            if autre:                             # à côté de la partie jumelle, semaine contre semaine
                t0 = time.process_time()
                while not os.path.exists(autre) or open(autre).read().count("\n") < i - 1:
                    time.sleep(0.02)
                a_part += time.process_time() - t0
            debut = time.process_time()
            if etapes:
                etapes.marche(True)
            image = serveur.cmd_step_week(requete)
            ligne = json.dumps(image, sort_keys=True, separators=(",", ":"))
            if etapes:
                etapes.marche(False)
            t0 = time.process_time()
            tout_ms += 1000 * (t0 - debut)
            par_semaine.append(round(1000 * (t0 - debut), 1))
            image["snapshot"].pop("perf", None)
            texte = json.dumps(image, sort_keys=True, separators=(",", ":"))
            sha.write(f"{i} {hashlib.sha256(texte.encode()).hexdigest()[:16]} {len(ligne)}\n")
            sha.flush()
            if options.get("sauver", "").startswith(f"{i}:"):
                del moteur.tick_semaine
                with open(options["sauver"].split(":", 1)[1], "wb") as g:
                    Ecrire(g).dump(moteur)
                moteur.tick_semaine = tick_chronometre
            a_part += time.process_time() - t0
            if i % 52 == 0 or i == semaines:
                n = i % 52 or 52
                la = time.process_time() - a_part
                f.write(json.dumps(dict(
                    sem=i, s=round(la, 2), an=round(la - avant, 2),
                    tick=round(1000 * (du_tick[0] - avant_tick) / n),
                    pont=round(1000 * (la - avant - du_tick[0] + avant_tick) / n),
                    plantes=sum(p.is_alive for t in moteur.tiles for p in t.plants),
                    sem_ms=par_semaine)) + "\n")
                par_semaine = []
                f.flush()
                avant, avant_tick = la, du_tick[0]
    if etapes:
        etapes.ecrire(options["etapes"], semaines, tout_ms)


main()
