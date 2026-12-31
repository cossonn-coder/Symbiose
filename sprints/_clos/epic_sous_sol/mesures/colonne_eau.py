"""Essai HORS MOTEUR : une colonne de terre à trois étages (0-20, 20-60, 60-200 cm), un tick = une semaine, météo du jeu.
But : choisir le RYTHME de l'eau (DEC-8), avant tout code. Lancer depuis data/code : python3 -B <ce fichier>.

Entrées sourcées : réserve utile par cm (table AFES), demande de l'air 773 mm/an, 14 en janvier, 132 en juillet (Météo-France, Caen),
plante gênée sous la moitié de la réserve (FAO 56, p = 0,5), racines par étage (étude sous-sol §6).
Pluie : normale de Caen 740 mm/an (Infoclimat, Météo Nord-Pas-de-Calais) ; la page Météo-France affiche 1174, écartée.
Entrées SUPPOSÉES : partage de la pluie en bruine et averses ; compensation des racines ; part drainée.
`rythme` multiplie toute l'eau qui entre et qui sort : 1 = mesures réelles."""
import math, sys
sys.path.insert(0, ".")
from sim.weather import weather_state

UTILE = {"terre": (31, 56, 196), "argile": (28, 50, 174), "sable": (20, 35, 123)}      # mm, sans cailloux
PART_DRAINEE = {"terre": 0.8, "argile": 0.5, "sable": 1.0}                              # de l'excès, par semaine
PORES = {"terre": 0.6, "argile": 0.35, "sable": 1.0}                                    # excès logeable, en part de la réserve
RACINES = {"herbe": (0.69, 0.28, 0.03), "arbre": (0.50, 0.38, 0.12), "nu": (0, 0, 0)}
BRUINE, AVERSE = 7.0, 28.0                                                              # mm : 52 x 7 + 13,3 x 28 = 734
PLUIES = ("Pluie prolongée", "Orage", "Neige")

def etp(wiy):                                      # mm par semaine ; pic mi-juillet (semaine 17 du calendrier du jeu)
    return 16.9 - 13.6 * math.cos(2 * math.pi * (wiy - 43) / 52) - 2.0

def pluie(seed, w):
    k = weather_state(seed, w)[0].kind
    return AVERSE + BRUINE if k in PLUIES else (0.0 if k == "Sécheresse" else BRUINE)

def pas(eau, sol, couvert, entree, demande):
    """Une semaine. `eau` = mm utiles par étage. Rend (part de la demande servie, eau perdue au fond, ruissellement)."""
    cap = UTILE[sol]
    # 1. la pluie entre en haut ; l'excès descend d'étage en étage
    eau[0] += entree
    perdu = 0.0
    for i in range(3):
        exces = max(0.0, eau[i] - cap[i]) * PART_DRAINEE[sol]
        eau[i] -= exces
        if i < 2: eau[i + 1] += exces
        else: perdu = exces
    ruis = max(0.0, eau[0] - cap[0] * (1 + PORES[sol])); eau[0] -= ruis
    # 2. l'air tire : la terre nue par le haut, la plante par ses racines
    f = RACINES[couvert]
    part_sol = 1.0 if couvert == "nu" else 0.15
    e = min(eau[0], demande * part_sol * min(1.0, eau[0] / (0.5 * cap[0]))); eau[0] -= e
    if couvert == "nu": return 1.0, perdu, ruis
    s = [f[i] * min(1.0, eau[i] / (0.5 * cap[i])) for i in range(3)]
    tot = sum(s); voulu = demande * (1 - part_sol)
    servi = voulu * min(1.0, tot / 0.5)             # les racines au frais compensent jusqu'à la moitié (supposé)
    bu = 0.0
    for i in range(3):
        if tot > 0:
            q = min(eau[i], servi * s[i] / tot); eau[i] -= q; bu += q
    return bu / voulu, perdu, ruis

def sec(eau, sol): return [eau[i] < 0.10 * UTILE[sol][i] for i in range(3)]

def fmt(l): return "/".join("%4s" % ("+40" if x is None else x) for x in l)

print("A. Sans aucune pluie à partir du 1er juillet, terre pleine : semaines avant que chaque étage soit à sec (haut/milieu/fond),")
print("   puis semaine où la plante ne reçoit plus la moitié de sa demande. Demande de l'air maintenue au niveau de juillet-août.")
for ry in (1.0, 0.5, 0.25):
    for sol in UTILE:
        for cv in ("herbe", "arbre", "nu"):
            eau = list(map(float, UTILE[sol])); t = [None] * 3; soif = None
            for n in range(1, 41):
                p, *_ = pas(eau, sol, cv, 0.0, 28.0 * ry)
                for i, x in enumerate(sec(eau, sol)):
                    if x and t[i] is None: t[i] = n
                if p < 0.5 and soif is None: soif = n
            print(f"   rythme {ry:<4} {sol:6} {cv:5} {fmt(t)}   soif : {soif if soif else '+40'}")

print("\nB. Météo du jeu, 20 ans, graines 42 / 7 / 2026 : semaines par an où l'étage est à sec (haut/milieu/fond), semaines de soif,")
print("   semaines par an avec le haut gorgé (plus de la moitié des gros pores), eau perdue au fond par an (mm), remplissage du fond au 20 mars.")
for ry in (1.0, 0.5, 0.25):
    for sol in UTILE:
        for cv in ("herbe", "arbre"):
            o = []
            for seed in (42, 7, 2026):
                eau = list(map(float, UTILE[sol])); s3 = [0, 0, 0]; soif = gorge = 0; per = 0.0; plein = []
                for w in range(1, 20 * 52 + 1):
                    wiy = (w - 1) % 52 + 1
                    if wiy == 1 and w > 1: plein.append(eau[2] / UTILE[sol][2])
                    p, d, _ = pas(eau, sol, cv, pluie(seed, w) * ry, etp(wiy) * ry)
                    for i, x in enumerate(sec(eau, sol)): s3[i] += x
                    soif += p < 0.5; per += d
                    gorge += eau[0] > UTILE[sol][0] * (1 + PORES[sol] / 2)
                o.append(f"{s3[0]/20:4.1f}/{s3[1]/20:4.1f}/{s3[2]/20:4.1f} soif {soif/20:4.1f} gorgé {gorge/20:4.1f} fond {per/20:4.0f} mm plein {min(plein):.2f}-{sum(plein)/len(plein):.2f}")
            print(f"   rythme {ry:<4} {sol:6} {cv:5} | " + " | ".join(o))
print("\nContrôle : pluie mm/an", [round(sum(pluie(s, w) for w in range(1, 1041)) / 20) for s in (42, 7, 2026)], " demande mm/an", round(sum(etp(w) for w in range(1, 53))))

print("\nC. Un arrosage en plein été sec (haut et milieu à 10 %, fond plein, herbe, aucune pluie) : semaines avant que la soif revienne.")
print("   Dose réelle : 10 L sur une parcelle de 0,25 m2 = 40 mm. Dose du jeu actuel : 0,5 sur une réserve de 1,8 = 28 % du haut.")
for ry in (1.0, 0.5, 0.25):
    for sol in UTILE:
        o = []
        for nom, mm in (("dose actuelle", 0.5 / 1.8 * UTILE[sol][0]), ("40 mm", 40.0), ("80 mm", 80.0)):
            eau = [0.1 * UTILE[sol][0] + mm, 0.1 * UTILE[sol][1], float(UTILE[sol][2])]; n = 0; bas = None
            while n < 40:
                p, *_ = pas(eau, sol, "herbe", 0.0, 28.0 * ry)
                if bas is None: bas = eau[1] / UTILE[sol][1]
                if p < 0.5: break
                n += 1
            o.append(f"{nom} : {n} sem., milieu rempli à {bas:.0%} après une semaine")
        print(f"   rythme {ry:<4} {sol:6} " + " | ".join(o))

print("\nD. La pluie d'une année à l'autre (idée de Nico, 2026-12-23). 20 ans x graines 42 / 7 / 2026 = 60 années.")
print("   tirée : le jeu d'aujourd'hui, converti en mm ; marquée : toute l'année plus sèche ou plus mouillée (facteur 0,72 à 1,28) ;")
print("   arrosée : même tirage, 23 % de pluie en plus. Semaines de soif et de haut gorgé par an : la moitié des années en dessous du 1er chiffre, puis la pire.")
from fields.noise import _hash_noise
def facteur(cas, seed, an):
    return {"tirée": 1.0, "arrosée": 1.23}.get(cas) or 0.72 + 0.56 * _hash_noise(seed, an, 90_099, 0)
for cas in ("tirée", "marquée", "arrosée"):
    totaux = [sum(pluie(s, y * 52 + w) for w in range(1, 53)) * facteur(cas, s, y) for s in (42, 7, 2026) for y in range(20)]
    totaux.sort()
    print(f"   {cas:8} mm/an : {totaux[0]:.0f} à {totaux[-1]:.0f}, moyenne {sum(totaux)/60:.0f}, 8 années sur 10 entre {totaux[6]:.0f} et {totaux[-7]:.0f}")
    for ry in (1.0, 0.5):
        o = []
        for sol, cv in (("terre", "herbe"), ("terre", "arbre"), ("sable", "herbe"), ("argile", "herbe")):
            soifs, gorges = [], []
            for seed in (42, 7, 2026):
                eau = list(map(float, UTILE[sol]))
                for y in range(20):
                    f = facteur(cas, seed, y); a = b = 0
                    for w in range(1, 53):
                        q, *_ = pas(eau, sol, cv, pluie(seed, y * 52 + w) * f * ry, etp(w) * ry)
                        a += q < 0.5; b += eau[0] > UTILE[sol][0] * (1 + PORES[sol] / 2)
                    soifs.append(a); gorges.append(b)
            soifs.sort(); gorges.sort()
            o.append(f"{sol} {cv} soif {soifs[30]}, pire {soifs[-1]} ; gorgé {gorges[30]}, pire {gorges[-1]}")
        print(f"      rythme {ry} : " + " | ".join(o))

print("\nE. Le fond draine (DEC-12) : chaque étage a sa nature. L'eau en trop passe à la vitesse du plus lent des deux étages, et seulement")
print("   s'il reste de la place dessous ; sinon elle remonte. Rythme 0,5 (DEC-9), herbe, 20 ans x 3 graines. Part évacuée par une roche : 0,05 (supposé).")
CM = (20, 40, 140)
PAR_CM = {"terre": 1.40, "argile": 1.24, "sable": 0.88, "roche": 0.10}
PART = dict(PART_DRAINEE, roche=0.05); TROUS = dict(PORES, roche=0.0)
def annees(profil, couvert, ry=0.5):
    cap = [PAR_CM[n] * c for n, c in zip(profil, CM)]; plafond = [k * (1 + TROUS[n]) for k, n in zip(cap, profil)]
    soifs, gorges, noyes, fonds, sorties, ruis = [], [], [], [], [], []
    for seed in (42, 7, 2026):
        eau = list(cap)
        for y in range(20):
            a = b = m = 0; dehors = r = 0.0
            for w in range(1, 53):
                eau[0] += pluie(seed, y * 52 + w) * ry
                q = max(0.0, eau[2] - cap[2]) * PART[profil[2]]; eau[2] -= q; dehors += q      # le fond d'abord : il fait la place
                for i in (1, 0):
                    q = min(max(0.0, eau[i] - cap[i]) * min(PART[profil[i]], PART[profil[i + 1]] if TROUS[profil[i + 1]] else 1.0),
                            max(0.0, plafond[i + 1] - eau[i + 1]))
                    eau[i] -= q; eau[i + 1] += q
                q = max(0.0, eau[0] - plafond[0]); eau[0] -= q; r += q
                d = etp(w) * ry; f = RACINES[couvert]
                s = [f[i] * min(1.0, eau[i] / (0.5 * cap[i])) if profil[i] != "roche" else 0.0 for i in range(3)]; tot = sum(s)
                e = min(eau[0], d * 0.15 * min(1.0, eau[0] / (0.5 * cap[0]))); eau[0] -= e
                servi = d * 0.85 * min(1.0, tot / 0.5); bu = 0.0
                for i in range(3):
                    if tot: g = min(eau[i], servi * s[i] / tot); eau[i] -= g; bu += g
                a += bu < 0.5 * d * 0.85
                b += eau[0] > (cap[0] + plafond[0]) / 2
                m += eau[1] > (cap[1] + plafond[1]) / 2 and TROUS[profil[1]] > 0
                if w == 52: fonds.append(eau[2] / cap[2])
            soifs.append(a); gorges.append(b); noyes.append(m); sorties.append(dehors); ruis.append(r)
    med = lambda l: sorted(l)[30]
    return med(soifs), max(soifs), med(gorges), max(gorges), med(noyes), max(noyes), med(sorties), med(ruis), min(fonds)
for profil in (("terre",) * 3, ("argile",) * 3, ("sable",) * 3, ("terre", "terre", "argile"), ("terre", "argile", "argile"), ("terre", "terre", "sable"),
               ("argile", "argile", "sable"), ("sable", "argile", "argile"), ("sable", "sable", "roche"), ("terre", "roche", "roche")):
    x = annees(profil, "herbe"); z = annees(profil, "arbre")
    print(f"   {' / '.join(profil):24} soif herbe {x[0]:2} (pire {x[1]:2}), arbre {z[0]:2} (pire {z[1]:2}) | haut gorgé {x[2]:2} (pire {x[3]:2}) | milieu gorgé {x[4]:2} (pire {x[5]:2})"
          f" | sort par le fond {x[6]:3.0f} mm/an, déborde {x[7]:3.0f} mm/an | fond en fin d'hiver, au pire {x[8]:.0%}")
