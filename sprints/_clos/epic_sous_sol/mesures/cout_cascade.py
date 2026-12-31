"""Coût de la seule descente d'eau entre trois étages, sur le nombre de parcelles du monde complet. HORS moteur, Python pur.
Ne mesure PAS le prélèvement des racines sur trois étages, qui sera la plus grosse part."""
import time, statistics
N = [(11,11)]*4 + [(11,16)]*2 + [(16,11)]*2                 # les 8 tuiles du monde `full`
def monde(): return [[[[1.9*((r*7+c*3)%5)/3 for c in range(cc)] for r in range(rr)] for _ in range(3)] for rr, cc in N]
def cascade(m):
    for (rr, cc), (h, mi, fo) in zip(N, m):
        for r in range(rr):
            lh, lm, lf = h[r], mi[r], fo[r]
            for c in range(cc):
                x = lh[c]
                e = (x - 1.9)*0.8 if x > 1.9 else 0.0
                lh[c] = x - e
                y = lm[c] + e*0.5
                e = (y - 1.9)*0.8 if y > 1.9 else 0.0
                lm[c] = y - e
                z = lf[c] + e*0.29
                e = (z - 1.9)*0.8 if z > 1.9 else 0.0
                lf[c] = z - e
t = []
for _ in range(200):
    m = monde(); a = time.perf_counter(); cascade(m); t.append((time.perf_counter() - a)*1000)
print("parcelles", sum(a*b for a, b in N), " cascade : médiane %.2f ms par semaine, max %.2f [n=200 passages, VM]" % (statistics.median(t), max(t)))
