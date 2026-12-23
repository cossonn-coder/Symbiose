import sys, math, time; sys.path.insert(0, sys.argv[1])
time.time = time.process_time                       # les minutes affichées sont du CPU
if "ref" not in sys.argv[4]:
    from plants import PLANT_CATALOGUE as P
    import sim.engine.mortalite as Mo, sim.mare_initiale as MI, sim.monde_complet as MC
    from fields import _hash_noise
    from fields.seedbank import grain_sauvage, deposer_grain_sauvage
    from sim.reproduction import find_father, heredite, child_expression, graine_fertile, recrue_par_fruits
    GR = 60.0
    for e,(m,rad,n) in dict(achillee=("rhizome",35,10),consoude=("rhizome",35,16),armoise=("rhizome",40,14),
            lierre=("rhizome",50,12),thym=("stolon",30,16),myrtille=("rhizome",35,16),sphaigne=("stolon",30,8)).items():
        c=P[e]; c.clonal_mode, c.clonal_radius_cm, c.clonal_interval = m, float(rad), n
    MI.SEMIS_MARE = [("aulne",0,3),("aulne",0,8),("sphaigne",10,4),("sphaigne",10,5),("sphaigne",9,3),("drosera",10,6),("drosera",9,7)]
    MC.PLACEMENTS = [("saule","NE",2,5) if x[0]=="saule" else x for x in MC.PLACEMENTS]
    NV = dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
    MC.PLACEMENTS = [(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
    for e,v in dict(sphaigne=-1.0,drosera=-0.8).items():
        P[e].genetique = {**(getattr(P[e],"genetique",None) or {}), "appetence_feuille": {"neutre": v}}
    from plants import physiologie as Ph; Ph.SURCHARGES["Sphagnum"]["photo_max"] = 3.0
    Su = sys.modules["sim.succession"]
    ol = Su._lever_grains_en_attente
    def lev(gs, tile, eco, *a, **k):
        SB = type(eco.seed_bank); on = SB.niche_index
        SB.niche_index = lambda self,r,c,l,rd,di,sm: on(self,r,c,l,min(1.0,eco.couverture_sol.at_plot(r,c)),di,sm)
        try: return ol(gs, tile, eco, *a, **k)
        finally: SB.niche_index = on
    Su._lever_grains_en_attente = lev
    mur = Mo.is_seed_bearing
    cible = lambda c: c.life_cycle=="perennial" and not hasattr(c,"age_curve") and c.archetype is None and not recrue_par_fruits(c) and graine_fertile(c)
    Mo.is_seed_bearing = lambda p: mur(p) and not cible(p.plant_class)
    orig = Mo.MortaliteMixin._reproduction
    def rep(self, tile, eco, week, *a, **k):
        seed = self.game_state.get("seed", 42)
        for p in list(tile.plants):
            c = p.plant_class
            if not p.is_alive or not cible(c) or not mur(p): continue
            fec = max(p.fecondation, .5) if c is P["violette"] else p.fecondation
            r0,c0 = p.position; n = GR*p.taux_graines()*fec
            n = int(n) + (_hash_noise(seed, week*71, r0, c0) < n-int(n))
            if not n: continue
            g,F = heredite(p, find_father(p, tile.plants, tile, eco, seed, week), seed, week); x = child_expression(p)
            for i in range(n):
                an = 2*math.pi*_hash_noise(seed, week*73, r0*1009+i, c0); d = 150*math.sqrt(_hash_noise(seed, week*79, r0*1009+i, c0))
                r,q = int((p.y_cm+d*math.sin(an))//50), int((p.x_cm+d*math.cos(an))//50)
                if tile.is_valid_plot(r,q): deposer_grain_sauvage(tile, r, q, grain_sauvage(c, g, x, "chute", week, None, None, F))
        return orig(self, tile, eco, week, *a, **k)
    Mo.MortaliteMixin._reproduction = rep
exec(compile(open(sys.argv[0].replace("proto2.py","diag187.py")).read(),"diag187","exec"))
