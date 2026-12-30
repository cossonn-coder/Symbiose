"""
SYMBIOSE — tools/simserver/cycle_pont.py
Le cycle de vie d'une espèce, au snapshot (relève des vivaces ⑤, 0.6.60).

  - `plants[].cycle` = `vivace` | `annuelle` | `bisannuelle`, toujours, plantes mortes
    comprises.

📖 Pédagogie — « vivace » se dit de tout ce qui vit plusieurs années, ARBRES COMPRIS : un chêne
est une vivace qui fait du bois. Pour ne garder que les vivaces basses, on ajoute la strate
(`plants[].strate`). Rien n'est listé ici espèce par espèce : la réponse vient de `life_cycle`,
sur la fiche de chacune, donc une plante ajoutée demain a la sienne sans rien toucher au pont.
"""
from __future__ import annotations

CYCLES = {"perennial": "vivace", "annual": "annuelle", "biennial": "bisannuelle"}


def cycle_pont(cls) -> str:
    """Le cycle de l'espèce, en français."""
    return CYCLES[cls.life_cycle]
