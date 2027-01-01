"""EX-7 : les deux empreintes, avec et sans l'effet qui n'agit que sous un arbre."""
from commun import bilan, json_de, juger, outil, resume
from verdict import racine_visee

OUTIL = "tools/verif/references.py"
COUPE = racine_visee() / "tools/verif/coupures/perchoir_sous_arbre.patch"


def essai():
    code, s = outil(OUTIL, attente=900)
    entier = json_de(s)
    if not entier:
        return False, resume(s)
    code2, s2 = outil(OUTIL, "--coupe", COUPE, attente=900)
    coupe = json_de(s2)
    duree = entier.get("secondes_jardin")
    ok, mesure = bilan({
        "sorties 0": code == code2 == 0,
        "quatre empreintes": all(r.get(k) for r in (entier, coupe) for k in ("deux_tuiles", "jardin")),
        "l'ancienne ne change pas": entier.get("deux_tuiles") == coupe.get("deux_tuiles"),
        "la neuve change": entier.get("jardin") != coupe.get("jardin"),
        "2 minutes au plus": isinstance(duree, (int, float)) and duree <= 120})
    return ok, f"{mesure} ; jardin planté en {duree} s [n=1]"


juger("EX-7", (42,), "full et deux tuiles", "effet du perchoir coupé", essai)
