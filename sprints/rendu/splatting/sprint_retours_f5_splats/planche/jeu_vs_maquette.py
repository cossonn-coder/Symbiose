# RETOURS F5 SPLATS ⑦ — planche finale jeu ↔ maquette « style tomate », un PNG par palier.
# Gauche = capture VM (dernière image de `tools/capture_vm.sh -b full -c 1000,1500 -w 14 -v 0 -z N -n 40`,
# réduite de moitié en Nearest : 1920×1080 → 960×540, même taille que les maquettes) ; à droite la ou
# les maquettes de `sprints/_clos/sprint_stylisation_pixelart/maquettes/`.
# Usage : python3 jeu_vs_maquette.py DOSSIER_CAPTURES   (sous-dossiers x0.5, x1, … x32)
import sys, os
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../_clos/sprint_stylisation_pixelart/maquettes')
sys.path.insert(0, os.path.join(M, 'outil'))
from png import lire, ecrire

MAQ = {'0.5': ['tomate_x0_5'], '1': ['tomate_x1'], '2': ['tomate_x2'], '4': ['tomate_x4'],
       '8': ['tomate_x8'], '16': ['tomate_x16_agrandi', 'tomate_x16_recuit'],
       '32': ['tomate_x32_agrandi', 'tomate_x32_recuit']}

def demi(im):
    return [row[::2] for row in im[::2]]

def cote(ims, out, H=540, Wc=960, marge=12):
    W = Wc * len(ims) + marge * (len(ims) + 1)
    pl = [[(16, 20, 18)] * W for _ in range(H + 2 * marge)]
    x = marge
    for im in ims:
        for j in range(min(H, len(im))):
            row = im[j]
            for i in range(min(Wc, len(row))):
                pl[marge + j][x + i] = row[i]
        x += Wc + marge
    ecrire(out, pl)

cap = sys.argv[1]
ici = os.path.dirname(os.path.abspath(__file__))
for z, noms in MAQ.items():
    d = os.path.join(cap, 'x' + z)
    fr = sorted(f for f in os.listdir(d) if f.endswith('.png'))[-1]
    ims = [demi(lire(os.path.join(d, fr)))] + [lire(os.path.join(M, n + '.png')) for n in noms]
    cote(ims, os.path.join(ici, '07_jeu_vs_maquette_x%s.png' % z.replace('.', '_')))
    print('x' + z, fr)
