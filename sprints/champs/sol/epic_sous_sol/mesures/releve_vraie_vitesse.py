"""Essai hors moteur livré (dossier 06, relève) : dix ans, automate éteint, monde `full`.
À lancer depuis une copie du moteur portant l'eau corrigée et la tourbe (commit 7a3bf107 +
`sprints/champs/eau/sprint_eau_du_sol/mesures/prototype.diff`) :  python3 -B releve_vraie_vitesse.py <graine> <semaines> [ref]
`ref` : ce même moteur sans rien changer. `graines=15` : moins de graines par pied (60 sinon). `lasse` : la terre se lasse d'une
espèce là où elle pousse (pleine en deux ans, moitié oubliée en deux ans) et ses graines et pousses y prennent d'autant moins.
Brouillon de mesure, pas du code à reprendre tel quel.
Ce que l'essai change :
 - une graine lève selon la couverture au sol (tapis bas), plus selon les racines voisines ;
 - les vivaces sèment de vraies graines en automne, au lieu d'une recrue par an ;
 - les touffes traçantes avancent par leur bord, une fois par an, au printemps, à leur vraie vitesse : une pousse de moins d'un
   an n'en fait pas d'autre, et aucune pousse ne sort là où la même espèce occupe déjà la place."""
import sys, math, time; sys.path.insert(0, '.')
from collections import Counter, defaultdict
seed, N, ref, lasse = int(sys.argv[1]), int(sys.argv[2]), 'ref' in sys.argv, 'lasse' in sys.argv
from plants import PLANT_CATALOGUE as P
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
LASSE = defaultdict(float)      # (tuile, espèce, parcelle) -> lassitude de la terre, de 0 à 1
if not ref:
    NV = dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
    MC.PLACEMENTS = [(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
    cles = {P[k]: k for k in VITESSE}
    for k in VITESSE: P[k].clonal_mode = "none"
    ol = Su._lever_grains_en_attente
    def lever(gs, tile, eco, *a, **k):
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
            if not p.is_alive or not cible(c) or not mur(p): continue
            fec = max(p.fecondation, .5) if c is P["violette"] else p.fecondation   # fleurs fermées de la violette : sans insecte
            r0,c0 = p.position; n = GRAINES*p.taux_graines()*fec
            n = int(n) + (_hash_noise(seed, week*71, r0, c0) < n-int(n))
            if not n: continue
            g,F = heredite(p, find_father(p, tile.plants, tile, eco, seed, week), seed, week); x = child_expression(p)
            for i in range(n):
                an = 2*math.pi*_hash_noise(seed, week*73, r0*1009+i, c0); d = 150*math.sqrt(_hash_noise(seed, week*79, r0*1009+i, c0))
                r,q = int((p.y_cm+d*math.sin(an))//50), int((p.x_cm+d*math.cos(an))//50)
                if lasse and _hash_noise(seed, week*101, r0*1009+i, c0) < LASSE.get((tile.tile_id, c, (r,q)), 0.0): continue
                if tile.is_valid_plot(r,q): deposer_grain_sauvage(tile, r, q, grain_sauvage(c, g, x, "chute", week, None, None, F))
        return orig(self, tile, eco, week, *a, **k)
    Mo.MortaliteMixin._reproduction = rep
    er = Bo.emettre_ramets
    def touffes(tile, eco, sd, week):
        log = er(tile, eco, sd, week)
        s = wiy_de(week)
        if not 1 <= s <= 13: return log                       # printemps seulement
        for m in list(tile.plants):
            k = cles.get(m.plant_class)
            if k is None or not m.is_alive or m.age_weeks < 40: continue
            r, c = m.position; h = lambda n: _hash_noise(sd, week//52*n, int(m.y_cm), int(m.x_cm))
            if 1 + int(13*h(83)) != s: continue               # une seule semaine par an, propre à chaque touffe
            v = VITESSE[k]*m.gene("vigueur_clonale"); pas = max(PAS, v)
            if h(89) >= v/pas or m.feuillage < .3: continue
            an = 2*math.pi*h(97); x, y = m.x_cm+pas*math.cos(an), m.y_cm+pas*math.sin(an)
            tr, tc = Cl._plot_of(x, y)
            if not tile.is_valid_plot(tr, tc) or eco.couverture_sol.at_plot(tr, tc) >= Cl.COUVERTURE_SATURATION: continue
            if lasse and h(103) < LASSE.get((tile.tile_id, m.plant_class, (tr,tc)), 0.0): continue
            if any(q.is_alive and q.plant_class is m.plant_class and math.hypot(q.x_cm-x, q.y_cm-y) < .8*PAS for q in tile.plants): continue
            f = tile.add_plant(m.plant_class, tr, tc)
            if f is None: continue
            f.genes, f.F, f.form_seed, f.x_cm, f.y_cm = dict(m.genes), m.F, m.form_seed, x, y
            f.expression.update(m.expression); touffes.n[k] += 1
        return log
    touffes.n = Counter(); Bo.emettre_ramets = touffes
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
s = SimServer(); assert s.cmd_init({"config":"full","seed":seed}).get("ok"); g = s.engine.game_state
viv = lambda p: getattr(p.plant_class,'life_cycle','perennial') == 'perennial'
tous = lambda: {id(p):(p,_cle(p),t.tile_id) for t in g["tiles"] for p in t.plants if p.is_alive}
cur = tous(); garde = dict(cur); dep = sorted({k for p,k,_ in cur.values() if viv(p)}); nes = Counter(); traj = defaultdict(list); ms = []
t0 = time.process_time()
for w in range(N):
    a = time.process_time(); s.cmd_step_week({}); ms.append(1000*(time.process_time()-a))
    ap = tous()
    if lasse:
        for x in list(LASSE):
            LASSE[x] *= .5**(1/104)
            if LASSE[x] < .01: del LASSE[x]
        for x in {(t, p.plant_class, pl) for p,k,t in ap.values() for pl in (*p.foliar_plots, p.position)}: LASSE[x] = min(1.0, LASSE[x] + 1/104)
    for i,(p,k,t) in ap.items():
        if i not in garde: nes[k] += 1; garde[i] = (p,k,t)
    if w%52 == 51:
        c = Counter(k for _,k,_ in ap.values())
        for k in dep: traj[k].append(c[k])
fin = tous(); c = Counter(k for _,k,_ in fin.values())
print(f"graine {seed} {'référence' if ref else f'vraie vitesse, graines {GRAINES:.0f}, terre qui se lasse {lasse}'} : {N//52} ans, plantes {sum(c.values())}, vivaces posées encore là {sum(k in c for k in dep)} sur {len(dep)}, "
      f"CPU {(time.process_time()-t0)/60:.1f} min, semaine médiane an 5 {sorted(ms[208:260])[26] if N>=260 else 0:.0f} ms, dernier an {sorted(ms[-52:])[26]:.0f} ms")
print("disparues :", ', '.join(k for k in dep if k not in c)); print("les plus nombreuses :", c.most_common(8))
for k in dep: print(f"  {k:12s} nées {nes[k]:4d}  chaque année {traj[k]}")
for k in ('bambou','ortie','achillee'):
    print(k, 'tuiles', dict(Counter(t for p,q,t in fin.values() if q==k)), 'parcelles couvertes', len({(t,pl) for p,q,t in fin.values() if q==k for pl in p.foliar_plots}))
if not ref: print("touffes nées", dict(touffes.n))
