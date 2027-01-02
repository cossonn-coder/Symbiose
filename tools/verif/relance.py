"""relance — après un redémarrage de la machine, rouvrir la session qui mène l'epic en cours (DEC-26).

    python3 -B tools/verif/relance.py [--racine DÉPÔT] [--essai]

Lancé une fois par démarrage (`relance_epic.service`). Il y a de quoi repartir si un epic est à
l'étape 3, ses deux accords datés, et si `suivant.py` rend un sprint. Alors UNE session s'ouvre,
même pour plusieurs epics : `/direction` choisit. Trois relances par jour au plus : au-delà, c'est
sans doute le travail relancé qui fait tomber la machine. Nico reçoit un message à chaque relance
et à chaque refus pour cette raison ; rien quand il n'y a rien à faire.

Une ligne JSON : {"relance": vrai ou faux, "epics": [noms], "raison": texte, "message": texte ou null}.
Sortie 0, ou 2 si le compteur est illisible ou si la session ne s'ouvre pas.

Compteur : ~/.local/state/relance_epic.json, ou RELANCE_ETAT. `--essai` ne regarde que les epics
et le compteur : ni tmux, ni réseau, ni envoi. Il n'écrit le compteur que si RELANCE_ETAT est donné.
"""
import argparse
import contextlib
import json
import os
import re
import socket
import subprocess
import sys
import time
from datetime import date
from http.client import HTTPException
from pathlib import Path
from urllib.parse import urlsplit

import ntfy
from exigences import lire_sprints
from suivant import choisir, controler

ETAT = Path(os.environ.get("RELANCE_ETAT") or Path.home() / ".local/state/relance_epic.json")
PAR_JOUR = 3
SESSION = "direction"
ATTENTE_RESEAU = 120   # secondes


def accorde(texte, quoi):
    """L'accord `quoi` est-il daté ? « cadre le 2026-01-05 » ou « cadre : **oui, le 2027-01-01** (…) ».
    Le mot ouvre son morceau, entre deux « ; » : on ne lit pas « conception » dans une citation du
    cadre. « en attente depuis le <date> » n'est pas un accord."""
    ligne = re.search(r"^\*\*Accords de Nico\*\* :(.*)$", texte, re.M)
    return bool(ligne) and any(
        re.match(rf"\W*{quoi}\b((?!attente|\bpas\b|\bnon\b).)*?\d{{4}}-\d\d-\d\d", morceau)
        for morceau in ligne[1].split(";"))


def a_reprendre(epic):
    """Cet epic se déroule-t-il, avec un sprint à mener sans Nico ?"""
    texte = (epic / "00_epic.md").read_text("utf-8")
    if not re.search(r"^\*\*Étape\*\* : 3\b", texte, re.M):
        return False
    if not (accorde(texte, "cadre") and accorde(texte, "conception")):
        return False
    try:
        sprints = lire_sprints(epic)
        controler(sprints)
    except ValueError as e:   # tableau illisible : cet epic-là ne repart pas, les autres si
        print(f"{epic.name} : {e}", file=sys.stderr)
        return False
    return choisir(sprints)["action"] == "lancer"


def epics_a_reprendre(racine):
    fichiers = sorted((racine / "sprints").rglob("epic_*/00_epic.md"))
    return [f.parent.name for f in fichiers
            if "_clos" not in f.relative_to(racine).parts and a_reprendre(f.parent)]


def relances_du_jour():
    etat = json.loads((ETAT.read_text() if ETAT.exists() else "") or "{}")
    return etat["relances"] if etat.get("jour") == str(date.today()) else 0


def compter(n):
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    neuf = ETAT.with_name(ETAT.name + ".neuf")   # une coupure en pleine écriture garde l'ancien
    neuf.write_text(json.dumps({"jour": str(date.today()), "relances": n}))
    neuf.replace(ETAT)


def session_ouverte():
    return subprocess.run(["tmux", "has-session", "-t", f"={SESSION}"],   # « = » : ce nom exact
                          capture_output=True).returncode == 0


def attendre_reseau():
    """Rend la main dès que le serveur des messages répond, ou après deux minutes : on part quand même."""
    adresse = urlsplit(ntfy.SERVEUR)
    port = adresse.port or (443 if adresse.scheme == "https" else 80)
    fin = time.monotonic() + ATTENTE_RESEAU
    while time.monotonic() < fin:
        try:
            socket.create_connection((adresse.hostname, port), timeout=5).close()
            return
        except OSError:
            time.sleep(3)


def ouvrir_session(racine):
    """Ouvre la session ; vrai si elle vit encore cinq secondes après (`claude` introuvable la ferme)."""
    # Aucune option de droits : ceux des réglages de Claude Code, comme aujourd'hui (Nico, 2027-01-01).
    subprocess.run(["tmux", "new-session", "-d", "-s", SESSION, "-c", str(racine),
                    "claude", "/direction"])
    time.sleep(5)
    return session_ouverte()


def prevenir(message):
    try:
        with contextlib.redirect_stdout(sys.stderr):   # `dire` écrit « envoyé » : ici, une ligne JSON seule
            ntfy.dire(message)
    except (SystemExit, OSError, ValueError, HTTPException) as e:
        # Le texte d'une erreur d'adresse contiendrait le nom du canal : son type seulement.
        print(f"message non envoyé : {type(e).__name__}", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--racine", type=Path, default=ntfy.RACINE)
    p.add_argument("--essai", action="store_true")
    a = p.parse_args()
    racine = a.racine.resolve()

    def rendre(relance, raison, message=None):
        print(json.dumps({"relance": relance, "epics": epics, "raison": raison, "message": message},
                         ensure_ascii=False))

    epics = epics_a_reprendre(racine)
    if not epics:
        rendre(False, "aucun epic à reprendre sans Nico")
        return 0
    if not a.essai and session_ouverte():
        rendre(False, f"une session « {SESSION} » existe déjà")
        return 0
    try:
        n = relances_du_jour() + 1
    except (ValueError, KeyError, TypeError, AttributeError):
        print(f"compteur illisible, rien lancé : {ETAT}", file=sys.stderr)
        return 2

    relance = n <= PAR_JOUR
    if relance:
        raison = f"relance {n} sur {PAR_JOUR} aujourd'hui"
        message = (f"L'ordinateur a redémarré. Je reprends le travail en cours, {raison}. Si rien ne "
                   f"bouge, regarde la session « {SESSION} » : elle attend peut-être une connexion "
                   "à ton compte ou une confirmation.")
        if not a.essai or "RELANCE_ETAT" in os.environ:
            compter(n)   # avant de lancer : si la machine retombe aussitôt, l'essai compte
    else:
        raison = f"déjà {PAR_JOUR} relances aujourd'hui"
        message = (f"L'ordinateur a encore redémarré, {raison} : je ne reprends pas seul. "
                   "Le travail attend que tu rouvres une session.")

    if not a.essai:
        attendre_reseau()
        if relance and not ouvrir_session(racine):
            relance, raison = False, "la session ne s'est pas ouverte"
            message = "L'ordinateur a redémarré, mais je n'ai pas pu reprendre le travail seul."
        prevenir(message)
    rendre(relance, raison, message)
    return 0 if relance or n > PAR_JOUR else 2


if __name__ == "__main__":
    sys.exit(main())
