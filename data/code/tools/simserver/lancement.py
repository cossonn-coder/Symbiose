"""
SYMBIOSE — tools/simserver/lancement.py
QUELLE VERSION TOURNE (sprint rapports courts ①) : le commit du dépôt et la date de
lancement du serveur, dits par `init` et par l'en-tête du résumé.

📖 `ENGINE_VERSION` ne suffit pas : c'est le numéro du PROTOCOLE, il reste le même d'un
commit à l'autre. Un rapport collé ne disait donc pas quel code l'avait produit.

Lu UNE fois, à l'import, donc au démarrage du processus : c'est le code chargé en mémoire
qui compte. Relire `.git` au moment du rapport donnerait un autre commit si un `git pull`
est passé pendant la partie.

On lit les fichiers de `.git`, sans lancer `git` : il peut manquer sur le PC, et un
sous-processus coûterait au démarrage. LIMITE : des fichiers modifiés et non commités ne se
voient pas. Hors dépôt (jeu empaqueté), on rend « inconnu », jamais une exception.
"""
from __future__ import annotations

import time
from pathlib import Path

INCONNU = "inconnu"
LONGUEUR = 8   # caractères gardés, comme dans les noms de rapports déjà rangés (1bdc3c23)


def commit_court(racine: Path) -> str:
    """Commit sur lequel `racine/.git` est posé, 8 caractères, ou « inconnu »."""
    try:
        git = racine / ".git"
        commun = git
        if git.is_file():      # copie de travail (`git worktree`) : `.git` y est un renvoi
            git = racine / git.read_text(encoding="utf-8").removeprefix("gitdir:").strip()
            commun = git / (git / "commondir").read_text(encoding="utf-8").strip()
        tete = (git / "HEAD").read_text(encoding="utf-8").strip()
        if tete.startswith("ref:"):
            tete = _lire_branche(commun, tete.removeprefix("ref:").strip())
        int(tete, 16)          # autre chose qu'un commit → ValueError → « inconnu »
        return tete[:LONGUEUR]
    except (OSError, ValueError):
        return INCONNU


def _lire_branche(commun: Path, ref: str) -> str:
    """Commit d'une branche : son fichier, sinon `packed-refs`, où git range les branches
    après un ménage (`git gc`). Absente des deux → chaîne vide."""
    fichier = commun / ref
    if fichier.is_file():
        return fichier.read_text(encoding="utf-8").strip()
    for ligne in (commun / "packed-refs").read_text(encoding="utf-8").splitlines():
        commit, _, nom = ligne.partition(" ")
        if nom == ref:
            return commit
    return ""


def _racine() -> Path:
    """Racine du dépôt : data/code/tools/simserver/ → quatre dossiers plus haut. FIXE, sans
    remonter à la recherche d'un `.git` : un jeu empaqueté rangé dans le dépôt prendrait
    sinon le commit du jour pour le sien."""
    return Path(__file__).resolve().parent.joinpath("../../../..").resolve()


LANCEMENT = {"commit": commit_court(_racine()),
             "date": time.strftime("%Y-%m-%d %H:%M")}   # heure locale du PC
