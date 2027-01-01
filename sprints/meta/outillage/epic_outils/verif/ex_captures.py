"""EX-8, EX-9, EX-32 : la capture d'images. Le seul fichier qui en lance : elles ne se gênent
que si le test le veut."""
import os
import re
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from commun import bilan, environnement, juger
from verdict import racine_visee

SCRIPT = "tools/capture_vm.sh"
IMAGES = 8


def lancer(dossier, *options, n=IMAGES, **env):
    with open(f"{dossier}.txt", "w") as journal:
        return subprocess.Popen(["bash", SCRIPT, "--no-build", "-o", str(dossier), "-n", str(n),
                                 *options], cwd=racine_visee(), stdout=journal,
                                stderr=subprocess.STDOUT, env=environnement(**env),
                                start_new_session=True)


def finir(p, attente=300):
    try:
        return p.wait(attente)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGTERM)
        p.wait()
        return "trop long"


def sortie(dossier):
    return Path(f"{dossier}.txt").read_text(errors="replace")


def images(dossier):
    return len(list(Path(dossier).glob("frame*.png")))


def ex8(d):
    # Deux captures égales finissent ensemble et cachent la faute (ligne de base) : on joue aussi
    # une paire où la seconde, plus longue et partie une seconde après, tourne encore quand la
    # première s'arrête.
    rendus = []
    for longue in (IMAGES, 5 * IMAGES):
        dossiers, voulues = (d / f"a{longue}", d / f"b{longue}"), [IMAGES, longue]
        courte = lancer(dossiers[0])
        time.sleep(longue != IMAGES)
        codes = [finir(p) for p in (courte, lancer(dossiers[1], n=longue))]
        rendus.append(([images(x) for x in dossiers], voulues, codes))
    return (all(n == voulues and codes == [0, 0] for n, voulues, codes in rendus),
            " ; ".join(f"images {n} sur {v}, sorties {c} [n=1]" for n, v, c in rendus))


def ex9(d):
    # Assez d'images pour que l'écran soit coupé en route, pas après la fin.
    dossier, n = d / "coupee", 60
    p = lancer(dossier, n=n)
    limite, ecran = time.time() + 120, None
    while time.time() < limite and p.poll() is None:
        ecran = ecran or re.search(r"\[capture\] écran\s*:\d+, processus (\d+)", sortie(dossier))
        if ecran and images(dossier):
            break
        time.sleep(0.1)
    if not ecran:
        code = finir(p)
        return False, (f"la capture ne dit pas quel est son écran, rien à couper ; "
                       f"sortie {code}, {images(dossier)} images sur {n}")
    pid = int(ecran[1])
    nom = Path(f"/proc/{pid}/comm")
    if not nom.exists() or "Xvfb" not in nom.read_text():
        finir(p)
        return False, f"le processus annoncé ({pid}) n'est pas un écran virtuel en marche"
    os.kill(pid, signal.SIGKILL)
    code = finir(p)
    m = re.search(r"image\(s\) manquante\(s\) : (\d+)", sortie(dossier))
    reste = images(dossier)
    ok, mesure = bilan({"sortie différente de 0": code not in (0, "trop long"),
                        "nombre d'images manquantes écrit": bool(m),
                        "et juste": bool(m) and 0 < int(m[1]) and abs(int(m[1]) - (n - reste)) <= 1})
    return ok, f"{mesure} ; sortie {code}, {reste} images sur {n}, annonce {m and m[1]}"


def ex32(d):
    cache = d / "cache"
    cache.mkdir()

    def capture(nom, *options):
        code = finir(lancer(d / nom, *options, CAPTURE_CACHE=str(cache)))
        journal = d / nom / "godot.log"
        texte = journal.read_text(errors="replace") if journal.exists() else ""
        m = re.search(r"prises de texture : (\d+)", texte)
        return code, m and int(m[1]), "shader changé" in sortie(d / nom)

    avec, sans = capture("avec", "--seize"), capture("sans")
    memoire = cache / "shaders.sha256"
    existait = memoire.is_file()
    memoire.write_text("autre chose\n")
    change = capture("change")
    memoire.write_text("autre chose\n")
    change_avec = capture("change_avec", "--seize")
    ok, mesure = bilan({
        "16 prises avec l'option": avec[:2] == (0, 16),
        "32 sans": sans[:2] == (0, 32),
        "la mémoire des shaders existe": existait,
        "aucun rappel quand rien n'a changé": not sans[2],
        "un rappel après un changement, sans l'option": change[2],
        "aucun avec l'option": change_avec[0] == 0 and not change_avec[2]})
    return ok, f"{mesure} ; avec l'option {avec[:2]}, sans {sans[:2]} (sortie, prises)"


with tempfile.TemporaryDirectory() as tmp:
    for ex, essai, forces in (("EX-8", ex8, "aucune"), ("EX-9", ex9, "écran virtuel coupé en route"),
                              ("EX-32", ex32, "mémoire des shaders réécrite")):
        juger(ex, (42,), "smoke", forces, lambda: essai(Path(tmp)))
