"""Prototype du sprint 1 : racines sans limite de tuile, denses au pied, partage simultané. Usage : essai_partage.py graine semaines avant|apres
`apres` se lance depuis une COPIE du moteur où la reproduction et la succession ne refusent plus un plot « racine déjà là »."""
import sys,time,statistics as st
from collections import Counter
from tools.profile_monde import _build_engine_full
import sim.engine.croissance as CR, sim.nutrition_plante as NP
from sim.engine.croissance import CroissanceMixin as C, facteur_transpiration
from fields.ecofields.uptake import *
from fields.ecofields.uptake import facteur_racinaire, myco_effectif, dispo, immobilise_n
from fields.ecofields.constants import *
from fields.ecofields.nutriments import equilibre_roche
s,sem,mode=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
en=_build_engine_full(s); T=en.tiles; EQT=equilibre_roche("terre")
CELL={}
for t in T:
    e=en._eco(t); e._o=(int(t.origin_y_cm//50),int(t.origin_x_cm//50)); e._eq=equilibre_roche(e.soil_type)
    assert t.origin_x_cm%50==0 and t.origin_y_cm%50==0
    for r in range(e.rows):
        for c in range(e.cols): CELL[(e._o[0]+r,e._o[1]+c)]=(e,r,c)
h=en.game_state["house"]
R0,R1=min(k[0] for k in CELL),max(k[0] for k in CELL); C0,C1=min(k[1] for k in CELL),max(k[1] for k in CELL)
HX=h.footprint_bounds
def maison(q): x,y=q[1]*50+25,q[0]*50+25; return HX[0]<=x<HX[2] and HX[1]<=y<HX[3]
HORS={}   # sol hors tuile : [eau,N,P,K] ; allée 0,4 x l'équilibre et plus sèche, ceinture 1 x [provisoire]
def hors(q):
    v=HORS.get(q)
    if v is None:
        al=R0<=q[0]<=R1 and C0<=q[1]<=C1; f=.4 if al else 1.
        v=HORS[q]=[1.,EQT[0]*f,EQT[1]*f,EQT[2]*f,f]
    return v
def racines(p,e):
    r=p.plant_class.root_radius_at(p); k=(p.x_cm,p.y_cm,r)
    if getattr(p,"_rk",None)!=k:
        L=[]
        for (a,b) in p.root_plots or [p.plot_foyer]:
            q=(e._o[0]+a,e._o[1]+b)
            if maison(q): continue
            d=((b*50+25-p.x_cm)**2+(a*50+25-p.y_cm)**2)**.5
            L.append((q,max(.05,1-d/max(r,50))))
        z=sum(w for _,w in L) or 1; p._rk,p._rl=k,[(q,w/z) for q,w in L]
    return p._rl
tps=[0.]
def partage(self,saison,wiy,demande):
    dem={}; besoins=[]; hm=st.mean(e.humidite.at_plot(r,c) for e,r,c in list(CELL.values())[::7])
    for v in HORS.values():
        v[0]=hm*(.7 if v[4]<1 else 1.)
        for i in (1,2,3): v[i]+=.03*max(0,EQT[i-1]*v[4]-v[i])
    loc={}
    for t in T:
        e=self._eco(t)
        for p in t.plants:
            if not p.is_alive: continue
            tr=1. if demande is None else facteur_transpiration(p,saison,wiy,demande); g=p.gene("mycorhization"); si=p.current_stage
            eau=UPTAKE["humidite"].get(si,0)*tr*(1-p.shade_memory*.2)*max(.5,1-p.drought_memory*.3)
            for q,w in racines(p,e):
                L=loc.get(q)
                if L is None:
                    if q in CELL:
                        x,r,c=CELL[q]; hu=x.humidite.at_plot(r,c); sg=x.structure_sol.at_plot(r,c)
                        ex=min(1,max(0,(hu-HUM_EXCES)/(3-HUM_EXCES))*(2-sg)); ph=x.ph.at_plot(r,c)
                        a=max(ASPHYXIE_UPTAKE_FLOOR,1-ex*ASPHYXIE_UPTAKE_MALUS)*(STRUCT_UPTAKE_MIN+(1-STRUCT_UPTAKE_MIN)*sg)
                        b=(1+min(1,x.microbiome.at_plot(r,c)/MICROBE_EFFECT_REF)*UPTAKE_MICRO_BONUS)*(1+EPAISSEUR_NPK_BONUS*min(1,x.epaisseur_sol.at_plot(r,c)/EPAISSEUR_NORM_REF))
                        L=(a,.5+.5*x.lumiere.at_plot(r,c),b*dispo(ph,"N"),b*dispo(ph,"P"),b*dispo(ph,"K"),x.mycelium.at_plot(r,c))
                    else: hors(q); L=(.8,1.,1.,1.,1.,0.)
                    loc[q]=L; dem[q]=[0.,0.,0.,0.]
                m=myco_effectif(L[5],g); k=w*L[0]*facteur_racinaire(p.root_herbivory_memory,p.plant_class.root_loss_tolerance_base,m)
                D=dem[q]; D[0]+=k*eau*L[1]; D[1]+=k*BESOIN["N"].get(si,0)*L[2]; D[2]+=k*BESOIN["P"].get(si,0)*L[3]*(1+MYCO_P_BONUS*m); D[3]+=k*BESOIN["K"].get(si,0)*L[4]
    for q,D in dem.items():       # une seule écriture par plot ; le partage entre plantes suit leur demande (proportionnelle à la densité)
        if q in CELL:
            x,r,c=CELL[q]; F=(x.humidite,x.n,x.p,x.k)
            for i,f in enumerate(F):
                s_=f.at_plot(r,c)-(immobilise_n(x.bois_fresh_at(r,c)) if i==1 else 0); f.add(r,c,-min(D[i],max(0,s_)))
        else:
            v=HORS[q]
            for i in range(4): v[i]=max(0,v[i]-D[i])
_sem=[-1]
def up(self,tile,eco,saison=None,week_in_year=None,demande=None):
    if _sem[0]==self.week: return []
    _sem[0]=self.week; a=time.process_time(); partage(self,saison,week_in_year,demande); tps[0]+=time.process_time()-a; return []
def nut(p,eco,roots=None):
    B={k:BESOIN[k].get(p.current_stage,0.) for k in "NPK"}
    if getattr(p.plant_class,"carnivore",False): B["N"]=0.
    bm=max(B.values())
    if bm<=0: return 1.,None
    X=[0.,0.,0.]; g=p.gene("mycorhization")
    for q,w in racines(p,eco):
        if q in CELL:
            x,r,c=CELL[q]; E=x._eq; v=(x.n.at_plot(r,c),x.p.at_plot(r,c)*(1+MYCO_P_BONUS*myco_effectif(x.mycelium.at_plot(r,c),g)),x.k.at_plot(r,c))
        else: E=EQT; v=hors(q)[1:4]
        for i in range(3): X[i]+=w*v[i]/E[i]
    s_,l=1.,None
    for i,k in enumerate("NPK"):
        if B[k]>0:
            z=1-B[k]/bm*(1-min(1,X[i]))
            if z<s_: s_,l=z,k
    r=min(1,s_/NP.NUTRITION_SEUIL_PLEIN)
    return (1.,None) if r>=1 else (NP.NUTRITION_PLANCHER+(1-NP.NUTRITION_PLANCHER)*r,l)
if mode=="apres":
    C._apply_uptake=up; CR.facteur_nutrition=lambda p,e,roots=None: nut(p,e)[0]; lim=nut
else:
    _u=C._apply_uptake
    def chrono(*a,**k):
        z=time.process_time(); o=_u(*a,**k); tps[0]+=time.process_time()-z; return o
    C._apply_uptake=chrono; lim=NP.nutrition_plante
ARB=("Aulne","Saule","Chêne","Sapin","Frêne","Pommier","Hêtre","Bouleau","Charme","Noyer","Figuier","Cerisier","Noisetier")
t0=time.process_time(); w0=0
for w in range(sem):
    en.tick_semaine()
    if (w+1)%52==0:
        L=[(p,en._eco(t)) for t in T for p in t.plants if p.is_alive]; A=[p for p,_ in L if p.plant_class.name in ARB]; dt=time.process_time()-t0
        cn=Counter(lim(p,e)[1] for p,e in L)
        print(f"{mode} g{s} an {(w+1)//52} | {len(L)} pl {len({p.plant_class.name for p,_ in L})} esp | arbres {len(A)} haut. moy {st.mean(p.current_height for p in A):.0f} cm vit {st.mean(p.vitalite for p in A):.2f} | vit herbes {st.mean([p.vitalite for p,_ in L if p.plant_class.name not in ARB] or [0]):.2f} | limités N {cn['N']/len(L):.2f} P {cn['P']/len(L):.2f} | tick {1000*dt/52:.0f} ms dont prélèvement {1000*tps[0]/52:.1f}",flush=True)
        t0=time.process_time(); tps[0]=0
print("ESP",sorted({p.plant_class.name for t in T for p in t.plants if p.is_alive}))
