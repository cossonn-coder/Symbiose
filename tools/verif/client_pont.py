"""client_pont — piloter le jeu de dehors, par son pont JSON, comme le fait Godot.

Vérification indépendante (D196) : les tests d'un epic ne connaissent que ce que le
jeu MONTRE. Ce client n'importe donc jamais le moteur ; il lance `tools/sim_server.py`
en sous-processus et lui parle ligne à ligne (1 ligne envoyée = 1 ligne reçue).

Deux façons de s'en servir :
  - `Pont` : la conversation directe, quand un geste dépend de ce qu'on vient de voir ;
  - `jouer` + `relire` : une partie écrite d'avance, enregistrée une fois sur disque,
    puis relue par toutes les exigences qui en ont besoin.

Le dossier moteur est un paramètre : on peut viser une copie du jeu (essai à blanc).

    from client_pont import Pont, jouer, jouer_graines, relire
"""
import contextlib
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
MOTEUR = RACINE / "data" / "code"
DOSSIER_RUNS = Path(tempfile.gettempdir()) / "symbiose_verif"


class PontErreur(RuntimeError):
    """Le serveur a répondu `ok: false`, ou s'est arrêté."""


class Pont:
    """Une partie en cours. À utiliser avec `with`, pour fermer le serveur à coup sûr."""

    def __init__(self, moteur=MOTEUR):
        script = Path(moteur).resolve() / "tools" / "sim_server.py"
        if not script.is_file():
            raise PontErreur(f"pas de pont ici : {script}")
        # Le serveur écrit ses mesures de lenteur dans `perf_dumps/` du dossier COURANT :
        # un dossier jetable évite de salir le dépôt (ou la copie visée).
        self._jetable = tempfile.TemporaryDirectory(prefix="pont_")
        self._erreurs = open(Path(self._jetable.name) / "stderr.txt", "w+")
        self._serveur = subprocess.Popen(
            [sys.executable, str(script)], cwd=self._jetable.name, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self._erreurs,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def __enter__(self):
        return self

    def __exit__(self, *_):
        # Fermer stdin suffit : le serveur sort proprement sur fin de fichier.
        with contextlib.suppress(BrokenPipeError):
            self._serveur.stdin.close()
        self._serveur.wait()
        self._serveur.stdout.close()
        self._erreurs.close()
        self._jetable.cleanup()

    def envoyer(self, cmd, **champs):
        """Une commande quelconque du protocole ; rend la réponse complète."""
        ligne = ""
        with contextlib.suppress(BrokenPipeError):
            self._serveur.stdin.write(json.dumps({"cmd": cmd, **champs}) + "\n")
            self._serveur.stdin.flush()
            ligne = self._serveur.stdout.readline()
        if not ligne:
            self._erreurs.seek(0)
            raise PontErreur(f"serveur arrêté sur {cmd!r} : {self._erreurs.read()[-2000:]}")
        reponse = json.loads(ligne)
        if not reponse.get("ok"):
            raise PontErreur(f"{cmd} : {reponse.get('error')}")
        return reponse

    def init(self, monde="full", graine=42, **options):
        return self.envoyer("init", config=monde, seed=graine, **options)

    def semaine(self):
        """Avance d'une semaine et rend le snapshot."""
        return self.envoyer("step_week")["snapshot"]

    def snapshot(self):
        return self.envoyer("snapshot")["snapshot"]

    def action(self, verbe, cible, **params):
        """Un geste du joueur. ATTENTION : un refus du jeu n'est pas une erreur, il se
        lit dans `applied` (et `message`) du résultat rendu."""
        return self.envoyer("action", verb=verbe, target=cible, params=params)["result"]

    def champ(self, nom):
        """Grilles d'un champ : {tuile: {rows, cols, values}}, values ligne par ligne."""
        return self.envoyer("fields", field=nom)["tiles"]

    def champs(self):
        return self.envoyer("fields")["fields"]


def _empreinte(moteur):
    """Signature du code visé : un run enregistré avant un changement du jeu ne doit
    JAMAIS être relu après. On hache les octets, sans regarder ce qu'ils disent."""
    exclus = {"tests", "build", "dist", "perf_dumps", "__pycache__"}
    h = hashlib.sha256()
    for f in sorted(moteur.rglob("*.py")):
        rel = f.relative_to(moteur)
        if not exclus & set(rel.parts):
            h.update(str(rel).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def jouer(semaines, graine=42, monde="full", champs=(), gestes=None, moteur=MOTEUR):
    """Joue une partie écrite d'avance et rend le chemin de son enregistrement ; la même
    demande sur le même code relit le fichier existant.

    `gestes` = {semaine: [commande, …]}, joués quand cette semaine est atteinte (0 = juste
    après l'ouverture), chaque commande telle que le pont l'attend :
        {0: [{"cmd": "saisir_outil", "outil": "arrosoir"},
             {"cmd": "action", "verb": "arroser", "target": {…}, "params": {}}]}
    """
    moteur = Path(moteur).resolve()
    gestes = {int(s): list(g) for s, g in (gestes or {}).items()}
    demande = json.dumps([_empreinte(moteur), semaines, graine, monde, sorted(champs),
                          sorted(gestes.items())], sort_keys=True)
    chemin = DOSSIER_RUNS / f"{hashlib.sha256(demande.encode()).hexdigest()[:20]}.jsonl.gz"
    if chemin.exists():
        return chemin
    DOSSIER_RUNS.mkdir(exist_ok=True)
    # Écriture à côté puis renommage : un run coupé en route ne passe pas pour complet.
    fd, provisoire = tempfile.mkstemp(dir=DOSSIER_RUNS)
    os.close(fd)
    with Pont(moteur) as pont, gzip.open(provisoire, "wt", compresslevel=3) as sortie:
        monde_statique = pont.init(monde, graine)["world"]
        for s in range(semaines + 1):
            snapshot = pont.semaine() if s else None
            resultats = []
            for geste in gestes.get(s, ()):
                resultats.append(pont.envoyer(**geste).get("result"))
                snapshot = None   # le geste a changé le monde : à relire
            tour = {"semaine": s, "gestes": resultats, "snapshot": snapshot or pont.snapshot(),
                    "champs": {c: pont.champ(c) for c in champs}}
            if s == 0:
                tour["world"] = monde_statique
            sortie.write(json.dumps(tour) + "\n")
    os.replace(provisoire, chemin)
    return chemin


def jouer_graines(graines, semaines, **options):
    """Une partie par graine, en parallèle ; rend {graine: chemin}. Des fils suffisent :
    le calcul se fait dans les sous-processus."""
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as fils:
        return dict(zip(graines, fils.map(
            lambda g: jouer(semaines, graine=g, **options), graines)))


def relire(chemin):
    """Les tours d'un run, un par un (une année de `full` ne tient pas à l'aise en
    mémoire). Tour = {semaine, gestes, snapshot, champs}, + `world` au tour 0."""
    with gzip.open(chemin, "rt") as f:
        for ligne in f:
            yield json.loads(ligne)
