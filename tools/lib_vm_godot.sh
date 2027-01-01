# SYMBIOSE — tools/lib_vm_godot.sh (sprint RENDU VISIBLE T1 — factorisation)
# Amorçage COMMUN des bancs VM sans écran : tools/capture_vm.sh (PNG, Movie
# Maker) et tools/perf_vm.sh (FPS temps réel). Fichier SOURCÉ (`. lib_vm_godot.sh`),
# pas exécuté : il pose des variables et des fonctions dans le script appelant.
# Dépendances hors dépôt et réinstallation : cf. en-tête de tools/capture_vm.sh.

DEPOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GODOT="${GODOT:-$HOME/opt/godot/Godot_v4.6-stable_mono_linux_x86_64/Godot_v4.6-stable_mono_linux.x86_64}"
XROOT="${XROOT:-$HOME/opt/xvfb/root}"

# Godot + Xvfb présents ? (sortie en erreur sinon)
vm_verifier() {
  [ -x "$GODOT" ] || { echo "Godot absent : $GODOT" >&2; exit 1; }
  [ -x "$XROOT/usr/bin/Xvfb-patched" ] || { echo "Xvfb absent : $XROOT" >&2; exit 1; }
}

# Build C# (filet de compilation) — Godot lance les DLL compilées.
# Descripteur 9 fermé : le serveur de compilation survit au script et garderait le verrou (vm_verrou).
vm_build() {
  PATH="$HOME/.dotnet:$PATH" dotnet build "$DEPOT/Symbiose.csproj" -nologo -v q >/dev/null 9>&-
}

# Verrou du dossier de sortie $1 : deux bancs n'écrivent jamais dans le même. Il est posé À CÔTÉ
# du dossier (les bancs l'effacent en partant), et rendu tout seul quand le script finit, même tué.
# Si le dossier est pris : refus, ou avec $2 = attendre, on patiente jusqu'à ce qu'il soit rendu.
# Le descripteur 9 est fermé pour Xvfb et Godot : un processus oublié ne garderait pas le verrou.
vm_verrou() {
  mkdir -p "$(dirname "$1")"
  exec 9>"$1.verrou"
  flock -n 9 && return
  if [ "${2:-}" = attendre ]; then
    echo "$1 est pris par un autre banc en cours : j'attends mon tour." >&2
    flock 9
  else
    echo "$1 est pris par une autre capture en cours : en choisir un autre avec -o." >&2
    exit 1
  fi
}

# Xvfb sur un écran virtuel libre, ou sur l'écran $1 (ex. 97) s'il est donné ; tué à la sortie du
# script appelant. Pose ECRAN et XPID. Avec -displayfd, le serveur cherche lui-même un numéro libre
# et l'écrit quand il est prêt ; s'il ne l'écrit pas (écran déjà pris, panne), on sort en erreur.
# Xvfb cherche `xkbcomp` dans un chemin COMPILÉ : la copie `Xvfb-patched` pointe /tmp/xk, qu'on
# (re)crée ici (/tmp vidé au reboot).
vm_xvfb() {
  export LD_LIBRARY_PATH="$XROOT/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  mkdir -p /tmp/xk && ln -sf "$XROOT/usr/bin/xkbcomp" /tmp/xk/xkbcomp
  local numero journal
  numero="$(mktemp /tmp/xk/ecran.XXXXXX)" journal="/tmp/xk/xvfb.$$.log"
  "$XROOT/usr/bin/Xvfb-patched" ${1:+":$1"} -displayfd 8 -screen 0 1920x1080x24 -nolisten tcp \
    8>"$numero" 9>&- >"$journal" 2>&1 &
  XPID=$!
  trap 'kill $XPID 2>/dev/null || true' EXIT
  for _ in $(seq 300); do
    [ -s "$numero" ] && break
    kill -0 $XPID 2>/dev/null || break
    read -rt 0.1 <> <(:) || true
  done
  ECRAN="$(tr -d '[:space:]' <"$numero")"
  rm -f "$numero"
  [ -n "$ECRAN" ] || { echo "écran virtuel impossible à ouvrir (cf. $journal)" >&2; exit 1; }
  rm -f "$journal"
  ECRAN=":$ECRAN"
}
