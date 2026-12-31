#!/usr/bin/env bash
# SYMBIOSE — tools/lire_photos.sh DOSSIER
# Récupère les photos de l'écran envoyées par Nico (touche S, world/WorldView.PhotoEcran.cs) dans
# DOSSIER, puis supprime la branche `captures` : c'est le signal « lues », et le jeu efface alors
# ses copies à la photo suivante. DOSSIER est temporaire : à effacer après lecture.
set -euo pipefail
SORTIE="$(realpath -m "${1:?dossier de sortie}")"
cd "$(dirname "$0")/.."
SHA="$(git ls-remote origin refs/heads/captures | cut -f1)"
[ -n "$SHA" ] || { echo "aucune photo en attente"; exit 0; }
git fetch -q origin "$SHA"
mkdir -p "$SORTIE"
git archive "$SHA" | tar -x -C "$SORTIE"
# --force-with-lease : si une photo est arrivée entre-temps, la suppression est refusée.
git push -q --force-with-lease="refs/heads/captures:$SHA" origin :refs/heads/captures
find "$SORTIE" -name 'photo_*.png' | sort
