# Maquette « jardin full » dans le style cible (Paint : pixel qui grossit + détails par palier).
import json, math, sys
sys.path.insert(0,'/tmp/claude-1000/s/546510303680/scratchpad/maquettes')
from png import ecrire
H=lambda s: tuple(int(s[i:i+2],16) for i in (0,2,4))
K=H('2e3038')
F={0.5:1,1:1,2:2,4:2,8:2,16:3,32:4}
SECT={"NO":("argile",11,11,0,0),"N":("terre",11,16,600,0),"NE":("sable",11,11,1450,0),"O":("terre",16,11,0,600),
"E":("argile",16,11,1450,600),"SO":("sable",11,11,0,1450),"S":("terre",11,16,600,1450),"SE":("argile",11,11,1450,1450)}
SOLS={'terre':[H('5a4030'),H('836556'),H('967961'),H('b39d85')],'argile':[H('5a4030'),H('836556'),H('8a3f26'),H('c77137')],
'sable':[H('918a72'),H('c9c29a'),H('e3dbb3'),H('f5edc6')]}
PRE=[H('2f5139'),H('44703f'),H('5f8a47'),H('709354'),H('82ac5a'),H('a6c56e')]
GRAN=[H('5a616c'),H('8a8e93'),H('b5b0a2'),H('f2efe6')]; GRAV=[H('836556'),H('918a72'),H('b5b0a2'),H('c9c29a')]
BARK=[H('33261f'),H('5a4030'),H('836556'),H('967961')]
R_ARB=[H('1c3328'),H('2f5139'),H('44703f'),H('5f8a47'),H('82ac5a')]
R_HER=[H('2f5139'),H('44703f'),H('5f8a47'),H('82ac5a'),H('a6c56e')]
R_BAM=[H('44703f'),H('5f8a47'),H('82ac5a'),H('a6c56e'),H('d2d3a0')]
R_GLA=[H('3f4550'),H('5a616c'),H('709354'),H('8a8e93'),H('b5b0a2')]
FLEUR={'Sunflower':(H('e6c24a'),H('5a4030'),20),'Basil':(H('f2efe6'),None,3),'Phacelia':(H('7c5cb0'),None,4),
'Yarrow':(H('f2efe6'),None,6),'Clover':(H('f2efe6'),H('de8ab0'),2),'BursaPastoris':(H('f2efe6'),None,2),
'Borage':(H('5f94b8'),None,3),'Comfrey':(H('7c5cb0'),None,3),'Pepper':(H('f2efe6'),None,2),'Molene':(H('e6c24a'),None,4),
'Taraxacum':(H('e6c24a'),None,4),'Lavender':(H('7c5cb0'),None,3),'Thyme':(H('de8ab0'),None,2),'Mustard':(H('e6c24a'),None,3),
'Dactyle':(H('c9c29a'),None,4),'FetuqueRouge':(H('a8462c'),None,3),'Wheat':(H('e3dbb3'),None,5),'Rye':(H('e3dbb3'),None,5)}
FEU={'Alder':(7,.46),'AppleTree':(7,.36),'OakTree':(9,.34),'BeechTree':(8,.36),'BirchTree':(5,.4),'CherryTree':(9,.3),
'HazelTree':(9,.44),'WalnutTree':(10,.3),'Willow':(9,.14),'FirTree':(2.5,.2),'HornbeamTree':(8,.34),'Fig':(14,.46),
'RunningBamboo':(14,.12),'Sunflower':(16,.42),'Tomato':(8,.34),'Pepper':(6,.3),'Bean':(9,.4),'Zucchini':(20,.46),
'Clover':(2.5,.45),'Basil':(5,.36),'Strawberry':(6,.42),'Raspberry':(7,.34)}
def hsh(*a):
    h=2166136261
    for v in a: h=((h^(int(v)&0xffffffff))*16777619)&0xffffffff
    return h
def rnd(*a): return (hsh(*a)%10007)/10007.0

class Vue:
    def __init__(s,z,cx,cy):
        s.z=z; s.f=F[z]; s.a=z/s.f; s.W=960//s.f; s.H=540//s.f; s.dens=0.39*s.a
        s.OX=s.W/2-(cx-cy)*0.39*s.a; s.OY=s.H/2-(cx+cy)*0.195*s.a
        s.img=[[None]*s.W for _ in range(s.H)]; s.dep=[[-1e9]*s.W for _ in range(s.H)]
    def proj(s,x,y,zc): return ((x-y)*0.39*s.a+s.OX, (x+y)*0.195*s.a-zc*0.39*s.a+s.OY)
    def inv(s,X,Y):
        u=(X-s.OX)/(0.39*s.a); v=(Y-s.OY)/(0.195*s.a); return ((u+v)/2,(v-u)/2)
    def vis(s,size_cm,mini=2): return size_cm*s.dens>=mini

# ---------------- SOL ----------------
def tuile_de(x,y):
    for k,(so,r,c,ox,oy) in SECT.items():
        if ox<=x<ox+c*50 and oy<=y<oy+r*50: return k,so
    return None,None
def tache(v,x,y,cell,prob,size,seed,ramp_idx):
    """détail ponctuel (motte, caillou…) dont la taille-monde est fixe : n'apparaît que s'il fait ≥2 px de dessin."""
    if not v.vis(size): return None
    cx0=math.floor(x/cell); cy0=math.floor(y/cell)
    for i in (cx0-1,cx0,cx0+1):
        for j in (cy0-1,cy0,cy0+1):
            if rnd(i,j,seed)>prob: continue
            fx=(i+rnd(i,j,seed,1))*cell; fy=(j+rnd(i,j,seed,2))*cell
            dx=(x-fx); dy=(y-fy)
            # en pixels de dessin, repère écran (iso) : X=(dx-dy), Y=(dx+dy)/2
            X=(dx-dy)*v.dens; Y=(dx+dy)*0.5*v.dens; r=size*v.dens/2
            if (X/r)**2+(Y/(r*0.7))**2<=1:
                return ramp_idx[2] if (Y< -r*0.25 and X<r*0.3) else (ramp_idx[0] if Y>r*0.25 else ramp_idx[1])
    return None
def sol(v):
    for Y in range(v.H):
        for X in range(v.W):
            x,y=v.inv(X+0.5,Y+0.5)
            if not(0<=x<2000 and 0<=y<2000):           # ceinture : prairie
                c=PRE[2] if rnd(math.floor(x/30),math.floor(y/30),5)<0.6 else PRE[3]
                t=tache(v,x,y,9,0.5,6,11,(PRE[0],PRE[1],PRE[4]))
                c=t or c
                t=tache(v,x,y,14,0.12,2,12,(H('e3dbb3'),H('f2efe6'),H('e6c24a'))); c=t or c
            elif 600<=x<1400 and 600<=y<1400: c=SOLS['terre'][1]
            else:
                k,so=tuile_de(x,y)
                if k:
                    R=SOLS[so]; c=R[2] if rnd(math.floor(x/25),math.floor(y/25),7)<0.55 else R[1]
                    t=tache(v,x,y,10,0.35,4+2*rnd(math.floor(x/10),math.floor(y/10),5),21,(R[0],R[1],R[3])); c=t or c
                    t=tache(v,x,y,12,0.18,2.5,22,(GRAN[0],GRAN[1],GRAN[3])); c=t or c
                    t=tache(v,x,y,5,0.25,1.0,23,(R[0],R[0],R[3])); c=t or c
                    t=tache(v,x,y,7,0.12,0.7,24,(GRAN[0],GRAN[2],GRAN[3])); c=t or c
                else:   # chemin : dalles 40 cm dans du gravier
                    c=GRAV[1] if rnd(math.floor(x/8),math.floor(y/8),3)<0.5 else GRAV[2]
                    t=tache(v,x,y,2.2,0.55,1.6,31,(GRAV[0],GRAV[1],GRAV[3])); c=t or c
                    px=x%50; py=y%50
                    if 5<=px<45 and 5<=py<45:
                        e=1.6/v.dens
                        c=GRAN[1]
                        if px<5+e or py<5+e: c=GRAN[2]
                        if px>=45-e or py>=45-e: c=GRAN[0]
                        if v.vis(3) and rnd(math.floor(x/50),math.floor(y/50),9)<0.3 and abs((px-py)-rnd(math.floor(x/50),math.floor(y/50))*20)<e*0.7 and 12<px<38: c=GRAN[0]
                        if v.vis(8) and rnd(math.floor(x/50),math.floor(y/50),6)<0.25 and abs(px-(10+rnd(math.floor(x/50),math.floor(y/50),2)*20))**2+abs(py-30)**2<(2.5 if v.vis(12) else 0)**2: c=H('918a72')
            v.img[Y][X]=c

# ---------------- MAISON ----------------
def pierre(v,u,zc,seed):
    """moellons : u le long du mur, zc la hauteur (cm). Renvoie une couleur."""
    row=0; zz=0
    while True:
        hc=12+hsh(row,seed)%7
        if zz+hc>zc: break
        zz+=hc; row+=1
    ucm=u+(hsh(row,3,seed)%20); k=0; uu=0
    while True:
        l=18+hsh(row,k,seed)%15
        if uu+l>ucm: break
        uu+=l; k+=1
    jt=max(1.5,1/v.dens)
    lu=ucm-uu; lz=zc-zz; l=18+hsh(row,k,seed)%15
    if lu>l-jt or lz>hc-jt:
        return H('c9c29a') if lz>hc-jt and lu<=l-jt else H('e3dbb3')
    ram=[(H('3f4550'),H('5a616c'),H('8a8e93')),(H('836556'),H('918a72'),H('b5b0a2')),(H('5a616c'),H('8a8e93'),H('b5b0a2'))][hsh(row,k,9,seed)%3]
    e=1/v.dens
    if lz>hc-jt-e or lu<e: c=ram[2]
    elif lz<e or lu>l-jt-e: c=ram[0]
    else: c=ram[1]
    if v.vis(10) and hsh(row,k,5)%4==0 and abs(lu-l/2-math.sin(lz*0.8)*1.2)<0.6/v.dens*1.0 and lz>3: c=ram[0]
    if v.vis(16) and hsh(row,k,4)%3==0 and (lu-l*0.25)**2+(lz-hc*0.5)**2<9: c=H('d2d3a0') if (lu-l*0.25)**2+(lz-hc*0.5)**2>3 else H('a6c56e')
    return c
def ouverture(v,u,zc,face):
    """porte / fenêtres : renvoie couleur ou None."""
    ops=[(330,430,0,215,'porte'),(100,200,110,230,'fen'),(600,700,110,230,'fen')] if face=='S' else [(350,450,110,230,'fen')]
    e=1.2/v.dens
    for (u0,u1,z0,z1,t) in ops:
        if u0-10<=u<u1+10 and z0-10<=zc<z1+10:
            if not(u0<=u<u1 and z0<=zc<z1): return H('f2efe6') if zc>=z1 or u<u0 else H('b5b0a2')
            if t=='porte':
                if v.vis(8) and abs(u-(u1-18))<3 and abs(zc-100)<3: return H('e6c24a')
                pl=(u-u0)%20
                return H('33261f') if pl<e else (H('836556') if pl<10 else H('5a4030'))
            bx=(u-u0)%50; bz=(zc-z0)%40
            if bx<e*1.5 or bz<e*1.5 or u-u0<e*2 or zc-z0<e*2: return H('5a4030')
            return H('35617f') if (bx+bz*0.6)<16 else H('2e3038')
    return None
def maison(v):
    spr={}
    for Y in range(v.H):
        for X in range(v.W):
            best=None
            # face sud y=1400
            x=(X+0.5-v.OX)/(0.39*v.a)+1400
            if 600<=x<1400:
                zc=((x+1400)*0.195*v.a+v.OY-(Y+0.5))/(0.39*v.a)
                if 0<=zc<350:
                    c=ouverture(v,x-600,zc,'S') or pierre(v,x-600,zc,1); best=(x+1400,c)
            # face est x=1400 (pignon)
            y=1400-(X+0.5-v.OX)/(0.39*v.a)
            if 600<=y<1400:
                zc=((1400+y)*0.195*v.a+v.OY-(Y+0.5))/(0.39*v.a)
                zmax=350+250*(1-abs(y-1000)/400)
                if 0<=zc<zmax and (best is None or 1400+y>best[0]):
                    c=ouverture(v,y-600,zc,'E') or pierre(v,y-600,zc,2)
                    c=tuple(int(q*0.82) for q in c); best=(1400+y,c)
            # toit sud : y=1420-t*420, z=350+t*250 (débord 20 cm)
            # écran : X=(x-y)*k+OX ; Y=(x+y)*k/2 - z*k + OY  -> résoudre t pour x donné
            k=0.39*v.a
            for _ in (0,):
                # inconnues x,t : X-OX = (x-(1420-420t))k ; Y-OY=(x+1420-420t)k/2-(350+250t)k
                A=(X+0.5-v.OX)/k; B=(Y+0.5-v.OY)/k
                # x = A+1420-420t ; B=(A+2840-840t)/2-350-250t = A/2+1420-420t-350-250t
                t=(A/2+1070-B)/670; x=A+1420-420*t
                if 0<=t<=1 and 590<=x<1410:
                    yv=1420-420*t; d=x+yv
                    if best is None or d>best[0]:
                        s=t*420; rowh=22; r=int(s//rowh); ls=s-r*rowh
                        off=(r%2)*14; w=(x+off)%28
                        e=1.2/v.dens
                        c=H('5a616c')
                        if ls<e: c=H('3f4550')
                        elif ls>rowh-e*1.5: c=H('8a8e93')
                        if w<e*0.8 and v.vis(6): c=H('3f4550')
                        if t>0.985: c=H('2e3038')
                        best=(d,c)
            if best: spr[(X,Y)]=best
    poser(v,spr,contour=True)
def poser(v,spr,contour=True,depth=None):
    if contour:
        add={}
        for (X,Y) in spr:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                q=(X+dx,Y+dy)
                if q not in spr and q not in add: add[q]=(spr[(X,Y)][0] if depth is None else depth,K)
        spr=dict(spr); spr.update(add)
    for (X,Y),(d,c) in spr.items():
        if depth is not None: d=depth
        if 0<=X<v.W and 0<=Y<v.H and d>=v.dep[Y][X]:
            v.dep[Y][X]=d; v.img[Y][X]=c

# ---------------- PLANTES ----------------
def feuille(spr,own,oid,px,py,ang,L,wf,R):
    if L<1.3:
        spr[(int(px),int(py))]=R[2]; own[(int(px),int(py))]=oid; return
    if L<2.6:
        for q,c in (((int(px),int(py)),R[3]),((int(px)+1,int(py)),R[2]),((int(px),int(py)+1),R[1])):
            spr[q]=c; own[q]=oid
        return
    ca,sa=math.cos(ang),math.sin(ang); Rr=int(L)+2
    for y in range(int(py)-Rr,int(py)+Rr+1):
        for x in range(int(px)-Rr,int(px)+Rr+1):
            dx,dy=x+0.5-px,y+0.5-py; u=dx*ca+dy*sa; vv=-dx*sa+dy*ca; s=u/L
            if s<0 or s>1: continue
            hw=wf*L*math.sqrt(max(0,1-((s-0.6)/0.6)**2))
            if abs(vv)>hw+0.2: continue
            if L>=24 and abs(abs(vv)-hw)<0.7 and int(s*L)%3==0: continue
            vn=vv/max(hw,0.5)
            c=R[3] if vv<0 else R[2]
            if (dx+dy)<-L*0.25 and vv<0: c=R[4]
            if vn>0.7: c=R[1]
            if L>=9 and abs(vv)<0.55 and s<0.95: c=R[4]
            if L>=16 and abs(vv)>1 and abs(vn)<0.8 and (s*L-abs(vv)*0.9)%(L/5.5)<1: c=R[4] if vv<0 else R[3]
            spr[(x,y)]=c; own[(x,y)]=oid
def trait(spr,own,a,b,ep,R):
    (x0,y0),(x1,y1)=a,b; n=int(max(abs(x1-x0),abs(y1-y0)))+1
    for i in range(n+1):
        t=i/n; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        for j in range(ep):
            q=(int(x-ep/2+j+0.5),int(y))
            spr[q]=R[3] if (j==0 and ep>2) else (R[0] if j==ep-1 and ep>1 else R[2 if ep<=2 else 1]); own[q]=-1
def plante(v,p,ox,oy):
    sp=p['species']; L,wf=FEU.get(sp,(5,.32)); R=R_ARB if len(p['segments'])>3 and sp not in ('Tomato','Bean','Zucchini','Strawberry','Lavender','Thyme') else R_HER
    if sp=='RunningBamboo': R=R_BAM
    if sp in ('Lavender','Thyme','Yarrow','Mugwort'): R=R_GLA
    spr={}; own={}; feuilles=[]; segs=p['segments']; Lp=L*v.dens
    bx,by=p['x_cm']+ox,p['y_cm']+oy
    def P(x,y,z): return v.proj(x+ox,y+oy,z)
    if len(segs)>3:
        thmax=max(sg['thickness_cm'] for sg in segs)
        for i,sg in enumerate(segs):
            b=sg['base']; d=sg['dir']; l=sg['length_cm']; e=[b[0]+d[0]*l,b[1]+d[1]*l,b[2]+d[2]*l]
            th=sg['thickness_cm']
            if th>=0.8 or L<4: trait(spr,own,P(*b),P(*e),max(1,round(th*v.dens)),BARK)
            if th<max(2.2,0.3*thmax) and sg['base'][2]>40:
                n=max(3,round(l/(0.8 if L<4 else 1.1)))
                for k in range(n):
                    rr=30 if len(segs)>20 else 8
                    fx=e[0]+(rnd(i,k,1)-0.5)*rr*2; fy=e[1]+(rnd(i,k,2)-0.5)*rr*2; fz=e[2]+(rnd(i,k,3)-0.4)*rr*1.6
                    feuilles.append((fx+fy+fz*0.3,fx,fy,fz,rnd(i,k,4)*6.28))
    else:
        h=max(2,p['height_cm']); sil=p['silhouette']
        if sil=='tapis':
            rad=max(6,min(25,h*1.2))
            for k in range(int(rad*rad/(L*L)*1.6)+2):
                a=rnd(bx,k,1)*6.28; r=rad*math.sqrt(rnd(bx,k,2))
                feuilles.append((0,bx-ox+math.cos(a)*r,by-oy+math.sin(a)*r,1+rnd(k,3)*2,rnd(bx,k,4)*6.28))
        elif sil=='rosette':
            for k in range(9):
                a=k*0.7+rnd(bx,k)*0.5; r=L*0.5
                feuilles.append((0,bx-ox+math.cos(a)*r,by-oy+math.sin(a)*r,1,a))
        else:
            nt=1 if sp in ('Sunflower','RunningBamboo','Hemp','Molene') else (5 if sil=='touffe' else 2)
            for t in range(nt):
                a=rnd(bx,t,7)*6.28; sx=math.cos(a)*h*0.12*(nt>1); sy=math.sin(a)*h*0.12*(nt>1)
                b=(bx-ox,by-oy,0); e=(bx-ox+sx,by-oy+sy,h)
                trait(spr,own,P(*b),P(*e),max(1,round((2 if sp=='Sunflower' else 0.6)*v.dens)),[R[0],R[1],R[2],R[3]])
                n=max(2,int(h/(L*0.8)/max(1,nt/2)))
                for k in range(n):
                    tt=0.15+0.8*k/n if sp!='RunningBamboo' else 0.45+0.55*k/n
                    side=(-1)**k
                    fx=b[0]+sx*tt+side*L*0.3*math.cos(a+1.5); fy=b[1]+sy*tt+side*L*0.3*math.sin(a+1.5)
                    feuilles.append((0,fx,fy,h*tt,(0.4 if side>0 else 2.7)+rnd(bx,t,k)*0.6))
    feuilles.sort()
    for idx,(_,fx,fy,fz,ang) in enumerate(feuilles):
        X,Y=P(fx,fy,fz); feuille(spr,own,idx,X,Y,ang,Lp,wf,R)
    # fruits / fleurs
    if sp in FLEUR and (p['floraison']>0.3 or sp=='Sunflower'):
        col,cc,sz=FLEUR[sp]; h=p['height_cm']; n=1 if sp=='Sunflower' else max(2,int(h/12))
        for k in range(n):
            fx=bx-ox+(rnd(bx,k,9)-0.5)*min(30,h*0.5); fy=by-oy+(rnd(bx,k,8)-0.5)*min(30,h*0.5); fz=h*(1.0 if sp=='Sunflower' else 0.7+0.3*rnd(k,bx))
            if p['silhouette']=='tapis': fz=4
            X,Y=P(fx,fy,fz); r=max(0.6,sz*v.dens/2)
            for yy in range(int(Y-r)-1,int(Y+r)+2):
                for xx in range(int(X-r)-1,int(X+r)+2):
                    dd=((xx+0.5-X)/r)**2+((yy+0.5-Y)/r)**2
                    if dd<=1:
                        c=col
                        if cc is not None and dd<0.30 and r>=2: c=cc
                        elif r>=3 and cc is not None and dd>0.75 and int(math.atan2(yy-Y,xx-X)*8/3.1416)%2: continue
                        elif r>=2 and (xx-X)+(yy-Y)<-r*0.6 and dd>0.4: c=H('e8a060') if cc is not None else (H('f5edc6') if col!=H('7c5cb0') else H('de8ab0'))
                        spr[(xx,yy)]=c; own[(xx,yy)]=-2
    if sp=='Tomato' or (sp=='AppleTree'):
        for k,fr in enumerate(p.get('fruits',[])[:12] if sp=='AppleTree' else range(3)):
            sg=segs[fr['segment']] if sp=='AppleTree' else segs[-1]
            b=sg['base']; X,Y=P(b[0]+(rnd(k,1)-0.5)*20,b[1]+(rnd(k,2)-0.5)*20,b[2]-5-rnd(k,3)*10)
            r=max(0.6,(6 if sp=='AppleTree' else 4)*v.dens/2)
            for yy in range(int(Y-r),int(Y+r)+1):
                for xx in range(int(X-r),int(X+r)+1):
                    if ((xx+0.5-X)/r)**2+((yy+0.5-Y)/r)**2<=1:
                        spr[(xx,yy)]=H('e8a060') if (xx-X)+(yy-Y)<-r*0.6 else (H('b8323a') if sp=='Tomato' else H('82ac5a')); own[(xx,yy)]=-3
    # lignes internes (feuille sur feuille) puis contour noir
    out={}
    for q,c in spr.items():
        out[q]=c
    for (x,y),c in spr.items():
        for dx,dy in ((1,0),(0,1)):
            q=(x+dx,y+dy)
            if q in spr and own[q]>=0 and own[(x,y)]>=0 and own[q]!=own[(x,y)] and Lp>=5:
                out[q if own[q]<own[(x,y)] else (x,y)]=R[0]
    d=bx+by
    poser(v,{q:(d,c) for q,c in out.items()},contour=True,depth=d)

def champignon(v,x,y,cap_cm,col,dark,pied,verr,d):
    W=max(2,round(cap_cm*v.dens)); X0,Y0=v.proj(x,y,0); g={}
    hc=max(1,round(W*0.45)); cx=W/2; HL=H('c77137') if verr else H('e8a060')
    for yy in range(hc):
        t=(yy+0.5)/hc; hw=W/2*math.sqrt(max(0,1-(1-t)**2))+0.3
        for xx in range(W):
            nx=(xx+0.5-cx)/(W/2)
            if abs(xx+0.5-cx)<=hw:
                sc=-nx*0.6+(1-t)*0.7
                g[(xx,yy)]=dark if (yy==hc-1 or nx>0.6) else (HL if sc>(0.75 if W<20 else 0.95) and W>=8 else col)
    if verr:
        n=min(8,max(1,W//4)); s=max(1,W//14)
        for (vx,vy) in [(-0.3,0.35),(0.3,0.2),(0.05,0.68),(-0.62,0.75),(0.58,0.62),(-0.05,0.05),(0.75,0.35),(-0.35,0.95)][:n]:
            x0=round(cx+vx*W/2*0.8-s/2); y0=round(vy*(hc-1.5))
            for i in range(s):
                for j in range(s):
                    if s>=3 and i in (0,s-1) and j in (0,s-1): continue
                    if (x0+i,y0+j) in g and y0+j<hc-1: g[(x0+i,y0+j)]=H('f2efe6') if (s<3 or i+j<s+1) else H('b5b0a2')
            if W>=25 and (x0+s,y0+s) in g and y0+s<hc-1: g[(x0+s,y0+s)]=dark
    yy=hc
    if W>=14:
        for xx in range(round(W*0.08),W-round(W*0.08)): g[(xx,yy)]=H('8a8e93') if (W>=25 and xx%2==0) else H('b5b0a2')
        yy+=1
    ws=max(1,round(W*0.26)); hs=max(1,round(W*0.45)); x0=round(cx-ws/2)
    for j in range(hs):
        for i in range(ws):
            c=H('b5b0a2') if (i==ws-1 and ws>1) else pied
            if W>=40 and i==1 and j%3==1: c=H('b5b0a2')
            g[(x0+i,yy+j)]=c
        if W>=14 and verr and j==max(1,hs//4): g[(x0-1,yy+j)]=H('b5b0a2'); g[(x0+ws,yy+j)]=H('b5b0a2')
    if W>=14 and verr:
        yb=yy+hs
        for i in range(-1,ws+1): g[(x0+i,yb)]=H('b5b0a2')
        if W>=25: g[(x0-2,yb)]=H('b5b0a2'); g[(x0+ws+1,yb)]=H('8a8e93')
    hh=max(b for a,b in g)+1
    o={(int(X0)-W//2+a,int(Y0)-hh+b):(d,c) for (a,b),c in g.items()}
    poser(v,o,contour=True,depth=d)

def rendre(z,snap,cx,cy,out):
    v=Vue(z,cx,cy); sol(v); maison(v)
    items=[]
    for p in snap['plants']:
        so,r,c,ox,oy=SECT[p['tile']]; items.append((p['x_cm']+ox+p['y_cm']+oy,'p',p,ox,oy))
    for t,lst in snap['carpophores'].items():
        so,r,c,ox,oy=SECT[t]
        for (row,col,fx,fy,dd,_,esp,i) in lst:
            x=ox+col*50+fx*50; y=oy+row*50+fy*50
            for k in range(3): items.append((x+y+k,'h',(x+k*4-4,y+(k%2)*4),0,0))
    for (x,y) in ((1000,1495),(1014,1512),(988,1520)): items.append((x+y,'a',(x,y),0,0))
    items.sort(key=lambda t:t[0])
    for d,kind,o,ox,oy in items:
        # élague hors vue (marge)
        X,Y=v.proj(*(o['x_cm']+ox,o['y_cm']+oy,0) if kind=='p' else (o[0],o[1],0))
        if not(-v.W*0.6<X<v.W*1.6 and -v.H*0.2<Y<v.H*2.5): continue
        if kind=='p': plante(v,o,ox,oy)
        elif kind=='h': champignon(v,o[0],o[1],12,H('c77137'),H('8a3f26'),H('e3dbb3'),0,d)   # hypholome (×3)
        else: champignon(v,o[0],o[1],30,H('b8323a'),H('8a3f26'),H('f2efe6'),5,d)            # amanite synthétique (×3)
    S=2*v.f; img=[]
    for row in v.img:
        line=[]
        for c in row: line.extend([c or (0,0,0)]*S)
        for _ in range(S): img.append(line)
    ecrire(out,img)

if __name__=='__main__':
    snap=json.load(open('/tmp/claude-1000/s/546510303680/scratchpad/maquettes/snap.json')); snap=snap.get('snapshot',snap)
    zs=[float(a) if '.' in a else int(a) for a in sys.argv[1:]] or [0.5,1,2,4,8,16,32]
    for z in zs:
        rendre(z,snap,1000,1500,'/tmp/claude-1000/s/546510303680/scratchpad/maquettes/jardin_x%s.png'%str(z).replace('.','_'))
        print('ok',z,flush=True)
