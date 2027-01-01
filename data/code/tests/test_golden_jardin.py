"""
SYMBIOSE — tests/test_golden_jardin.py
SECONDE RÉFÉRENCE déterministe : un an dans un jardin planté.

Le golden (`test_golden.py`) joue deux tuiles presque nues : « golden inchangé » n'y dit rien
de ce qui se passe sous un arbre (D199 b). Ici, le monde `full`, celui du jeu, ouvert par le
pont comme le fait Godot, puis 52 semaines. Empreinte : le même `final_digest`, aux quatre fins
de saison. Une seule, à la fin, raterait un écart qui se referme en route.

Ce que l'empreinte ne voit pas : le journal de chaque semaine (le pont le vide avant de
répondre) et le snapshot envoyé à la vue.

Règle d'usage (`CLAUDE.md`, « Source de vérité ») : elle a le droit de bouger quand le moteur
change, à condition de dire pourquoi, et se re-fige dans le même commit. Un refactor pur ne la
bouge pas.

Lancement (depuis data/code/) :
  python3 -m tests.test_golden_jardin            # vérifie contre golden_jardin_hash.txt
  python3 -m tests.test_golden_jardin --capture  # (re)capture la référence
"""

import sys
import os
import hashlib

from tests.test_golden import SEED, final_digest
from tools.simserver.server import SimServer

HASH_FILE = os.path.join(os.path.dirname(__file__), "golden_jardin_hash.txt")
SEMAINES = 52
RELEVES = (13, 26, 39, 52)


def _demander(reponse: dict) -> None:
    if not reponse.get("ok"):
        raise RuntimeError(f"le pont refuse : {reponse.get('error')}")


def compute_hash() -> str:
    serveur = SimServer()
    _demander(serveur.cmd_init({"config": "full", "seed": SEED}))
    h = hashlib.sha256()
    for semaine in range(1, SEMAINES + 1):
        _demander(serveur.cmd_step_week({}))
        if semaine in RELEVES:
            etat = serveur.engine.game_state
            h.update(f"=== SEMAINE {semaine} ===\n".encode("utf-8"))
            h.update(final_digest(etat["tiles"], etat["eco"]).encode("utf-8"))
    return h.hexdigest()


def main():
    empreinte = compute_hash()
    if "--capture" in sys.argv:
        with open(HASH_FILE, "w") as f:
            f.write(empreinte + "\n")
        print(f"[jardin] référence capturée : {empreinte}")
        return 0
    with open(HASH_FILE) as f:
        ref = f.read().strip()
    if empreinte == ref:
        print(f"[jardin] PASS — empreinte identique : {empreinte}")
        return 0
    print(f"[jardin] FAIL — divergence !\n  attendu : {ref}\n  obtenu  : {empreinte}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
