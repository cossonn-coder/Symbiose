#!/usr/bin/env python3
"""garde_testeur — crochet PreToolUse de l'agent `testeur` : il ne lit pas le moteur.

Déclaré dans l'en-tête de `.claude/agents/testeur.md`, donc actif pour lui seul. Reçoit
l'appel d'outil en JSON sur stdin ; sortie 2 = refus, le message part à l'agent.

Lire/écrire un fichier : liste de ce qui est permis, donc sûr. Bash : une commande est un
texte libre, on n'y cherche que les chemins et outils reconnaissables. C'est un garde-fou
contre l'inattention, pas un mur ; le contrôle `imports` relit ensuite les tests écrits.
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
PONT = r"data/code/tools/(sim_server|simserver/version)\.py"
# Dans le dépôt, le testeur ne lit que cela…
LISIBLE = re.compile(rf"^({PONT}|CLAUDE\.md|tools/verif/.*|tools/(capture_vm|perf_vm|lib_vm_godot)\.sh"
                     r"|\.claude/skills/(epic/gabarits|verifier)/.*"
                     r"|(.*/)?epic_\w+/(01_cahier_des_charges\.md|02_exigences\.md|verif(/.*)?))$")
# … et n'écrit que là.
ECRIVABLE = re.compile(r"^(.*/)?epic_\w+/verif/.+$")
# Hors du dépôt : une copie du moteur, ou les conversations des codeurs.
PAQUETS = r"(plants|world|fields|sim|bancs|tests|simserver)"
AILLEURS = re.compile(rf"/{PAQUETS}/.*\.py$|/\.claude/projects/")
BASH = [
    (re.compile(rf"(^|[\s'\"=/]){PAQUETS}(/|\s*$)|data/code/\w|data/code\s*(&&|;)"), "sources du moteur"),
    (re.compile(rf"\b(import|from)\s+({PAQUETS[1:-1]}|tools\.sim\w*)\b"), "import du moteur"),
    (re.compile(r"sprint_\w+/|00_epic\.md|00_etat\.md|\.claude/projects|\bjournal"),
     "kickoffs, états ou rapports du codeur"),
    (re.compile(r"(^|[\s;&|(])(git|rg|find)\s|\bgrep\s+(-\w*[rR]|--recursive)"),
     "git et recherche dans tout le dépôt"),
    (re.compile(r"epic_\w+/coupures"), "coupures du codeur"),
]


def refus(outil, entree):
    """La raison du refus, ou None."""
    if outil == "Bash":
        commande = re.sub(PONT, "", entree.get("command", ""))
        return next((quoi for motif, quoi in BASH if motif.search(commande)), None)
    chemin = entree.get("file_path") or entree.get("path") or "."
    absolu = (RACINE / chemin).resolve()   # résout aussi les « ../ » et les liens
    if not absolu.is_relative_to(RACINE):
        return "copie du moteur ou conversations" if AILLEURS.search(str(absolu)) else None
    regle = ECRIVABLE if outil in ("Write", "Edit") else LISIBLE
    rel = str(absolu.relative_to(RACINE))
    return None if regle.match(rel) else f"{rel} est hors de ton périmètre"


if __name__ == "__main__":
    appel = json.load(sys.stdin)
    raison = refus(appel.get("tool_name"), appel.get("tool_input", {}))
    if raison:
        print(f"Refusé au testeur : {raison}. Tu juges le jeu par son pont, pas par son "
              "code ; si une donnée manque, le verdict est « non observable ».", file=sys.stderr)
        sys.exit(2)
