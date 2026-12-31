"""Essai DANS une copie du moteur (epic Sous-sol, étape 2) : trois étages de terre, eau en mm, partage entre racines, minéraux par étage,
froid et phosphore, et (option `reseaux`) réseaux des racines et parasite à part. Brouillon de mesure, remplacements à chaud.
Unités : eau en mm par parcelle ; `eco.humidite` reste l'état du haut (0 à 3). Rythme 0,5 (DEC-9)."""
import math, time
from collections import Counter, defaultdict
from fields import _hash_noise
from fields.ecofields.constants import *
from fields.ecofields.constants import CAPACITE_CHAMP, RELIEF_APPORT_COEF, ALT_BASE, ALT_AMPLITUDE, HUM_CAP, PAILLAGE_EVAP_FRAC, DRAINAGE_PERTE_REF
from fields.ecofields.container import EcoFields
from fields.ecofields.nutriments import equilibre_roche, dispo, immobilise_n, leach_factor, cec_norm_at
from fields.ecofields.uptake import facteur_racinaire
from calendrier import wiy_de, saison_de
from plants import PLANT_CATALOGUE as P
from plants.base.instance import PlantInstance
import sim.engine.boucle as Bo, sim.engine.croissance as Cr, sim.engine.racines as Ra, sim.engine.feuille as Fe, sim.engine.mortalite as Mo
import sim.nutrition_plante as NP, sim.bilan as B
from sim.engine.transpiration import feuillage_present, COEF_FEUILLAGE

RY = .5
CM = (20, 40, 140)
PAR_CM = {"terre": 1.40, "argile": 1.24, "sable": .88, "roche": .10}
PART = {"terre": .8, "argile": .5, "sable": 1.0, "roche": .5}
TROUS = {"terre": .6, "argile": .35, "sable": 1.0, "roche": 1.0}
PLUIES = ("Pluie prolongée", "Orage", "Neige")
# profils (milieu, fond) tirés de la graine du monde, la surface ne change pas (DEC-5, DEC-6) [poids supposés]
PROFILS = {"terre": (("terre","terre",.35),("terre","argile",.25),("argile","argile",.12),("terre","sable",.13),("terre","roche",.10),("roche","roche",.05)),
           "argile": (("argile","argile",.45),("argile","sable",.25),("terre","terre",.15),("argile","roche",.15)),
           "sable": (("sable","sable",.40),("argile","argile",.25),("sable","roche",.20),("terre","argile",.15))}
MIN_MILIEU, MIN_FOND = (.5, .6, 1.0), (.25, .4, 1.2)      # N, P, K du milieu et du fond, en part de l'équilibre du haut [supposé]
RACINES = {"ail":(.79,.21,0),"carotte":(.69,.28,.03),"poivron":(.69,.28,.03),"tomate":(.68,.29,.03),"courgette":(.69,.28,.03),"haricot":(.69,.31,0),"fraisier":(.83,.17,0),
  "menthe":(.69,.30,.01),"tournesol":(.68,.29,.03),"ble":(.68,.28,.04),"seigle":(.68,.28,.04),"framboisier":(.40,.41,.19),"pommier":(.50,.38,.12),"cerisier":(.50,.38,.12),
  "moutarde":(.68,.29,.03),"trefle":(.69,.29,.02),"minette":(.69,.29,.02),"plantain":(.68,.28,.04),"achillee":(.96,.04,0),"pissenlit":(.74,.26,0),"myrtille":(.74,.26,0),
  "bambou":(.76,.24,0),"noisetier":(.49,.51,0),"chene":(.50,.38,.12),"hetre":(.50,.38,.12),"charme":(.54,.42,.04),"sapin":(.50,.38,.12),"bouleau":(.52,.41,.07),"consoude":(.40,.35,.25)}
CLE = {c: k for k, c in P.items()}
def fracs(cls):
    return RACINES.get(CLE.get(cls), (.50,.38,.12) if cls.procedural_growth else ((.40,.41,.19) if getattr(cls, "ligneux", False) else (.69,.28,.03)))

def etp(s): return 16.9 - 13.6*math.cos(2*math.pi*(s-43)/52) - 2.0     # mm par semaine, rythme réel

G = {"kind": "", "t": defaultdict(float)}
MORTS = []           # (espèce, semaine, facteur limitant, voie, vivace ?)
TILES, OPT = [], set()

# ---------------------------------------------------------------- terre et eau
def bornes(e, r, c):
    """(capacité au champ sur l'échelle 0-3, réserve utile du haut en mm, gros pores en mm) : l'humus agrandit la réserve."""
    s = e.soil_type; cc = e.capacite_champ(r, c, s); R = 20*PAR_CM[s]*cc/CAPACITE_CHAMP[s]
    return cc, R, R*max(TROUS[s], .05)
def en_mm(h, cc, R, T): return 0.0 if h <= .1 else ((h-.1)/(cc-.1)*R if h <= cc else R + (h-cc)/(3.0-cc)*T)
def en_h(w, cc, R, T): return .1 + w/R*(cc-.1) if w <= R else min(3.0, cc + (w-R)/T*(3.0-cc))

def preparer(engine):
    gs = engine.game_state; seed = gs.get("seed", 42)
    for i, t in enumerate(engine.tiles):
        e = engine._eco(t); n = e.rows*e.cols; x = _hash_noise(seed, 0, 93_001 + 7919*i, 104_729*i); a = 0.0
        for m, f, p in PROFILS.get(e.soil_type, PROFILS["terre"]):
            a += p
            if x < a: break
        e._profil = (e.soil_type, m, f); e._i = i
        e._cap = [None, PAR_CM[m]*CM[1], PAR_CM[f]*CM[2]]; e._plaf = [None, e._cap[1]*(1+TROUS[m]), e._cap[2]*(1+TROUS[f])]
        e._w1 = [[e._cap[1]]*e.cols for _ in range(e.rows)]; e._w2 = [[e._cap[2]]*e.cols for _ in range(e.rows)]
        eq = equilibre_roche(e.soil_type); e._eq = eq
        e._nut = [[[eq[k]*z[k]]*n for k in range(3)] for z in (MIN_MILIEU, MIN_FOND)]     # [étage][minéral][parcelle]
        if 'terrain' in OPT:                       # relief propre à chaque monde (DEC-6)
            if not e.sources:
                for r in range(e.rows):
                    for c in range(e.cols): e.altitude.set(r, c, ALT_BASE + ALT_AMPLITUDE*(2*_hash_noise(seed + 77*i, 0, r, c) - 1))
        for r in range(e.rows):                    # ouverture : fin mai, haut à la capacité au champ sauf mare
            for c in range(e.cols):
                if not e.marais_etat[r][c] and e.humidite.data[r][c] < 2.9:
                    e.humidite.set(r, c, min(e.humidite.data[r][c] if e.sources else 9, e.capacite_champ(r, c, e.soil_type)))
        TILES.append((t, e))

_hydro = EcoFields.tick_hydrology
def hydro(self, soil_type="terre", drainage_override=None, pluie_event=0.0, nebulosite=1.0, vent_masse_air=0.0, vent_field=None, plots_secs=None, apport_plots=None):
    if drainage_override is not None or not hasattr(self, "_profil"):
        return _hydro(self, soil_type, drainage_override, pluie_event, nebulosite, vent_masse_air, vent_field, plots_secs, apport_plots)
    a0 = time.process_time(); k = G["kind"]; averse = k in PLUIES
    fond = 0.0 if k == "Sécheresse" else 7.0*RY; av = 28.0*RY if averse else 0.0
    d = etp(G["wiy"])*RY; prof = self._profil; K1, K2 = self._cap[1], self._cap[2]; M1, M2 = self._plaf[1], self._plaf[2]
    v2 = PART[prof[2]]; v1 = min(PART[prof[1]], PART[prof[2]] if TROUS[prof[2]] else 1.0); v0 = min(PART[prof[0]], PART[prof[1]] if TROUS[prof[1]] else 1.0)
    src = {(a, b) for a, b, _ in self.sources or ()} | getattr(self, "nappe_berge", set()); self._nappe = src
    lix = []
    for r in range(self.rows):
        H, W1, W2, L, C, M, S, A = (self.humidite.data[r], self._w1[r], self._w2[r], self.lumiere.data[r], self.couverture_sol.data[r], self.paillage.data[r],
                                    self.structure_sol.data[r], self.altitude.data[r])
        for c in range(self.cols):
            cc, R, T = bornes(self, r, c); w = en_mm(H[c], cc, R, T); w1, w2 = W1[c], W2[c]
            p = 0.0 if plots_secs and (r, c) in plots_secs else fond + (av*(1.0 - RELIEF_APPORT_COEF*(A[c]-ALT_BASE)/ALT_AMPLITUDE)*(.5+.5*S[c]) if averse else 0.0)
            if apport_plots: p += apport_plots.get((r, c), 0.0)*35/.146*RY
            w += p
            nu = d*(.15 + .85*(1.0-C[c])*L[c])*(1.0 - .7*min(1.0, M[c]))*min(1.0, w/(.5*R))
            w -= min(nu, max(0.0, w - .4*R))
            nappe = (r, c) in src or self.marais_etat[r][c]
            if nappe: w1, w2, q0 = M1, M2, 0.0
            else:
                w2 -= max(0.0, w2-K2)*v2
                q = min(max(0.0, w1-K1)*v1, max(0.0, M2-w2)); w1 -= q; w2 += q
                q0 = min(max(0.0, w-R)*v0, max(0.0, M1-w1)); w -= q0; w1 += q0
            if w > R+T: self.eau_surface.add(r, c, (w-R-T)/T*(3.0-cc)); w = R+T
            W1[c], W2[c] = w1, w2; H[c] = en_h(w, cc, R, T)
            self.drainage_last.data[r][c] = q0/10.0*DRAINAGE_PERTE_REF        # 10 mm qui descendent = lessivage plein
            if q0 > 0.5: lix.append((r, c, min(1.0, q0/10.0)))
    self._lix = lix; G["t"]["eau"] += time.process_time()-a0
    return []

_deco = EcoFields.tick_decomposition
def deco(self, *a, **k):
    """L'azote et le potassium lessivés vont au milieu, puis au fond ; les réserves du bas remontent lentement vers leur niveau."""
    x = _deco(self, *a, **k)
    if not hasattr(self, "_profil"): return x
    a0 = time.process_time(); N, Kk = self.n.data, self.k.data; m, f = self._nut; C = self.cols
    for r, c, dn in getattr(self, "_lix", ()):
        q = r*C+c; cn = cec_norm_at(self.soil_type, min(1.0, self.om_stable.data[r][c]/5.0)); z = 1.0 + 1.5*dn
        ln = N[r][c]*(1.0/leach_factor("N", cn, dn)**z - 1.0); lk = Kk[r][c]*(1.0/leach_factor("K", cn, dn)**(1+(z-1)*.4) - 1.0)
        g = .03*dn; s = m[0][q]*g; m[0][q] += ln - s; f[0][q] += s; m[2][q] += lk
    for et, z, tx in ((m, MIN_MILIEU, (.022,.009,.018)), (f, MIN_FOND, (.007,.003,.006))):
        for i in range(3):
            v = self._eq[i]*z[i]; l = et[i]; h = tx[i]; et[i] = [y + h*(v-y) if y < v else y for y in l]
    G["t"]["bas"] += time.process_time()-a0
    return x

# ---------------------------------------------------------------- racines : cellules du monde
CELL, HORS, IDX = {}, {}, []
def preparer_cellules(engine):
    n = 0
    for t, e in TILES:
        o = (int(t.origin_y_cm//50), int(t.origin_x_cm//50)); e._o = o; e._base = n
        for r in range(e.rows):
            for c in range(e.cols): CELL[(o[0]+r, o[1]+c)] = n; n += 1
    G["nt"] = n; ks = list(CELL)
    G["R"] = (min(k[0] for k in ks), max(k[0] for k in ks), min(k[1] for k in ks), max(k[1] for k in ks))
    h = engine.game_state.get("house"); G["maison"] = h.footprint_bounds if h else (0, 0, 0, 0)
    G["cote"] = {s["cote"]: s["type"] for s in engine.game_state.get("ceinture") or ()}
SOLS_CEINTURE = {"foret": (.9, 1.2), "riviere": (1.3, 1.0), "falaise": (.6, .5), "prairie": (1.0, 1.0), "friche": (1.0, .9)}   # (eau, minéraux) [supposé]
def cellule(q):
    i = CELL.get(q)
    if i is not None: return i
    x, y = q[1]*50+25, q[0]*50+25; H = G["maison"]
    if H[0] <= x < H[2] and H[1] <= y < H[3]: CELL[q] = -1; return -1
    r0, r1, c0, c1 = G["R"]
    if r0 <= q[0] <= r1 and c0 <= q[1] <= c1: f = (.7, .4)
    else:
        cote = 0 if q[0] < r0 else 2 if q[0] > r1 else 1 if q[1] > c1 else 3
        f = SOLS_CEINTURE.get(G["cote"].get(cote), (1.0, 1.0))
    i = CELL[q] = G["nt"] + len(HORS); eq = equilibre_roche("terre"); HORS[i] = [f, [eq[k]*f[1] for k in range(3)], q]
    return i
def racines(p, e):
    r = p.plant_class.root_radius_at(p); k = (p.x_cm, p.y_cm, r)
    if getattr(p, "_rk", None) != k:
        L = {}
        for (a, b) in p.root_plots or [p.plot_foyer]:
            i = cellule((e._o[0]+a, e._o[1]+b))
            if i >= 0: L[i] = max(.05, 1 - math.hypot(b*50+25-p.x_cm, a*50+25-p.y_cm)/max(r, 50))
        z = sum(L.values()) or 1.0; p._rk, p._rl = k, [(i, w/z) for i, w in L.items()]
    return p._rl

def etages(p, e):
    f = getattr(p, "_f", None)
    if f is None: p._f = f = list(fracs(p.plant_class)); p._mu = [1.0, 1.0, 1.0]
    m = p._mu; prof = e._profil
    g = [f[0]*m[0], 0.0 if prof[1] == "roche" else f[1]*m[1], 0.0 if "roche" in prof[1:] else f[2]*m[2]]
    z = sum(g); return [x/z for x in g]

RAMPE_P = lambda t: .3 + .7*max(0.0, min(1.0, (t-5.0)/8.0))
NONHOTES = {"Brassicaceae"}
def partage(engine):
    """Une fois par semaine pour tout le jardin : toutes les demandes sur un sol figé, puis service au prorata."""
    a0 = time.process_time(); wiy = G["wiy"]; sai = saison_de(wiy); d0 = etp(wiy)*RY*.85
    n = G["nt"] + len(HORS)+4000
    A = [[0.0]*n for _ in range(3)]; W = [[0.0]*n for _ in range(3)]; X = [[[0.0]*n for _ in range(3)] for _ in range(3)]   # X[étage][minéral]
    BO = [None]*G["nt"]; sat = [0]*n; res = 'reseaux' in OPT; Y = G.get("myc"); moy = [0.0]*3; nb = 0; tP = 0.0
    for t, e in TILES:
        b, C = e._base, e.cols; K1, K2 = e._cap[1], e._cap[2]; s1, s2 = (K1+e._plaf[1])/2, (K2+e._plaf[2])/2; eq = e._eq; m, f = e._nut
        r1, r2 = TROUS[e._profil[1]] > 0, TROUS[e._profil[2]] > 0
        for r in range(e.rows):
            H, W1, W2, N_, P_, K_, TS = e.humidite.data[r], e._w1[r], e._w2[r], e.n.data[r], e.p.data[r], e.k.data[r], e.temperature_sol.data[r]
            for c in range(C):
                i = b+r*C+c; q = r*C+c; cc, R, T = bo = bornes(e, r, c); BO[i] = bo; w = en_mm(H[c], cc, R, T); w1, w2 = W1[c], W2[c]
                W[0][i], W[1][i], W[2][i] = w, w1, w2
                A[0][i], A[1][i], A[2][i] = min(1.0, 2*w/R), min(1.0, 2*w1/K1), min(1.0, 2*w2/K2)
                if (r1 and w1 > s1): sat[i] |= 1
                if (r2 and w2 > s2): sat[i] |= 2
                X[0][0][i], X[0][1][i], X[0][2][i] = N_[c]/eq[0], P_[c]/eq[1]*RAMPE_P(TS[c]), K_[c]/eq[2]
                for k in range(3): X[1][k][i] = m[k][q]/eq[k]; X[2][k][i] = f[k][q]/eq[k]
                moy[0] += w/R; moy[1] += w1/K1; moy[2] += w2/K2; nb += 1; tP += RAMPE_P(TS[c])
    moy = [x/nb for x in moy]; tP /= nb; et = equilibre_roche("terre")
    def poser_hors(i):
        f, z, _ = HORS[i]; cap = (28, 56, 196)
        for l in range(3):
            v = min(1.6, moy[l]*(f[0] if l == 0 else (1+f[0])/2)); W[l][i] = v*cap[l]; A[l][i] = min(1.0, 2*v)
            for k in range(3): X[l][k][i] = z[k]/et[k]*(1.0, .8, .6)[l]*(tP if k == 1 and l == 0 else 1.0)
    for i in HORS:
        z = HORS[i]; f = z[0][1]
        for k in range(3): z[1][k] += .03*max(0.0, et[k]*f - z[1][k])
        poser_hors(i)
    # feuillage par parcelle : couronnes qui se recouvrent
    L = []; dens = defaultdict(float)
    for t, e in TILES:
        rl = e.lumiere.light_received
        for p in t.plants:
            if not p.is_alive: continue
            cl = p.plant_class; nH = len(HORS); ra = racines(p, e)
            if len(HORS) > nH:
                for i in list(HORS)[nH:]: poser_hors(i)
            fp = p.foliar_plots; aire = min(max(1, len(fp)), math.pi*cl.canopy_radius_at(p)**2/2500.0)
            lum = rl(p); tr = feuillage_present(p, sai, wiy)*COEF_FEUILLAGE.get(getattr(cl, "feuillage", "moyen"), 1.0)*p.feuillage*lum
            pl = tr*aire/max(1, len(fp)); o = e._o
            for a, b in fp: dens[o[0]+a, o[1]+b] += pl
            p._aire = aire*p.feuillage; L.append((p, e, ra, fp, tr*aire, pl))
    D = [[0.0]*n for _ in range(3)]; Z = [[[0.0]*n for _ in range(3)] for _ in range(3)]; S = []
    A0, A1, A2 = A; X0, X1, X2 = X; dy = G.setdefault("sucre", None); nour = [0.0]*n if res else None
    for p, e, ra, fp, v, pl in L:
        o = e._o
        if v > 0.0 and fp:
            s = sum(1.0/max(1.0, dens[o[0]+a, o[1]+b]) for a, b in fp)/len(fp); v *= s
        V = d0*v; g0, g1, g2 = etages(p, e); tol = p.plant_class.asphyxie_tolerance_base*p.gene("tolerance_asphyxie")
        s0 = s1 = s2 = 0.0; mr = 0.0; x = [0.0]*9
        for i, w in ra:
            u = sat[i]
            s0 += w*A0[i]
            if not (u & 1 and tol < 2): s1 += w*A1[i]
            if not (u & 2 and tol < 2): s2 += w*A2[i]
            for k in (0, 1, 2): x[k] += w*X0[k][i]; x[3+k] += w*X1[k][i]; x[6+k] += w*X2[k][i]
            if res: mr += w*Y[0].get(i, 0.0)
        st = p.current_stage; hote = p.plant_class.family not in NONHOTES
        mg = min(1.0, (mr if res else sum(w*e.mycelium.data[r][c] for r, c, w in ()) )*p.gene("mycorhization")) if (res and hote) else 0.0
        if not res: mg = min(1.0, e.mycelium.at_plot(*p.position)*p.gene("mycorhization"))
        reste = (facteur_racinaire(p.root_herbivory_memory, p.plant_class.root_loss_tolerance_base, mg) if p.root_herbivory_memory > 0 else 1.0)*(1.0-p.pourriture_memory)
        so = g0*s0 + g1*s1 + g2*s2; satis = min(1.0, so*reste/.5); q = V*satis
        # vers l'étage qui nourrit (DEC-17)
        mm = (s0+s1+s2)/3
        if mm > 0:
            u = p._mu
            for k, y in enumerate((s0, s1, s2)): u[k] = max(.5, min(1.5, u[k]*(1 + .02*max(-1.0, min(1.0, (y-mm)/mm)))))
        bn, bp, bk = BESOIN["N"].get(st, 0.0), BESOIN["P"].get(st, 0.0)*(1+BONUS_P*mg), BESOIN["K"].get(st, 0.0)
        z = q/so if so > 0 else 0.0; D0, D1, D2 = D; Zz = Z
        for i, w in ra:
            u = sat[i]
            D0[i] += z*w*g0*A0[i]
            if not (u & 1 and tol < 2): D1[i] += z*w*g1*A1[i]
            if not (u & 2 and tol < 2): D2[i] += z*w*g2*A2[i]
            for l, g in ((0, g0), (1, g1), (2, g2)):
                y = Zz[l]; h = w*g*reste; y[0][i] += h*bn; y[1][i] += h*bp; y[2][i] += h*bk
        p._x = tuple(g0*x[k] + g1*x[3+k] + g2*x[6+k] for k in range(3)); p._mg = mg; p._xp = p._x[1]; p._g = (g0, g1, g2)
        if res and hote:
            u = getattr(p, "_sucre", 0.0)
            u *= 3.0*p._aire
            for i, w in ra: nour[i] += u*w
        S.append((p, ra, z, (g0, g1, g2), satis, q, V, tol))
    # service : une seule écriture par parcelle
    RT = [[1.0]*n for _ in range(3)]
    for l in range(3):
        Wl, Dl, Rl = W[l], D[l], RT[l]
        for i, x in enumerate(Dl):
            if x > Wl[i]: Rl[i] = Wl[i]/x
    for p, ra, z, g, satis, q, V, tol in S:
        if q > 0:
            y = 0.0
            for i, w in ra:
                u = sat[i]
                y += w*(g[0]*A0[i]*RT[0][i] + (0 if u & 1 and tol < 2 else g[1]*A1[i]*RT[1][i]) + (0 if u & 2 and tol < 2 else g[2]*A2[i]*RT[2][i]))
            satis *= min(1.0, z*y/q)
        p._s = satis
    for t, e in TILES:
        b, C = e._base, e.cols; m, f = e._nut
        for r in range(e.rows):
            H, W1, W2 = e.humidite.data[r], e._w1[r], e._w2[r]
            for c in range(C):
                i = b+r*C+c; q = r*C+c
                if D[0][i] > 0 or Z[0][0][i] > 0:
                    cc, R, T = BO[i]; H[c] = en_h(max(0.0, W[0][i]-D[0][i]), cc, R, T)
                    W1[c] = max(0.0, W1[c]-D[1][i]); W2[c] = max(0.0, W2[c]-D[2][i])
                    hu = H[c]; sg = e.structure_sol.data[r][c]; ph = e.ph.data[r][c]
                    ex = min(1.0, max(0.0, (hu-HUM_EXCES)/(3-HUM_EXCES))*(2-sg)); a = max(.5, 1-ex*ASPHYXIE_UPTAKE_MALUS)*(STRUCT_UPTAKE_MIN+(1-STRUCT_UPTAKE_MIN)*sg)
                    a *= (1+min(1.0, e.microbiome.data[r][c]/MICROBE_EFFECT_REF)*UPTAKE_MICRO_BONUS)
                    tp = RAMPE_P(e.temperature_sol.data[r][c]); z = Z[0]
                    im = immobilise_n(e.bois_fresh_at(r, c))
                    e.n.data[r][c] -= min(z[0][i]*a*dispo(ph, "N"), max(0.0, e.n.data[r][c]-im)); e.p.data[r][c] -= min(z[1][i]*a*tp*dispo(ph, "P"), e.p.data[r][c]); e.k.data[r][c] -= min(z[2][i]*a*dispo(ph, "K"), e.k.data[r][c])
                    for l, et_ in ((1, m), (2, f)):
                        z = Z[l]
                        for k in range(3): et_[k][q] = max(0.0, et_[k][q]-z[k][i])
    for i in HORS:
        z = HORS[i][1]
        for k in range(3): z[k] = max(0.0, z[k] - (Z[0][k][i]+Z[1][k][i]+Z[2][k][i]))
    if res: pousser_reseaux(nour)
    G["t"]["racines"] += time.process_time()-a0

def uptake(self, tile, eco, saison=None, week_in_year=None, demande=None):
    if G.get("sem") != self.week: G["sem"] = self.week; partage(self)
    return []

def eau_percue(plant, eco, hum):
    s = getattr(plant, "_s", None)
    return _percue(plant, eco, hum) if s is None else .5*s

def nutrition(plant, eco, roots=None):
    X = getattr(plant, "_x", None)
    if X is None: return _nutrition(plant, eco, roots)
    b = [BESOIN[k].get(plant.current_stage, 0.0) for k in "NPK"]
    if getattr(plant.plant_class, "carnivore", False): b[0] = 0.0
    bm = max(b)
    if bm <= 0: return 1.0, None
    X = (X[0], X[1]*(1+BONUS_P*plant._mg), X[2]); s, l = 1.0, None
    for i, k in enumerate("NPK"):
        if b[i] > 0:
            z = 1 - b[i]/bm*(1-min(1.0, X[i]))
            if z < s: s, l = z, k
    q = min(1.0, s/NP.NUTRITION_SEUIL_PLEIN)
    return (1.0, None) if q >= 1 else (NP.NUTRITION_PLANCHER+(1-NP.NUTRITION_PLANCHER)*q, l)
_percue, _nutrition = Ra.eau_percue, NP.nutrition_plante
BONUS_P = .4

# ---------------------------------------------------------------- réseaux (option `reseaux`)
# 0 = racines, 1 = parasite, 2 = humus ; le bois garde le champ `mycelium` du moteur (étalé de proche en proche).
import os; SOUCHE = float(os.environ.get("SOUCHE", .4)); AVANCE, DECLIN, BORD, SPORE = float(os.environ.get('AV', .25)), .03, float(os.environ.get('BORD', .15)), .0005      # une parcelle regagnée en 17 semaines au mieux, plus si peu nourrie, au sec ou au froid (DEC-23)
import os; BAS, HAUT = float(os.environ.get('BAS', .6)), float(os.environ.get('HAUT', 1.2))      # paie pleine sous BAS, un dixième au-dessus de HAUT (P en part de l'équilibre)
def voisins(q): return ((q[0]-1, q[1]), (q[0]+1, q[1]), (q[0], q[1]-1), (q[0], q[1]+1))
def pousser_reseaux(nour):
    a0 = time.process_time(); M = G["myc"]; Q = G["pos"]
    if len(Q) < G["nt"]+len(HORS):
        inv = {i: q for q, i in CELL.items() if i >= 0}
        for i in range(len(Q), G["nt"]+len(HORS)): Q.append(inv[i])
        G["vois"] = [[CELL[v] for v in voisins(q) if CELL.get(v, -1) >= 0] for q in Q]
    V = G["vois"]; hum = [.6]*len(Q); tem = [1.0]*len(Q); bois = [0.0]*len(Q); fb = [0.0]*len(Q); hu = [0.0]*len(Q)
    for t, e in TILES:
        for r in range(e.rows):
            for c in range(e.cols):
                i = e._base+r*e.cols+c; h = e.humidite.data[r][c]; hum[i] = max(0.0, min(1.0, h/.8)); tem[i] = max(0.0, min(1.0, (e.temperature_sol.data[r][c]-2)/10))
                bois[i] = min(1.0, e.bois_fresh_at(r, c)/1.0); fb[i] = min(1.0, e.mycelium.data[r][c]); hu[i] = min(1.0, e.om_active.data[r][c]/2.0)
    for k, manger in ((0, nour), (1, G["hote"]), (2, hu)):
        old = M[k]; new = {}
        for i in range(len(Q)):
            m = old.get(i, 0.0); s = min(1.0, manger[i]) if i < len(manger) else 0.0; v = V[i]
            bord = max([old.get(j, 0.0) for j in v] or [0.0])
            if k == 1: s = max(s, SOUCHE*bois[i])*(1.0 - .7*fb[i])          # il vit aussi du bois mort, que les champignons du bois lui disputent (DEC-22)
            if m == 0.0 and s < .02: continue
            m += AVANCE*s*hum[i]*tem[i]*(1-m)*(m + BORD*bord + SPORE) - DECLIN*m*(1-s)*(.3+.7*tem[i])
            if m > .001: new[i] = min(1.0, m)
        if k == 1 and 'foret' in OPT:          # la forêt de la ceinture garde toujours le parasite
            for i in G['foret']: new[i] = .3
        M[k] = new
    G["t"]["reseaux"] += time.process_time()-a0
_part = B.part_racinaire
def part_racinaire(plant, p):
    if 'reseaux' not in OPT or not hasattr(plant, "_xp"): return _part(plant, p)
    base = B.K_EXSUD*p
    if plant.plant_class.family in NONHOTES: plant._sucre = 0.0; return base*.5
    besoin = max(.1, 1 - .9*max(0.0, plant._xp-BAS)/(HAUT-BAS))
    su = base*.5*plant.gene("mycorhization")*besoin
    plant._sucre = su/(B.K_EXSUD*.5*Cr.parametres_bilan(plant.plant_class)["photo_max"]); return base*.5 + su*min(1.0, plant._mg/.2)
def pression_parasite(plant, eco):
    if not Ra.est_hote(plant): return 0.0
    f = Ra.faiblesse(plant); ra = getattr(plant, "_rl", None)
    if f > 0 and ra:
        for i, w in ra: G["hote"][i] = min(1.0, G["hote"][i] + 4*w*f) if i < len(G["hote"]) else 0.0
    if f <= 0 or not ra: return 0.0
    M = G["myc"][1]; return min(1.0, Ra.PARASITE_K*sum(w*M.get(i, 0.0) for i, w in ra)*f)

def installer(engine, options=()):
    global BONUS_P
    OPT.update(options); preparer(engine); preparer_cellules(engine)
    EcoFields.tick_hydrology = hydro; EcoFields.tick_decomposition = deco
    Cr.CroissanceMixin._apply_uptake = uptake
    Cr.eau_percue = Fe.eau_percue = eau_percue
    NP.nutrition_plante = nutrition; Cr.facteur_nutrition = lambda p, e, roots=None: nutrition(p, e, roots)[0]
    if 'reseaux' in OPT:
        BONUS_P = 1.5; n = G["nt"]; G["pos"] = [None]*n; inv = {i: q for q, i in CELL.items() if i >= 0}; G["pos"] = [inv[i] for i in range(n)]
        if 'foret' in OPT:
            r0, r1, c0, c1 = G["R"]; bord = {0: [(r0-1, c) for c in range(c0, c1+1)], 2: [(r1+1, c) for c in range(c0, c1+1)], 1: [(r, c1+1) for r in range(r0, r1+1)], 3: [(r, c0-1) for r in range(r0, r1+1)]}
            G["foret"] = [cellule(q) for co, l in bord.items() if G["cote"].get(co) == "foret" for q in l]; print("ceinture", G["cote"], "cellules de forêt", len(G["foret"]))
        G["vois"] = [[CELL[v] for v in voisins(q) if CELL.get(v, -1) >= 0] for q in G["pos"]]
        G["myc"] = [{i: .3 for i in range(n)}, {i: .02 for i in range(0, n, 37)}, {i: .2 for i in range(n)}]; G["hote"] = [0.0]*(n+4000)
        B.part_racinaire = part_racinaire; Cr.pression_parasite = pression_parasite
    ws = Bo.weather_state
    def meteo(seed, week, *a):
        r = ws(seed, week, *a); G["kind"], G["wiy"] = r[0].kind, wiy_de(week)
        if 'reseaux' in OPT: G["hote"] = [.93*x for x in G["hote"]]          # une souche reste mangeable un temps
        return r
    Bo.weather_state = meteo
    for nom, voie in (("_mort_de_faim", "faim"), ("_mort_dessechee", "desséchée")):
        o = getattr(Mo.MortaliteMixin, nom)
        def g(self, plant, tile, eco, o=o, voie=voie):
            MORTS.append((CLE.get(plant.plant_class, plant.name), self.week, plant.limitant, voie, plant.plant_class.life_cycle, round(getattr(plant, "_s", None) or 0, 2), tile.tile_id, plant.age_weeks))
            return o(self, plant, tile, eco)
        setattr(Mo.MortaliteMixin, nom, g)

def etat():
    """Par nature de sol, cette semaine : parts de parcelles au haut gorgé et au haut sec ; remplissage moyen de chaque étage."""
    o = {}
    for t, e in TILES:
        n = e.rows*e.cols; g = s = h = 0
        for r in range(e.rows):
            for c in range(e.cols):
                cc, R, T = bornes(e, r, c); w = en_mm(e.humidite.data[r][c], cc, R, T); g += w > R+T/2; s += w < .25*R; h += w/R
        o[t.tile_id] = (e._profil, g/n, s/n, h/n, sum(map(sum, e._w1))/n/e._cap[1], sum(map(sum, e._w2))/n/e._cap[2])
    return o

def reseaux():
    """Réseau des racines : moyenne du jardin, sous les hôtes, part des hôtes au-dessus de 0,2 ; parasite et humus en moyenne."""
    M = G["myc"]; n = G["nt"]; z = [p._mg for t, e in TILES for p in t.plants if p.is_alive and hasattr(p, "_mg") and p.plant_class.family not in NONHOTES] or [0]
    pa = [x for i, x in M[1].items() if i < n]
    return "parasite au plus %.2f, sur %d parcelles à plus de 0,05 | " % (max(pa or [0]), sum(x > .05 for x in pa)) + "racines %.2f, sous les hôtes %.2f, hôtes servis %.2f, parasite %.3f, humus %.2f" % (sum(M[0].get(i, 0) for i in range(n))/n, sum(z)/len(z), sum(x > .2 for x in z)/len(z), sum(M[1].get(i, 0) for i in range(n))/n, sum(M[2].get(i, 0) for i in range(n))/n)
def becher(tid):
    """Moitié gauche de la tuile bêchée ; rend de quoi suivre le retour, colonne par colonne depuis le bord intact."""
    t, e = next(x for x in TILES if x[0].tile_id == tid); k = e.cols//2
    ref = [sum(G["myc"][0].get(e._base+r*e.cols+c, 0) for r in range(e.rows))/e.rows for c in range(e.cols)]
    for r in range(e.rows):
        for c in range(k): G["myc"][0].pop(e._base+r*e.cols+c, None)
    return lambda: " ".join("%.2f" % (sum(G["myc"][0].get(e._base+r*e.cols+c, 0) for r in range(e.rows))/e.rows) for c in range(k-1, max(-1, k-5), -1)) + "  (avant : %.2f, moitié intacte : %.2f)" % (sum(ref[:k])/k, sum(G["myc"][0].get(e._base+r*e.cols+c, 0) for r in range(e.rows) for c in range(k, e.cols))/e.rows/(e.cols-k))
