#!/usr/bin/env python3
"""references — les deux empreintes du moteur d'un coup, sur le jeu ou sur une copie coupée (EX-7).

    python3 -B tools/verif/references.py [--coupe FICHIER.patch]

Une ligne JSON : {"deux_tuiles": empreinte, "jardin": empreinte, "secondes_jardin": n}.
  deux_tuiles  le golden, `tests/test_golden.py` ;
  jardin       un an dans le jardin planté, `tests/test_golden_jardin.py`.
Les empreintes sont calculées, pas comparées à leurs fichiers : c'est le travail des deux tests.
`--coupe` applique le patch à une copie jetable, le dépôt n'est pas touché.
Sortie 0 si les deux ont pu être calculées, 2 sinon.
"""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
from coupure import copie_coupee   # noqa: E402

RACINE = Path(__file__).resolve().parents[2]


def empreinte(module, racine):
    """Dans son propre processus : rien de la partie d'avant ne reste en mémoire."""
    r = subprocess.run([sys.executable, "-B", "-c",
                        f"from tests.{module} import compute_hash; print(compute_hash())"],
                       cwd=racine / "data/code", capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{module} a planté : {r.stderr[-600:]}")
    return r.stdout.split()[-1]


def references(racine):
    # L'une après l'autre : la durée du jardin est celle d'une partie jouée seule.
    deux_tuiles = empreinte("test_golden", racine)
    debut = time.monotonic()
    jardin = empreinte("test_golden_jardin", racine)
    return {"deux_tuiles": deux_tuiles, "jardin": jardin,
            "secondes_jardin": round(time.monotonic() - debut, 1)}


def main():
    p = argparse.ArgumentParser(description="Les deux empreintes du moteur.")
    p.add_argument("--coupe", type=Path, metavar="FICHIER.patch")
    patch = p.parse_args().coupe
    try:
        if patch is None:
            rendu = references(RACINE)
        else:
            with tempfile.TemporaryDirectory(prefix="references_") as d:
                copie, erreur = copie_coupee(patch.resolve(), RACINE, d)
                if erreur:
                    raise RuntimeError(f"le patch ne s'applique pas : {erreur}")
                rendu = references(copie)
    except (OSError, RuntimeError) as e:
        print(f"empreintes impossibles : {e}", file=sys.stderr)
        return 2
    print(json.dumps(rendu))
    return 0


if __name__ == "__main__":
    sys.exit(main())
