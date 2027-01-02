"""Prévenir Nico sur son téléphone, et lire ses réponses (ntfy, DEC-2 et DEC-19 de l'epic outils).

    python3 -B tools/verif/ntfy.py dire "message"     envoie une notification
    python3 -B tools/verif/ntfy.py ecouter            attend UNE réponse « j-… », l'affiche, s'arrête

Seuls comptent les messages qui commencent par « j- » (demande de Nico, 2027-01-01) ; les autres
sont ignorés, y compris les nôtres. `ecouter` se lance en arrière-plan : sa fin réveille la session.
Rien ne se perd entre deux écoutes : le serveur garde les messages 12 h, et on retient le dernier lu.

Le nom du canal vaut mot de passe : il est lu dans ~/.config/alertes/canal, jamais affiché,
jamais mis dans une ligne de commande (que tout programme de la machine peut lire).

`dire` refuse un message qui contient le signe des réponses, le nom du projet, un chemin ou une
adresse de courrier : tout passe par un serveur extérieur.
Pour un essai sans vrai envoi : ALERTES_DOSSIER remplace ~/.config/alertes, NTFY_SERVEUR
remplace https://ntfy.sh.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DOSSIER = Path(os.environ.get("ALERTES_DOSSIER") or Path.home() / ".config/alertes")
SERVEUR = (os.environ.get("NTFY_SERVEUR") or "https://ntfy.sh").rstrip("/")
RACINE = Path(__file__).resolve().parents[2]
PROJET = re.compile(re.escape(RACINE.name), re.IGNORECASE)   # le nom du dossier du dépôt
LU = DOSSIER / "lu.json"            # dernier message lu : son heure, et les numéros lus à cette heure
PREFIXE = re.compile(r"^\s*j\s*[-–—]\s*", re.IGNORECASE)   # le clavier du téléphone met des majuscules
COURRIER = re.compile(r"[\w.+-]+@[\w-]+\.\w+")
# Ce qui ne peut être qu'un chemin : ~/x, /a/b, C:\x, a/b.py, a_b/c, a/b_c. « oui/non », « /clear » passent.
CHEMIN = re.compile(r"~/|(?<![\w/])/[\w.-]+/|\b[A-Z]:\\|\w/[\w./-]*\.[a-z]|\w_\w*/\w|\w/\w*_\w")


def url():
    return f"{SERVEUR}/" + (DOSSIER / "canal").read_text().strip()


def est_un_chemin(message):
    message = re.sub(r"https?://\S+", "", message)       # un lien n'est pas un chemin
    # « docs/meta » s'écrit comme « oui/non » : c'est un chemin si le dépôt a un dossier « docs ».
    return bool(CHEMIN.search(message)) or any(
        (RACINE / debut).is_dir() for debut in re.findall(r"([\w.-]+)/", message))


def dire(message):
    if re.search(r"\bj\s*[-–—]", message, re.IGNORECASE):    # secret : ne jamais le rappeler (Nico)
        sys.exit("Ne pas écrire « j- » dans une notification : c'est le signe secret des réponses.")
    for quoi, trouve in (("le nom du projet", PROJET.search(message)),
                         ("une adresse de courrier", COURRIER.search(message)),
                         ("un chemin", est_un_chemin(message))):
        if trouve:
            sys.exit(f"Notification refusée : elle contient {quoi}.")
    with urllib.request.urlopen(urllib.request.Request(url(), message.encode()), timeout=20):
        print("envoyé")


def ecouter():
    if LU.exists():
        lu = json.loads(LU.read_text())
    else:                                            # première écoute : ne pas relire les essais passés
        lu = {"heure": int(time.time()), "ids": []}
        LU.write_text(json.dumps(lu))
    while True:
        try:
            # Le serveur envoie un signe de vie toutes les 45 s : 120 s de silence = liaison morte.
            with urllib.request.urlopen(f"{url()}/json?since={lu['heure']}", timeout=120) as flux:
                for ligne in flux:
                    m = json.loads(ligne)
                    if m.get("event") != "message" or m["id"] in lu["ids"]:
                        continue
                    meme = lu["ids"] if m["time"] == lu["heure"] else []
                    lu = {"heure": m["time"], "ids": meme + [m["id"]]}
                    LU.write_text(json.dumps(lu))
                    texte = m.get("message", "")
                    if PREFIXE.match(texte):
                        print(time.strftime("%Y-%m-%d %H:%M", time.localtime(m["time"])),
                              PREFIXE.sub("", texte))
                        return
        except (OSError, ValueError) as e:           # coupure : on se rebranche, rien n'est perdu
            if isinstance(e, urllib.error.HTTPError) and e.code != 429 and e.code < 500:
                sys.exit(f"ntfy refuse : erreur {e.code}")
        time.sleep(15)


if __name__ == "__main__":
    if sys.argv[1:2] == ["dire"] and len(sys.argv) == 3:
        dire(sys.argv[2])
    elif sys.argv[1:] == ["ecouter"]:
        ecouter()
    else:
        sys.exit(__doc__)
