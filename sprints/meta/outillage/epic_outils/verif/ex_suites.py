"""EX-6 : toutes les suites, par l'outil unique. Une muette compte comme une rouge."""
import re

from commun import juger, outil, resume


def essai():
    code, s = outil("tools/verif/suites.py", attente=7200)
    m = re.search(r"Bilan : (\d+) vertes?, (\d+) rouges?, (\d+) muettes?, (\d+) écartées?", s)
    if not m:
        return False, resume(s)
    vertes, rouges, muettes, _ = map(int, m.groups())
    noms = [li.strip()[:80] for li in s.splitlines()
            if re.search(r"\b(rouge|muette|écartée)\b", li)]
    return (code == 0 and vertes > 0 and rouges == muettes == 0,
            f"{m[0]} ; sortie {code}" + (f" ; {resume(chr(10).join(noms), 400)}" if noms else ""))


juger("EX-6", (42,), "ceux des suites", "aucune", essai)
