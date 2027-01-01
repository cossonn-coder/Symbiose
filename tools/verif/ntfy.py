"""Prévenir Nico sur son téléphone, et lire ses réponses (ntfy, DEC-2 et DEC-19 de l'epic outils).

    python3 -B tools/verif/ntfy.py dire "message"     envoie une notification
    python3 -B tools/verif/ntfy.py ecouter            attend UNE réponse « j-… », l'affiche, s'arrête

Seuls comptent les messages qui commencent par « j- » (demande de Nico, 2027-01-01) ; les autres
sont ignorés, y compris les nôtres. `ecouter` se lance en arrière-plan : sa fin réveille la session.
Rien ne se perd entre deux écoutes : le serveur garde les messages 12 h, et on retient le dernier lu.

Le nom du canal vaut mot de passe : il est lu dans ~/.config/alertes/canal, jamais affiché,
jamais mis dans une ligne de commande (que tout programme de la machine peut lire).
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DOSSIER = Path.home() / ".config/alertes"
LU = DOSSIER / "lu.json"            # dernier message lu : son heure, et les numéros lus à cette heure
PREFIXE = re.compile(r"^\s*j\s*[-–—]\s*", re.IGNORECASE)   # le clavier du téléphone met des majuscules


def url():
    return "https://ntfy.sh/" + (DOSSIER / "canal").read_text().strip()


def dire(message):
    if re.search(r"\bj\s*[-–—]", message, re.IGNORECASE):    # secret : ne jamais le rappeler (Nico)
        sys.exit("Ne pas écrire « j- » dans une notification : c'est le signe secret des réponses.")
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
