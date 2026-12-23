"""Essai hors moteur livré (dossier 06, relève) : dix ans, automate éteint, monde `full`.
À lancer depuis une copie du moteur portant l'eau corrigée et la tourbe (commit 7a3bf107 +
`sprints/champs/eau/sprint_eau_du_sol/mesures/prototype.diff`) :  python3 -B releve_vraie_vitesse.py <graine> <semaines> [ref]
`ref` : ce même moteur sans rien changer. `graines=15` : moins de graines par pied (60 sinon). `lasse` : la terre se lasse d'une
espèce là où elle pousse (pleine en deux ans, moitié oubliée en deux ans) et ses graines et pousses y prennent d'autant moins.
`an2` : une plante de moins d'un an ne sème pas. `tapis` : la terre se lasse seulement là où l'espèce est SERRÉE (4 voisines à moins d'un
mètre = plein effet, en deux ans) ; graines et pousses y prennent moins, et les plantes en place y produisent jusqu'à 40 % de moins.
`image` : garder l'image du jardin faite chaque semaine pour Godot (à mettre pour comparer un temps de calcul aux essais d'avant).
`riche` : graine ou pousse d'ortie ne prend que si la terre a du phosphore (rien sous 0,6, plein à 1,1).
`menu` : chaque ravageur a ses plantes préférées (table MENU, valeurs supposées), et le goût pour le joueur ne compte plus pour lui.
`rossolis` : il pousse dès 0 °C, produit 2,5 au lieu de 2 et fait des rosettes filles à 15 cm par an [supposé].
`soleil` : graine ou pousse d'une plante de plein soleil ne prend que s'il fait clair (lumière au sol d'avril à octobre, table SOLEIL [seuils supposés]).
`calme` : la terre lasse ne gêne plus que les jeunes ; une plante installée depuis un an n'en souffre plus.
`places` : les vivaces posées à l'ombre remises au clair (carte `releve/lumiere_places.py`).
Brouillon de mesure, pas du code à reprendre tel quel.
Ce que l'essai change :
 - une graine lève selon la couverture au sol (tapis bas), plus selon les racines voisines ;
 - les vivaces sèment de vraies graines en automne, au lieu d'une recrue par an ;
 - les touffes traçantes avancent par leur bord, une fois par an, au printemps, à leur vraie vitesse : une pousse de moins d'un
   an n'en fait pas d'autre, et aucune pousse ne sort là où la même espèce occupe déjà la place."""
import sys, math, time; sys.path.insert(0, '.')
from collections import Counter, defaultdict
seed, N, ref, lasse = int(sys.argv[1]), int(sys.argv[2]), 'ref' in sys.argv, 'lasse' in sys.argv
from plants import PLANT_CATALOGUE as P, PERENNIAL_CATALOGUE as PC
import sim.engine.mortalite as Mo, sim.engine.boucle as Bo, sim.monde_complet as MC
import sim.clonal as Cl
from calendrier import wiy_de
from fields import _hash_noise
from fields.seedbank import grain_sauvage, deposer_grain_sauvage
from sim.reproduction import find_father, heredite, child_expression, graine_fertile, recrue_par_fruits
Su = sys.modules["sim.succession"]
# cm par an. Sources : achillée 7 à 20 (Garden Organic), ortie jusqu'à 50 (ICL), bambou plus de 100 (RHS) ; les autres sont estimées.
VITESSE = dict(achillee=20, ortie=50, bambou=100, menthe=50, armoise=30, lierre=50, framboisier=40, thym=15, myrtille=15, sphaigne=15)
PAS = 40.0          # une nouvelle touffe naît à 40 cm au moins de sa mère ; une espèce lente en fait une tous les deux ou trois ans
GRAINES = float(next((a[8:] for a in sys.argv if a.startswith('graines=')), 60))   # par pied et par an, avant taux d'espèce et fécondation [réglage d'essai]
an2, tapis, riche = 'an2' in sys.argv, 'tapis' in sys.argv, 'riche' in sys.argv; lasse = lasse or tapis
# Part de la bouchée normale que chaque ravageur prend sur une espèce [valeurs supposées, d'après l'écologie : chenilles spécialistes, limaces que le thymol rebute].
MENU = dict(
  chenille=(.15, dict(ortie=2.0, moutarde=2.0, bourse_pasteur=1.5, trefle=1.0, minette=1.0, violette=.5, framboisier=.5, fraisier=.3, pommier=1.0, cerisier=1.0, chene=1.0, charme=1.0,
                      noisetier=1.0, bouleau=1.0, saule=1.0, aulne=.7, hetre=.7, tomate=.5, paturin=.5, dactyle=.5, fetuque=.5)),
  limace=(1.0, dict(thym=.1, lavande=.1, basilic=1.0, armoise=.2, menthe=.4, fraisier=.4, violette=.5, achillee=.3, ortie=.3, consoude=.7, framboisier=.5, myrtille=.3, lierre=.2, sphaigne=.05,
                    drosera=.1, jasmin=.3, paturin=.4, dactyle=.4, fetuque=.4, bambou=.3)),
  puceron=(1.0, dict(thym=.3, lavande=.3, menthe=.7, drosera=.1, sphaigne=.05)))
if 'menu' in sys.argv:
    import inspect, sim.effects.herbivorie as H, sim.effects.perturbations as Pe
    nom_de = {c: k for k, c in P.items()}
    H.menu = lambda rav, plant: MENU[rav][1].get(nom_de.get(plant.plant_class), MENU[rav][0]) if rav in MENU else 1.0
    H.facteur_gout = lambda plant: (1.0 - H.K_PARFUM_REPULSIF*(plant.gene("parfum")-1.0))/plant.gene("coriacite_feuille")
    src = inspect.getsource(H.herbivorie_atteinte); b = "part = att * acc / len(plots)"; assert src.count(b) == 1
    exec(src.replace(b, b+" * menu(rav.nom, plant)"), H.__dict__); Pe.herbivorie_atteinte = H.herbivorie_atteinte
if 'rossolis' in sys.argv:
    from plants import physiologie as Ph; P["drosera"].temp_min_growth = 0.0; Ph.SURCHARGES["Drosera"]["photo_max"] = 2.5; VITESSE["drosera"] = 15
# option `souche` : le gel brûle les feuilles d'une vivace basse, ses bourgeons sont au ras ou sous la terre (fraisier des bois H6, -15 à -20 °C, RHS)
if 'souche' in sys.argv:
    import sim.engine.reponse_thermique as RT; mb = RT._marge_bourgeons
    RT._marge_bourgeons = lambda p: max(mb(p), 12.0) if p.plant_class.life_cycle == 'perennial' and not hasattr(p.plant_class, 'age_curve') and not p.plant_class.procedural_growth else mb(p)
if 'menu2' in sys.argv: MENU['limace'][1].update(trefle=.3, violette=.2); MENU['chenille'][1].update(trefle=.4, violette=.2); MENU['puceron'][1].update(violette=.3)
# option `fiches` : âge des premières graines par espèce (semaines), stolons du fraisier, lumière du trèfle [valeurs supposées, sources à écrire dans les fiches]
AGE = dict(violette=20, menthe=20, armoise=20, plantain=20, pissenlit=30, minette=20, paturin=8) if 'fiches' in sys.argv else {}
if 'fiches' in sys.argv: VITESSE['fraisier'] = 60; VITESSE['violette'] = 15
if 'trefle' in sys.argv: VITESSE['trefle'] = 30      # 13 mm par semaine au bord d'une tache, en saison (FAO)
BRINS = dict(trefle=3, fraisier=3) if 'brins' in sys.argv else {}     # stolons par pied et par an
SOLEIL = dict(achillee=(.35,.7), thym=(.4,.8), lavande=(.4,.8), armoise=(.35,.7)) if 'soleil' in sys.argv else {}
if 'fiches' in sys.argv: SOLEIL['trefle'] = (.35,.7)
if 'age2' in sys.argv:      # violette et menthe grainent la deuxième année, comme le veut DEC-25 ; violette un peu plus mangée ; quatre stolons au trèfle
    AGE.update(violette=52, menthe=52); BRINS['trefle'] = 4
    for x in ('limace','chenille'): MENU[x][1]['violette'] = .3
if 'recharge' in sys.argv:      # minéraux du haut rendus deux fois moins vite : le milieu et le fond prennent le relais
    from fields.ecofields import constants as KC
    for x in KC.RECHARGE: KC.RECHARGE[x] /= 2
LUM, LN = {}, Counter()        # lumière au sol cumulée, saison en cours et passée
def clair(k, t, r, c):
    if k not in SOLEIL or not LN[t]: return 1.0
    a, b = SOLEIL[k]; return max(0.0, min(1.0, (LUM[t][r][c]/LN[t]-a)/(b-a)))
LASSE = defaultdict(float)      # (tuile, espèce, parcelle) -> lassitude de la terre, de 0 à 1
if not ref:
    NV = dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
    if 'places' in sys.argv: NV.update(thym=("S",10,3), lavande=("S",8,1), fraisier=("S",0,3), menthe=("O",15,0), framboisier=("SO",9,3), armoise=("SO",10,10), consoude=("O",11,0), lierre=("N",5,15), ortie=("N",3,1))
    MC.PLACEMENTS = [(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
    if 'pieds' in sys.argv: MC.PLACEMENTS += [("thym","S",10,5),("thym","S",9,2),("lavande","S",6,1),("lavande","S",10,1),("armoise","SO",9,0),("armoise","SO",7,0),("menthe","O",14,0),("menthe","O",15,2),
        ("consoude","O",9,0),("consoude","O",12,0),("violette","N",8,1),("violette","N",4,3),("fraisier","S",1,2),("fraisier","S",1,3)]
    P_CLE = {v: k for k, v in P.items()}; cles = {P[k]: k for k in VITESSE if k in P}; cles[P['lavande']] = 'lavande'
    for k in VITESSE: P[k].clonal_mode = "none"
    ol = Su._lever_grains_en_attente
    SONDE = defaultdict(lambda: defaultdict(float)); VOIE = Counter()
    def lever(gs, tile, eco, *a, **k):
        if 'sonde' in sys.argv:
            w = a[0]; n0 = len(tile.plants)
            for (r,c), gr in tile.grains_en_attente.items():
                for x in {y.species for y in gr if w >= y.levee_des and (y.perime_a is None or w < y.perime_a)}:
                    T = eco.temperature_sol.at_plot(r,c)
                    if T < 5: continue
                    cl = P.get(x) or PC[x]; z = SONDE[x]; z['n'] += 1; z['lum'] += min(1, eco.lumiere.at_plot(r,c)*cl.shade_tolerance_base()); z['nu'] += 1-min(1,eco.couverture_sol.at_plot(r,c)); z['derange'] += eco.disturbance.at_plot(r,c)
                    z['jeune'] += 1-.5*eco.soil_memory_deep.at_plot(r,c); z['ph'] += Su.bell(eco.ph.at_plot(r,c), cl.ph_opt, cl.ph_tol); z['temp'] += Su.bell(T, cl.t_germ_opt, cl.t_germ_tol); z['allelo'] += Su._f_allelo(eco.allelo_effectif(r,c,cl), cl.allelopathie_sensibilite)
            res = lever0(gs, tile, eco, *a, **k)
            for p in tile.plants[n0:]: VOIE[P_CLE.get(p.plant_class), 'graine'] += 1
            return res
        return lever0(gs, tile, eco, *a, **k)
    def lever0(gs, tile, eco, *a, **k):
        SB = type(eco.seed_bank); on = SB.niche_index
        SB.niche_index = lambda s,r,c,l,rd,di,sm: on(s,r,c,l,min(1.0,eco.couverture_sol.at_plot(r,c)),di,sm)
        try: return ol(gs, tile, eco, *a, **k)
        finally: SB.niche_index = on
    Su._lever_grains_en_attente = lever
    mur = Mo.is_seed_bearing
    cible = lambda c: c.life_cycle=="perennial" and not hasattr(c,"age_curve") and c.archetype is None and not recrue_par_fruits(c) and graine_fertile(c)
    Mo.is_seed_bearing = lambda p: mur(p) and not cible(p.plant_class)
    orig = Mo.MortaliteMixin._reproduction
    def rep(self, tile, eco, week, *a, **k):
        for p in list(tile.plants):
            c = p.plant_class
            if not p.is_alive or not cible(c) or not mur(p) or (an2 and p.age_weeks < 40) or (AGE and p.age_weeks < AGE.get(cles.get(c) or P_CLE.get(c), 40)): continue
            fec = max(p.fecondation, .5) if c is P["violette"] else p.fecondation   # fleurs fermées de la violette : sans insecte
            r0,c0 = p.position; n = GRAINES*p.taux_graines()*fec
            n = int(n) + (_hash_noise(seed, week*71, r0, c0) < n-int(n))
            if 'sonde' in sys.argv: SONDE[P_CLE.get(c)]['emises'] += n
            if not n: continue
            g,F = heredite(p, find_father(p, tile.plants, tile, eco, seed, week), seed, week); x = child_expression(p)
            for i in range(n):
                an = 2*math.pi*_hash_noise(seed, week*73, r0*1009+i, c0); d = 150*math.sqrt(_hash_noise(seed, week*79, r0*1009+i, c0))
                r,q = int((p.y_cm+d*math.sin(an))//50), int((p.x_cm+d*math.cos(an))//50)
                if lasse and _hash_noise(seed, week*101, r0*1009+i, c0) < LASSE.get((tile.tile_id, c, (r,q)), 0.0): continue
                if riche and c is P['ortie'] and tile.is_valid_plot(r,q) and _hash_noise(seed, week*107, r0*1009+i, c0) >= (eco.p.at_plot(r,q)-.6)/.5: continue
                if SOLEIL and 'unefois' not in sys.argv and tile.is_valid_plot(r,q) and _hash_noise(seed, week*113, r0*1009+i, c0) >= clair(P_CLE.get(c,''), tile.tile_id, r, q): continue
                if 'sonde' in sys.argv: SONDE[P_CLE.get(c)]['posees'] += tile.is_valid_plot(r,q)
                if tile.is_valid_plot(r,q): deposer_grain_sauvage(tile, r, q, grain_sauvage(c, g, x, "chute", week, None, None, F))
        return orig(self, tile, eco, week, *a, **k)
    Mo.MortaliteMixin._reproduction = rep
    er = Bo.emettre_ramets
    def touffes(tile, eco, sd, week):
        n0 = len(tile.plants); log = er(tile, eco, sd, week)
        for p in tile.plants[n0:]: VOIE[P_CLE.get(p.plant_class), 'pousse rapide'] += 1
        s = wiy_de(week)
        if not 1 <= s <= 13: return log                       # printemps seulement
        T0, E0 = tile, eco
        for m, b in [(p, b) for p in tile.plants for b in range(BRINS.get(cles.get(p.plant_class), 1))]:
            tile, eco = T0, E0
            k = cles.get(m.plant_class)
            if k not in VITESSE or not m.is_alive or m.age_weeks < 40: continue
            r, c = m.position; h = lambda n: _hash_noise(sd, week//52*(n+1000*b), int(m.y_cm), int(m.x_cm))
            if 1 + int(13*h(83)) != s: continue               # une seule semaine par an, propre à chaque touffe
            v = VITESSE[k]*m.gene("vigueur_clonale"); pas = max(PAS, v)
            if h(89) >= v/pas or m.feuillage < .3: continue
            an = 2*math.pi*h(97); x, y = m.x_cm+pas*math.cos(an), m.y_cm+pas*math.sin(an)
            tr, tc = Cl._plot_of(x, y); hote_t, hote_e = tile, eco
            if 'allee' in sys.argv and not tile.is_valid_plot(tr, tc) and k in ('bambou','ortie','menthe','framboisier'):
                for saut in (0, 50, 100):
                    wx, wy = tile.origin_x_cm+x+saut*math.cos(an), tile.origin_y_cm+y+saut*math.sin(an)
                    v = next((T for T in g["tiles"] if T is not tile and T.is_valid_plot(*Cl._plot_of(wx-T.origin_x_cm, wy-T.origin_y_cm))), None)
                    if v: tile, eco = v, g["eco"][v.tile_id]; x, y = wx-v.origin_x_cm, wy-v.origin_y_cm; tr, tc = Cl._plot_of(x, y); PASSE[k] += 1; break
            if not tile.is_valid_plot(tr, tc) or eco.couverture_sol.at_plot(tr, tc) >= Cl.COUVERTURE_SATURATION: continue
            if lasse and h(103) < LASSE.get((tile.tile_id, m.plant_class, (tr,tc)), 0.0): continue
            if SOLEIL and h(127) >= clair(k, tile.tile_id, tr, tc): continue
            if riche and k == 'ortie' and h(109) >= (eco.p.at_plot(tr,tc)-.6)/.5: continue
            if any(q.is_alive and q.plant_class is m.plant_class and math.hypot(q.x_cm-x, q.y_cm-y) < .8*PAS for q in tile.plants): continue
            f = tile.add_plant(m.plant_class, tr, tc)
            if f is None: continue
            f.genes, f.F, f.form_seed, f.x_cm, f.y_cm = dict(m.genes), m.F, m.form_seed, x, y
            f.expression.update(m.expression); touffes.n[k] += 1
        return log
    PASSE = Counter(); touffes.n = Counter(); Bo.emettre_ramets = touffes
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
s = SimServer(); assert s.cmd_init({"config":"full","seed":seed}).get("ok"); g = s.engine.game_state
if 'sol' in sys.argv:
    import proto_sol as PS; PS.installer(s.engine, set(sys.argv)); SUIVI = defaultdict(lambda: [0,0,0,0,0,0,0]); LIM = Counter(); NL = 0
if 'image' not in sys.argv: s._snapshot = lambda *a, **k: {}     # l'image envoyée à Godot, inutile ici (15 % du temps)
viv = lambda p: getattr(p.plant_class,'life_cycle','perennial') == 'perennial'
tous = lambda: {id(p):(p,_cle(p),t.tile_id) for t in g["tiles"] for p in t.plants if p.is_alive}
TU = {}
if tapis:
    import sim.engine.croissance as Cr
    sb = Cr.semaine_bilan
    def bilan(p, **k):
        t = TU.get(id(p))
        if t is not None: k['f_allelo'] *= 1 - .4*LASSE.get((t, p.plant_class, p.position), 0.0)
        return sb(p, **k)
    Cr.semaine_bilan = bilan
if 'calme' in sys.argv:
    import sim.engine.croissance as Cr
    sb0 = Cr.semaine_bilan
    def bilan0(p, **k):
        if p.age_weeks > 52 and p.plant_class in (P['thym'], P['lavande'], P['menthe'], P['armoise']): k['f_allelo'] = 1.0
        return sb0(p, **k)
    Cr.semaine_bilan = bilan0
SUI = next((x[6:].split(',') for x in sys.argv if x.startswith('suivi=')), None)
if SUI:
    import sim.engine.croissance as Cr
    sbS = Cr.semaine_bilan; JO = {}
    def bilanS(p, **k):
        n = sbS(p, **k); c = P_CLE.get(p.plant_class) if not ref else None
        if c in SUI:
            j = JO.setdefault(id(p), dict(p=p, k=c, w0=g['week'], h=[])); j['h'].append((g['week'], p.bilan_net, k['light_eff'], k['hum_percue'], k['f_nut'], k['f_allelo'], p.feuillage, p.reserves, p.limitant, p.shade_memory))
        return n
    Cr.semaine_bilan = bilanS
cur = tous(); garde = dict(cur); dep = sorted({k for p,k,_ in cur.values() if viv(p)}); nes = Counter(); traj = defaultdict(list); ms = []
t0 = time.process_time()
for w in range(N):
    a = time.process_time(); s.cmd_step_week({}); ms.append(1000*(time.process_time()-a))
    ap = tous()
    if SOLEIL and 14 <= g["week"]%52 <= 40:
        for t in g["tiles"]:
            e = g["eco"][t.tile_id]; L = LUM.setdefault(t.tile_id, [[0.0]*e.cols for _ in range(e.rows)])
            if g["week"]%52 == 14 and LN[t.tile_id]:      # nouvelle saison : la passée garde un poids d'un tiers
                f = 9/LN[t.tile_id]; LN[t.tile_id] = 9
                for l in L: l[:] = [x*f for x in l]
            LN[t.tile_id] += 1
            for r in range(e.rows):
                for c in range(e.cols): L[r][c] += e.lumiere.at_plot(r, c)
    if lasse:
        for x in list(LASSE):
            LASSE[x] *= .5**(1/104)
            if LASSE[x] < .01: del LASSE[x]
        if not tapis:
            for x in {(t, p.plant_class, pl) for p,k,t in ap.values() for pl in (*p.foliar_plots, p.position)}: LASSE[x] = min(1.0, LASSE[x] + 1/104)
        else:
            gr = defaultdict(list); dose = {}
            for p,k,t in ap.values():
                if viv(p) and not getattr(p.plant_class,'ligneux',False): gr[t, p.plant_class].append(p)
            for (t,c), ps in gr.items():
                for p in ps:
                    v = min(1.0, sum(math.hypot(q.x_cm-p.x_cm, q.y_cm-p.y_cm) < 100 for q in ps if q is not p)/4)
                    for pl in {*p.foliar_plots, p.position}: dose[t,c,pl] = max(v, dose.get((t,c,pl),0.0))
            for x,v in dose.items():
                if v: LASSE[x] = min(1.0, LASSE[x] + v/104)
            TU.clear(); TU.update({i: t for i,(p,k,t) in ap.items()})
    for i,(p,k,t) in ap.items():
        if i not in garde: nes[k] += 1; garde[i] = (p,k,t)
    if 'reseaux' in sys.argv:
        if w == 43: SV = {x: PS.becher(x) for x in ('N','O')}
        if w > 43 and w <= 104 and (w-43)%9 == 0: print('  bêché en mars, depuis', w-43, 'sem', {x: v() for x,v in SV.items()})
        if w%26 == 16: print('  réseaux, semaine', w+1, PS.reseaux(), flush=True)
    if 'phos' in sys.argv and g["week"]%52 == 18:
        import sim.nutrition_plante as NP2
        ec = {id(p): g["eco"][t] for p,k,t in ap.values()}; z = defaultdict(list)
        for p,k,t_ in ap.values(): z[k].append((NP2.nutrition_plante(p, ec[id(p)])[1], getattr(p,'_x',(0,0,0))[1], getattr(p,'_mg',0), p.current_stage))
        lim = {k: (sum(x[0]=='P' for x in v), len(v), round(sum(x[1] for x in v)/len(v),2), round(sum(x[2] for x in v)/len(v),2), Counter(x[3] for x in v).most_common(2)) for k,v in z.items()}
        print('  juillet, semaine', w+1, 'limitées P', sum(v[0] for v in lim.values()), 'sur', len(ap), {k:v for k,v in lim.items() if v[0]})
        print('  P moyen des tuiles / équilibre', {t: round(sum(map(sum,e.p.data))/(e.rows*e.cols)/(getattr(e,'_eq',None) or __import__('fields.ecofields.nutriments',fromlist=['x']).equilibre_roche(e.soil_type))[1],2) for t,e in g["eco"].items()}, flush=True)
    if 'sol' in sys.argv:
        for tid,(pf,ga,se,h0,h1,h2) in PS.etat().items():
            z = SUIVI[tid]; z[0] += ga; z[1] += se; z[2] += h0; z[3] += h1; z[4] += h2; z[5] = '/'.join(pf); z[6] += 1
        if g["week"]%52 == 18:
            for p,k,t_ in ap.values():
                if hasattr(p,'_x'): LIM[PS.nutrition(p,None)[1]] += 1; NL += 1; LIM['soif'] += p._s < .6
    if w%52 == 51:
        c = Counter(k for _,k,_ in ap.values())
        for k in dep: traj[k].append(c[k])
        print('  AN', w//52+1, 'plantes', len(ap), 'vivaces', sum(k in c for k in dep), 'manquent', [k for k in dep if k not in c], {k: c[k] for k in ('trefle','achillee','ortie','bambou','lierre','menthe','violette','fraisier','framboisier','thym','lavande','armoise','consoude')}, flush=True)
fin = tous(); c = Counter(k for _,k,_ in fin.values())
print(f"graine {seed} {'référence' if ref else f'vraie vitesse, graines {GRAINES:.0f}, terre qui se lasse {lasse}, an2 {an2}, tapis {tapis}, ortie en terre riche {riche}, menu {'menu' in sys.argv}, rossolis {'rossolis' in sys.argv}, options {sorted(set(sys.argv[3:]) & {'soleil','calme','places'})}'} : {N//52} ans, plantes {sum(c.values())}, vivaces posées encore là {sum(k in c for k in dep)} sur {len(dep)}, "
      f"CPU {(time.process_time()-t0)/60:.1f} min, semaine médiane an 5 {sorted(ms[208:260])[26] if N>=260 else 0:.0f} ms, dernier an {sorted(ms[-52:])[len(ms[-52:])//2]:.0f} ms")
print("disparues :", ', '.join(k for k in dep if k not in c)); print("les plus nombreuses :", c.most_common(8))
for k in dep: print(f"  {k:12s} nées {nes[k]:4d}  chaque année {traj[k]}")
for k in ('bambou','ortie','achillee'):
    print(k, 'tuiles', dict(Counter(t for p,q,t in fin.values() if q==k)), 'parcelles couvertes', len({(t,pl) for p,q,t in fin.values() if q==k for pl in p.foliar_plots}))
if not ref: print("touffes nées", dict(touffes.n), "passées sous l'allée", dict(PASSE))

if 'sol' in sys.argv:
    print("sol : tuile, profil, semaines/an (part de parcelles) haut gorgé, haut sec ; remplissage moyen haut / milieu / fond")
    for tid,z in SUIVI.items(): print(f"  {tid:3s} {z[5]:22s} gorgé {52*z[0]/z[6]:4.1f} sec {52*z[1]/z[6]:4.1f} | {z[2]/z[6]:.2f} / {z[3]/z[6]:.2f} / {z[4]/z[6]:.2f}")
    print("mi-juillet, part des plantes : limitées N %.2f P %.2f K %.2f, en soif %.2f" % tuple(LIM[x]/max(1,NL) for x in ('N','P','K','soif')))
    V = [m for m in PS.MORTS if m[4]=='perennial']; print("morts de faim ou desséchées, vivaces :", len(V), dict(Counter((m[3],m[2]) for m in V)))
    print("  dont au sec :", dict(Counter(m[0] for m in V if m[2]=='sec' or m[3]=='desséchée')))
    print("temps (ms/sem) :", {k: round(1000*v/N,1) for k,v in PS.G['t'].items()})

if SUI:
    mo = lambda v: sum(v)/len(v) if v else 0
    for j in sorted(JO.values(), key=lambda j: (j['k'], j['w0'])):
        p, h = j['p'], j['h']; print(f"SUIVI {j['k']} en {tuple(p.position)} née sem {j['w0']}, {'vivante' if p.is_alive else 'morte'} sem {h[-1][0]}, âge {p.age_weeks}")
        for a in range(0, len(h), 13):
            q = h[a:a+13]; print(f"    sem {q[0][0]:3d} (an {q[0][0]%52:2d}) bilan {sum(x[1] for x in q):+6.2f} lumière {mo([x[2] for x in q]):.2f} eau {mo([x[3] for x in q]):.2f} nut {mo([x[4] for x in q]):.2f} terre lasse {mo([x[5] for x in q]):.2f} feuillage {q[-1][6]:.2f} réserves {q[-1][7]:.2f} limite {Counter(x[8] for x in q).most_common(2)}")

if 'sonde' in sys.argv and not ref:
    print("SONDE naissances par voie", dict(VOIE))
    for k,z in sorted(SONDE.items()):
        n = z['n'] or 1; print(f"SONDE {k:12s} emises {z['emises']:.0f} posees {z['posees']:.0f} | " + " ".join(f"{x} {z[x]/n:.2f}" for x in ('lum','nu','derange','jeune','ph','temp','allelo')))
