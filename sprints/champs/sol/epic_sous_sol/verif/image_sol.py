"""EX-15, à la main : le sol nu, juste après la pluie puis trois semaines sèches après.

Graine 42, tuile O (terre), palier ×8. La pluie tombe en semaine 13 (3 semaines après
l'ouverture), puis il fait beau jusqu'à la semaine 16 :
    tools/capture_vm.sh -b full -S 42 -z 8 -c 275,1000 -w 3 -n 40 -f 10 -x Weather -o DOSSIER_A
    tools/capture_vm.sh -b full -S 42 -z 8 -c 275,1000 -w 6 -n 40 -f 10 -x Weather -o DOSSIER_B
    python3 -B image_sol.py DOSSIER_A/frame00000039.png DOSSIER_B/frame00000039.png
Une capture après l'autre, et vérifier que chaque dossier a bien ses 40 images.
La couche de pluie et de brume est masquée des deux côtés (`-x Weather`, DEC-67) : son voile
gris éclaircit les tons sombres et cache l'écart du sol. Le toit sert de témoin : il ne doit
presque pas bouger, sinon c'est l'éclairage de l'image qui a changé, pas le sol.
Si le temps qu'il fait change avec l'epic, reprendre une autre pluie suivie de trois semaines
sèches (`weather` du snapshot), et vérifier à l'œil que les zones tombent sur du sol nu.
(PNG lu avec la bibliothèque standard : ni numpy ni PIL sur cette machine.)
"""
import struct
import sys
import zlib

ZONES = {"sol nu, zone 1": (830, 780, 1110, 890), "sol nu, zone 2": (1000, 640, 1320, 760),
         "toit (témoin)": (1600, 720, 1900, 1000)}


def lire(fichier):
    """(lignes d'octets, octets par pixel) d'un PNG 8 bits non entrelacé."""
    d, i, donnees = open(fichier, "rb").read(), 8, b""
    while i < len(d):
        n, genre = struct.unpack(">I4s", d[i:i + 8])
        if genre == b"IHDR":
            large, haut, _, couleur = struct.unpack(">IIBB", d[i + 8:i + 18])
            k = {2: 3, 6: 4}[couleur]
        elif genre == b"IDAT":
            donnees += d[i + 8:i + 8 + n]
        i += 12 + n
    brut, pas, avant, lignes = zlib.decompress(donnees), large * k, bytearray(large * k), []
    for y in range(haut):
        filtre = brut[y * (pas + 1)]
        ligne = bytearray(brut[y * (pas + 1) + 1:(y + 1) * (pas + 1)])
        for x in range(pas):
            a = ligne[x - k] if x >= k else 0
            b, c = avant[x], avant[x - k] if x >= k else 0
            if filtre == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                ajout = a if pa <= pb and pa <= pc else b if pb <= pc else c
            else:
                ajout = (0, a, b, (a + b) // 2)[filtre]
            ligne[x] = (ligne[x] + ajout) & 255
        lignes.append(ligne)
        avant = ligne
    return lignes, k


def luminosite(image, zone):
    lignes, k = image
    x0, y0, x1, y1 = zone
    return sum(0.2126 * lignes[y][x * k] + 0.7152 * lignes[y][x * k + 1]
               + 0.0722 * lignes[y][x * k + 2]
               for y in range(y0, y1) for x in range(x0, x1)) / ((x1 - x0) * (y1 - y0))


mouille, sec = lire(sys.argv[1]), lire(sys.argv[2])
for nom, zone in ZONES.items():
    m, s = luminosite(mouille, zone), luminosite(sec, zone)
    print(f"{nom} : {m:.1f} après la pluie, {s:.1f} trois semaines après → "
          f"{1 - m / s:+.1%} plus sombre mouillé (seuil +10 %)")
