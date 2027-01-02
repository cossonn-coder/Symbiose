"""
SYMBIOSE — tests/test_perf_sonde.py
La sonde du rapport perf (touche C) distingue bien ce qu'elle promet de distinguer.

Lancement (depuis data/code/) : python3 -m tests.test_perf_sonde
"""
from __future__ import annotations

import gc
import json
import subprocess
import sys
import time

from sim.engine import Engine
from tools.simserver.perf import rss_mo
from tools.simserver.perf_tick import MERES, SondeTick
from tools.simserver.server import SimServer


def check(nom, ok, detail=""):
    print(f"  {'OK ' if ok else 'ÉCHEC'} {nom} {detail}")
    assert ok, nom


def _calcule_longtemps():
    fin = time.perf_counter() + 0.4
    while time.perf_counter() < fin:
        sum(range(1000))


def tick_semaine():
    """Même nom que la méthode du moteur : c'est lui que la sonde cherche dans la pile."""
    _calcule_longtemps()


def test_calcul_et_phase():
    sonde = SondeTick()
    sonde.debut()
    tick_semaine()
    m = sonde.fin()
    check("un calcul compte en CPU", m["cpu_ms"] > 300, m["cpu_ms"])
    check("échantillons relevés", m["echantillons"] >= 3, m["echantillons"])
    check("phase = la fonction appelée par tick_semaine",
          m["phases"][0][0].endswith("._calcule_longtemps"), m["phases"])


def test_phase_a_travers_les_passes():
    """Le tick délègue ses étapes par tuile à deux méthodes de passe : la phase est
    l'étape appelée par la passe, pas la passe elle-même."""
    def _passe_vivant():   # même nom que la méthode du moteur
        _calcule_longtemps()

    def tick_semaine():
        _passe_vivant()

    sonde = SondeTick()
    sonde.debut()
    tick_semaine()
    m = sonde.fin()
    check("la sonde traverse la passe",
          m["phases"][0][0].endswith("._calcule_longtemps"), m["phases"])
    check("les passes cherchées existent dans le moteur",
          all(hasattr(Engine, nom) for nom in MERES), MERES)


def test_attente_sans_calcul():
    sonde = SondeTick()
    sonde.debut()
    time.sleep(0.3)
    m = sonde.fin()
    check("dormir ne compte pas en CPU", m["cpu_ms"] < 100, m["cpu_ms"])


def test_ramasse_miettes():
    sonde = SondeTick()
    sonde.debut()
    gc.collect()
    m = sonde.fin()
    check("une collecte complète est comptée", m["gc_gen2"] >= 1 and m["gc_ms"] > 0.0, m)
    gc.collect()   # hors tick : ne doit rien ajouter à la mesure suivante
    sonde.debut()
    m = sonde.fin()
    check("une collecte hors tick n'est pas comptée", m["gc_passes"] == 0, m["gc_passes"])


def test_rapport_serveur():
    srv = SimServer()
    srv.cmd_init({"config": "full", "seed": 42})
    for _ in range(53):
        assert srv.cmd_step_week({}).get("ok")
    rep = srv.cmd_perf_report({})
    check("rapport sérialisable pour le pont", bool(json.dumps(rep)))
    # VM chargée : tous les ticks peuvent être contaminés (D147) → on prend le pire
    # des deux classements.
    pire = (rep["propres"] + rep["contamines"])[0]
    check("pire tick avec sonde et contexte",
          pire["sonde"] is not None and "meteo" in pire and "saison" in pire)
    check("état courant sans sonde", rep["current"]["sonde"] is None)
    check("un bilan après une année complète", len(rep["annees"]) == 1, rep["annees"])
    a = rep["annees"][0]
    check("bilan de l'an 1", a["an"] == 1 and a["plantes"] > 0 and a["especes"] > 0, a)
    check("pas de plots neufs la première année", a["plots_neufs_pct"] is None)


def test_rss():
    check("RSS relevé sur la VM", rss_mo() is not None)


# Un pont lancé par un processus qui a d'abord occupé 400 Mo, comme Godot lance le sien.
_GROS_PARENT = '''
import subprocess, sys
lest = bytearray(b"x") * (400 * 2**20)
del lest
sys.stdout.write(subprocess.run([sys.executable, "-B", "tools/sim_server.py"], text=True,
                                input=sys.argv[1], stdout=subprocess.PIPE).stdout)
'''


def test_pic_pas_herite():
    demandes = "".join(json.dumps(m) + "\n" for m in (
        {"cmd": "init", "config": "smoke", "seed": 42},
        {"cmd": "perf_report", "sans_chronique": True}))
    r = subprocess.run([sys.executable, "-B", "-c", _GROS_PARENT, demandes], text=True,
                       stdout=subprocess.PIPE, check=True)
    m = json.loads(r.stdout.splitlines()[-1])["memoire"]
    check("pic de mémoire à soi, pas celui du processus qui a lancé le pont (D206 d)",
          m["actuelle_mo"] - 5 < m["pic_mo"] < 200, m)   # 5 Mo : deux lectures, pas au même instant


if __name__ == "__main__":
    test_calcul_et_phase()
    test_phase_a_travers_les_passes()
    test_attente_sans_calcul()
    test_ramasse_miettes()
    test_rapport_serveur()
    test_rss()
    test_pic_pas_herite()
    print("tout vert")
