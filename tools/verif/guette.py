"""guette — repérer un agent figé : son journal ne bouge plus et il n'a pas fini.

    python3 -B tools/verif/guette.py JOURNAL… [--agent ID]… [--seuil 1200] [--duree 10800]

Un agent écrit une ligne dans son journal (`.jsonl`) à chaque échange, et une commande au premier
plan dure dix minutes au plus : vingt minutes de silence ne sont donc pas un travail long.
S'arrête au premier muet (`muet : JOURNAL, N s`, sortie 1), sinon quand tous ont fini ou à la
durée maximale (`rien de figé`, sortie 0). Sortie 2 si les options sont mauvaises.

Lecture seule : cet outil n'arrête aucun agent, il prévient.
"""
import argparse
import json
import sys
import time
from pathlib import Path

PAS = 60          # secondes entre deux regards
FIN = 256 * 1024  # octets lus à la fin d'un journal, qui peut peser plusieurs mégaoctets


def trouver(agent):
    """Le journal d'un agent donné par son numéro, ou None s'il n'existe pas encore."""
    return next((Path.home() / ".claude/projects").glob(f"*/*/subagents/agent-{agent}.jsonl"), None)


def fini(journal):
    """Vrai si le dernier échange est un message de l'agent qui rend la main (`end_turn`)."""
    with journal.open("rb") as f:
        f.seek(max(0, journal.stat().st_size - FIN))
        lignes = f.read().splitlines()
    for ligne in reversed(lignes):
        try:
            d = json.loads(ligne)
        except ValueError:   # ligne en train de s'écrire, ou coupée par FIN
            return False
        # Claude Code ajoute parfois des lignes de service après le dernier échange.
        if d.get("type") in ("user", "assistant"):
            return d["type"] == "assistant" and d["message"].get("stop_reason") == "end_turn"
    return False


def silence(journal, debut):
    """Secondes depuis la dernière ligne ; depuis `debut` si le journal n'existe pas encore."""
    existe = journal is not None and journal.exists()
    return time.time() - (journal.stat().st_mtime if existe else debut)


def guetter(journaux, agents, seuil, duree):
    """Le premier muet, (nom, secondes), ou None si rien ne s'est figé."""
    debut = time.time()
    while True:
        suivis = [(j, Path(j)) for j in journaux]
        suivis += [(f"agent-{a}.jsonl", trouver(a)) for a in agents]
        en_route = [(nom, j) for nom, j in suivis if not (j and j.exists() and fini(j))]
        for nom, j in en_route:
            muet = silence(j, debut)
            if muet >= seuil:
                return nom, muet
        reste = debut + duree - time.time()
        if not en_route or reste <= 0:
            return None
        time.sleep(min(PAS, seuil / 10, reste))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("journaux", nargs="*", metavar="JOURNAL")
    p.add_argument("--agent", action="append", default=[], metavar="ID")
    p.add_argument("--seuil", type=float, default=1200, help="secondes de silence tolérées")
    p.add_argument("--duree", type=float, default=10800, help="secondes de surveillance au plus")
    a = p.parse_args()
    if not a.journaux and not a.agent:
        p.error("donner au moins un journal ou un --agent")
    if a.seuil <= 0:
        p.error("--seuil doit être positif")
    muet = guetter(a.journaux, a.agent, a.seuil, a.duree)
    if muet:
        print(f"muet : {muet[0]}, {muet[1]:.0f} s")
        return 1
    print("rien de figé")
    return 0


if __name__ == "__main__":
    sys.exit(main())
