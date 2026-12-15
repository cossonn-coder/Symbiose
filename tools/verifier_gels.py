#!/usr/bin/env python3
"""SYMBIOSE — tools/verifier_gels.py (sprint RAPPORT DES GELS ④, D154 D6)

Relit le rapport C produit par le BANC DES GELS SIMULÉS (world/WorldView.BancGels.cs, lancé
par `tools/capture_vm.sh -b smoke --gels`) et VÉRIFIE que chaque gel injecté est attribué à la
bonne case. Chaque gel est provoqué à un palier distinct ; la « pire fenêtre » du palier porte
sa ventilation du reste (ms par image) :

  ×4  appel synchrone au pont pendant un step en vol → « attente pont » nette, surtout du verrou ;
  ×8  OS.DelayMsec(60) dans notre _Process           → « inexpliqué », PAS « attente pont » ;
  ×16 focus perdu (simulé) + image géante de 1,5 s    → ligne « hors jeu » ≥ 1 fenêtre, et
                                                       l'image géante ABSENTE de la pire fenêtre.
En prime : le tick client ventilé ne doit plus avoir de « transport » franchement négatif
(appariement moteur ↔ pipe corrigé au ④).

Seuils LARGES [non calibrés, VM llvmpipe ~100-250 ms/image] : on vérifie une attribution, pas
une valeur. Usage : python3 tools/verifier_gels.py RAPPORT.txt   (code de sortie 0 = tout bon)

📖 Pédagogie : c'est l'oracle d'un test d'injection de fautes — le banc provoque, ce script juge.
Lecture texte seule (regex) : le rapport est fait pour être lu par un humain ; si son format
change, ce script échoue BRUYAMMENT (« introuvable ») au lieu de valider à tort.
"""
import re
import sys

GEL_HORS_PONT_MS = 60      # = GelHorsPontMs (BancGels.cs)
NUM = r"(-?[\d.]+)"


def pire_fenetre(texte: str, palier: str) -> dict:
    """Ventilation de la pire fenêtre du palier `palier` (ex. « 4 ») : ms/image."""
    bloc = re.search(rf"^  ×{re.escape(palier)} :.*?^\s+pire fenêtre : (.*?)$", texte, re.M | re.S)
    if not bloc:
        raise SystemExit(f"ÉCHEC : pire fenêtre ×{palier} introuvable dans le rapport")
    ligne = bloc.group(1)
    m = re.search(rf"image {NUM} ms.*attente pont {NUM} \(verrou {NUM}\) · hors _Process {NUM}"
                  rf".*?inexpliqué {NUM} ms/image", ligne)
    if not m:
        raise SystemExit(f"ÉCHEC : ventilation du reste illisible à ×{palier} : {ligne[:200]}")
    cles = ("image", "pont", "verrou", "hors", "inexplique")
    return dict(zip(cles, map(float, m.groups())))


def main(chemin: str) -> int:
    texte = open(chemin, encoding="utf-8").read()
    verdicts = []

    def juger(nom: str, ok: bool, detail: str) -> None:
        verdicts.append(ok)
        print(f"{'OK   ' if ok else 'ÉCHEC'} {nom} : {detail}")

    p4 = pire_fenetre(texte, "4")
    juger("×4 attente pont", p4["pont"] >= 5 and p4["verrou"] >= 0.5 * p4["pont"],
          f"attente pont {p4['pont']} (verrou {p4['verrou']}) ms/image [VM, n=1 ; seuil ≥ 5, verrou ≥ 50 %]")

    p8 = pire_fenetre(texte, "8")
    juger("×8 attente hors pont",
          p8["inexplique"] >= 0.6 * GEL_HORS_PONT_MS and p8["pont"] < 5,
          f"inexpliqué {p8['inexplique']} · attente pont {p8['pont']} ms/image "
          f"[VM, n=1 ; injecté {GEL_HORS_PONT_MS} ; seuils ≥ {0.6 * GEL_HORS_PONT_MS:.0f} et < 5]")

    hj = re.search(r"hors jeu \(exclues ci-dessous\) : (\d+) fenêtres, ([\d.]+) s cumulées "
                   r"\(focus perdu ×(\d+)", texte)
    juger("×16 hors jeu listé", bool(hj) and int(hj.group(1)) >= 1 and int(hj.group(3)) >= 1,
          f"{hj.group(0) if hj else 'ligne « hors jeu (exclues…) » introuvable'}")

    p16 = pire_fenetre(texte, "16")
    juger("×16 image géante exclue", p16["inexplique"] < 100 and p16["image"] < 500,
          f"pire fenêtre image {p16['image']} · inexpliqué {p16['inexplique']} ms/image "
          f"[VM, n=1 ; géante 1500 ms ; seuils < 500 et < 100]")

    t = re.search(rf"transport {NUM} ", texte)
    juger("tick ventilé apparié", bool(t) and float(t.group(1)) >= -5,
          f"transport {t.group(1) if t else '—'} ms [VM, n=1 ; seuil ≥ −5]")

    print(f"{sum(verdicts)}/{len(verdicts)} attributions correctes")
    return 0 if all(verdicts) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
