# Maquette v2 : volume (modelé 5 tons + tramage ordonné aux seules transitions) + textures partout.
import json, math, sys
sys.path.insert(0,'/tmp/claude-1000/s/546510303680/scratchpad/maquettes')
import jardin as J
from jardin import H, hsh, rnd, K, SECT, poser, ecrire
J.F.update({0.5:1,1:1,2:2,4:2,8:2,16:2,32:2})
LUM=(-0.5,-0.62,0.6); n_=math.sqrt(sum(c*c for c in LUM)); LUM=tuple(c/n_ for c in LUM)
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def rp(*hx): return [H(h) for h in hx]
R_ECO=rp('33261f','5a4030','836556','967961','b39d85')
R_ARB=rp('1c3328','2f5139','44703f','5f8a47','82ac5a','a6c56e')
R_HER=rp('2f5139','44703f','5f8a47','82ac5a','a6c56e','d2d3a0')
R_BAM=rp('44703f','5f8a47','709354','82ac5a','a6c56e','d2d3a0')
R_GLA=rp('2f5139','5a616c','709354','8a8e93','b5b0a2','d2d3a0')
R_ROU=rp('5a4030','8a3f26','a8462c','b8323a','b8323a','c77137')
R_BLA=rp('5a616c','8a8e93','b5b0a2','e3dbb3','f2efe6')
R_JAU=rp('8a3f26','c77137','e8a060','e6c24a','f5edc6')
R_DIS=rp('33261f','5a4030','836556','918a72','c9c29a')
R_ARD=rp('2e3038','3f4550','5a616c','8a8e93','b5b0a2')
R_PIE=[rp('2e3038','3f4550','5a616c','8a8e93','b5b0a2'),rp('5a4030','836556','918a72','b5b0a2','e3dbb3'),rp('3f4550','5a616c','8a8e93','b5b0a2','f2efe6')]
R_MOR=rp('918a72','b39d85','c9c29a','e3dbb3','f5edc6')
R_HYP=rp('5a4030','8a3f26','c77137','e8a060','e6c24a')
def ton(R,t,X,Y):
    """t∈[0,1] -> couleur de la rampe ; tramage ordonné seulement au milieu de chaque transition."""
    t=max(0.0,min(0.999,t))*(len(R)-1); i=int(t); f=t-i
    thr=0.5+((B4[Y&3][X&3]+0.5)/16-0.5)*0.4
    return R[min(len(R)-1,i+(1 if f>thr else 0))]
def eclaire(nx,ny,nz): 
    n=math.sqrt(nx*nx+ny*ny+nz*nz) or 1
    return max(0,(nx*LUM[0]+ny*LUM[1]+nz*LUM[2])/n)
def vnoise(x,y,cell,seed):
    """bruit de valeur bilinéaire (structuré, lent) en coordonnées monde."""
    gx,gy=x/cell,y/cell; i,j=math.floor(gx),math.floor(gy); fx,fy=gx-i,gy-j
    fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    a=rnd(i,j,seed);b=rnd(i+1,j,seed);c=rnd(i,j+1,seed);d=rnd(i+1,j+1,seed)
    return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy

# ---------------- MAISON v2 ----------------
def coussin(lu,lz,l,h,r):
    """normale d'une pierre bombée (arêtes arrondies) : (nx droite, nup haut, nz face)."""
    nx=0;nu=0
    if lu<r: nx=-(1-lu/r)
    elif l-lu<r: nx=(1-(l-lu)/r)
    if h-lz<r: nu=(1-(h-lz)/r)
    elif lz<r: nu=-(1-lz/r)
    return nx,nu
def pierre2(v,u,zc,seed,face,X,Y):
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
    jt=1.6; lu=ucm-uu; lz=zc-zz
    if lu>l-jt or lz>hc-jt:          # joint de chaux, grain de sable
        t=0.55+0.25*(vnoise(u,zc,1.2,seed+7)-0.5)
        if lz>hc-jt and lu<=l-jt: t-=0.25
        return ton(R_MOR,t,X,Y)
    R=R_PIE[hsh(row,k,9,seed)%3]
    nx,nu=coussin(lu,lz,l-jt,hc-jt,min(4,hc/3))
    t=0.5+0.32*(-nx*0.7+nu*0.9)+0.12*(rnd(row,k,seed)-0.5)
    t+=0.22*(vnoise(u+uu*3,zc,3.5,seed+row)-0.5)        # marbrure lente
    if v.vis(1.3) and vnoise(u*1.0,zc*1.0,1.3,seed+11)>0.78: t-=0.3   # piqûres
    if v.vis(0.8) and vnoise(u,zc,0.8,seed+12)>0.86: t+=0.25       # cristaux
    if hsh(row,k,5)%4==0 and v.vis(1.2) and abs(lu-l/2-math.sin(lz*0.8)*1.2)<0.45 and lz>3: t=0.05
    if v.vis(5) and hsh(row,k,4)%3==0:
        lx=l*0.25; ly=hc*0.5; rr=(lu-lx)**2+((lz-ly)*1.2)**2
        if rr<6+6*vnoise(lu,lz,1.5,3): return ton(rp('5f8a47','82ac5a','a6c56e','d2d3a0'),0.4+0.5*vnoise(lu,lz,0.9,4),X,Y)
    if face=='E': t-=0.22
    return ton(R,t,X,Y)
def ouverture2(v,u,zc,face,X,Y):
    ops=[(330,430,0,215,'porte'),(100,200,110,230,'fen'),(600,700,110,230,'fen')] if face=='S' else [(350,450,110,230,'fen')]
    for (u0,u1,z0,z1,t) in ops:
        if u0-10<=u<u1+10 and z0-10<=zc<z1+10:
            if not(u0<=u<u1 and z0<=zc<z1):     # encadrement de pierre de taille (calcaire)
                nx,nu=coussin(u-(u0-10),zc-(z0-10),u1-u0+20,z1-z0+20,4)
                tt=0.62+0.25*(-nx+nu)+0.15*(vnoise(u,zc,2,5)-0.5)
                return ton(R_BLA,tt-(0.2 if face=='E' else 0),X,Y)
            if t=='porte':
                pu=(u-u0)%20; pi=int((u-u0)//20)
                if 40<=zc<47 or 165<=zc<172:     # pentures de fer
                    if v.vis(1.5) and (int(u)%9 in (2,3)) and (zc%7>3): return ton(R_ARD,0.85,X,Y)
                    return ton(R_ARD,0.35+0.3*(zc%7<2),X,Y)
                if abs(u-(u1-18))<2.5 and abs(zc-100)<3: return ton(R_JAU,0.7,X,Y)
                nx=-(1-pu/2) if pu<2 else ((1-(20-pu)/2) if pu>18 else 0)
                g=math.sin((pu+1.8*math.sin(zc*0.07+pi*2))*2.2)
                tt=0.45+0.3*(-nx)+0.12*g+0.1*(rnd(pi,9)-0.5)
                if v.vis(4) and ((u-u0-(pi*20+7))**2+((zc-60-pi*31%90)*0.5)**2)<5: tt-=0.25*(1+math.cos(math.sqrt(((u-u0-(pi*20+7))**2+((zc-60-pi*31%90)*0.5)**2))*4))
                if pu<0.8: tt=0.0
                return ton(R_ECO,tt-(0.15 if face=='E' else 0),X,Y)
            bx=(u-u0)%50; bz=(zc-z0)%40
            if bx<2.2 or bz<2.2 or u-u0<4 or zc-z0<4 or u1-u<4: return ton(rp('33261f','5a4030','836556','b5b0a2','f2efe6'),0.75-0.3*(bx>1.2 and bz>1.2),X,Y)
            ref=((u-u0)-(zc-z0)*0.8)%70
            return ton(rp('2e3038','35617f','5f94b8','a8cfe6'),0.15+(0.5 if 8<ref<16 else 0)+(0.25 if 18<ref<21 else 0),X,Y)
    return None
def ardoise(v,s,x,X,Y,sombre,seed):
    rowh=22; r=int(s//rowh); ls=s-r*rowh; off=(r%2)*14; w=(x+off)%28; si=int((x+off)//28)
    t=0.5+0.15*(rnd(r,si,seed)-0.5)+0.1*(ls/rowh-0.5)
    if ls<1.2: t=0.85
    elif ls>rowh-3: t=0.15
    if w<1.0: t=0.1
    if v.vis(1.2) and vnoise(x,s,1.4,seed+r)>0.8: t+=0.18
    if v.vis(4) and rnd(r,si,seed,3)<0.04 and (w-14)**2+(ls-10)**2<16: return ton(rp('44703f','5f8a47','82ac5a'),0.5,X,Y)
    return ton(R_ARD,t-sombre,X,Y)
def maison2(v):
    spr={}; k=0.39*v.a
    for Y in range(v.H):
        for X in range(v.W):
            best=None
            x=(X+0.5-v.OX)/k+1400
            if 600<=x<1400:
                zc=((x+1400)*0.195*v.a+v.OY-(Y+0.5))/k
                if 0<=zc<350: best=(x+1400,ouverture2(v,x-600,zc,'S',X,Y) or pierre2(v,x-600,zc,1,'S',X,Y))
            y=1400-(X+0.5-v.OX)/k
            if 600<=y<1400:
                zc=((1400+y)*0.195*v.a+v.OY-(Y+0.5))/k
                if 0<=zc<350+250*(1-abs(y-1000)/400) and (best is None or 1400+y>best[0]):
                    best=(1400+y,ouverture2(v,y-600,zc,'E',X,Y) or pierre2(v,y-600,zc,2,'E',X,Y))
            A=(X+0.5-v.OX)/k; B=(Y+0.5-v.OY)/k
            t=(A/2+1070-B)/670; x=A+1420-420*t             # pan sud
            if 0<=t<=1 and 590<=x<1410:
                d=x+1420-420*t
                if best is None or d>best[0]: best=(d,ardoise(v,t*420,x,X,Y,0,1) if t<0.985 else ton(R_ARD,0.9,X,Y))
            t=(B-A/2-230)/170; x=A+580+420*t                  # pan nord (vu par-dessus le faîte)
            if 0<=t<=1 and 590<=x<1410:
                d=x+580+420*t
                if best is None or d>best[0]: best=(d,ardoise(v,(1-t)*420,x,X,Y,0.3,2))
            if best: spr[(X,Y)]=best
    poser(v,spr,contour=True)

# ---------------- PLANTES v2 ----------------
def feuille2(spr,own,oid,px,py,ang,L,wf,R,base):
    if L<1.3:
        q=(int(px),int(py)); spr[q]=ton(R,base,q[0],q[1]); own[q]=oid; return
    if L<2.6:
        for q,dt in (((int(px),int(py)),0.15),((int(px)+1,int(py)),0),((int(px),int(py)+1),-0.2)):
            spr[q]=ton(R,base+dt,q[0],q[1]); own[q]=oid
        return
    ca,sa=math.cos(ang),math.sin(ang); Rr=int(L)+2
    for y in range(int(py)-Rr,int(py)+Rr+1):
        for x in range(int(px)-Rr,int(px)+Rr+1):
            dx,dy=x+0.5-px,y+0.5-py; u=dx*ca+dy*sa; vv=-dx*sa+dy*ca; s=u/L
            if s<0 or s>1: continue
            hw=wf*L*math.sqrt(max(0,1-((s-0.6)/0.6)**2))
            if abs(vv)>hw+0.2: continue
            if L>=12 and abs(abs(vv)-hw)<0.7 and int(s*L*1.3)%3==0: continue     # dents
            vn=vv/max(hw,0.5)
            # limbe plié le long de la nervure : chaque moitié a sa normale ; bord qui retombe
            nx=-sa*vn*0.7; ny=ca*vn*0.7; nz=1-0.5*abs(vn)**3
            t=base+0.55*(eclaire(nx,ny,nz)-0.55)+0.12*(s-0.5)
            if L>=6 and abs(vv)<0.55 and s<0.95: t+=0.22                     # nervure
            if L>=10 and abs(vv)>1 and abs(vn)<0.85 and (s*L-abs(vv)*0.9)%(L/5.5)<1: t+=0.12
            if L>=16 and abs(vn)>0.8: t-=0.12
            spr[(x,y)]=ton(R,t,x,y); own[(x,y)]=oid
def tronc(spr,own,a,b,ep,R,seed,dens):
    (x0,y0),(x1,y1)=a,b; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy) or 1
    px,py=-dy/L,dx/L; n=int(L)+1
    for i in range(n+1):
        t=i/n; cx=x0+dx*t; cy=y0+dy*t; scm=(i/ max(dens,0.01))
        for j in range(-ep*2,ep*2+1):
            w=(j/2)/(ep/2)
            if abs(w)>1: continue
            X=int(cx+px*j/2+0.5); Y=int(cy+py*j/2+0.5)
            nz=math.sqrt(max(0,1-w*w)); tt=0.25+0.75*eclaire(px*w,py*w,nz)
            if ep>=4:
                th=math.asin(max(-1,min(1,w)))
                f=(th*2.2+0.35*math.sin(scm*0.25+rnd(seed,int(scm//7))*6))%1.0
                if f<0.22: tt-=0.35
                elif f<0.3: tt+=0.12
                if ep>=10 and rnd(seed,int(scm//3),int(th*6))<0.08: tt-=0.25
            elif ep>=2 and j<=-ep: tt+=0.1
            spr[(X,Y)]=ton(R,tt,X,Y); own[(X,Y)]=-1
def tete_tournesol(spr,own,cx,cy,Rd,X0=0):
    Rd=max(1.0,Rd)
    if Rd<2:
        for q in ((int(cx),int(cy)),(int(cx)+1,int(cy)),(int(cx),int(cy)-1),(int(cx)-1,int(cy))): spr[q]=R_JAU[3]; own[q]=-2
        spr[(int(cx),int(cy))]=R_DIS[1]; return
    Np=max(8,min(34,int(Rd*1.7))); Rp=Rd*0.8
    for row in (1,0):
        for k in range(Np):
            a=(k+0.5*row)/Np*6.283; ca,sa=math.cos(a),math.sin(a)
            for st in range(int(Rp*4)+1):
                r=Rd*0.95+st/4
                w=math.sin(min(1,(r-Rd*0.95)/Rp)*3.1416)*Rd*(0.16 if row==0 else 0.13)+0.3
                for ww in range(-int(w*2)-1,int(w*2)+2):
                    if abs(ww/2)>w: continue
                    X=int(cx+ca*r*1.0-sa*ww/2); Y=int(cy+(sa*r+ca*ww/2)*0.82)
                    t=0.55+0.25*(-ca*0.6-sa*0.7)-0.25*row+(0.15 if ww==0 else 0)
                    spr[(X,Y)]=ton(R_JAU,t,X,Y); own[(X,Y)]=-2
    for Y in range(int(cy-Rd)-1,int(cy+Rd)+2):
        for X in range(int(cx-Rd)-1,int(cx+Rd)+2):
            u=(X+0.5-cx)/Rd; v=(Y+0.5-cy)/(Rd*0.82)
            if u*u+v*v>1: continue
            t=0.35+0.45*eclaire(u*0.6,v*0.6,1)-0.3*(u*u+v*v)
            spr[(X,Y)]=ton(R_DIS,t,X,Y); own[(X,Y)]=-2
    if Rd>=3:
        Ns=int(Rd*Rd*0.9)
        for i in range(Ns):
            r=math.sqrt(i/Ns)*Rd*0.92; a=i*2.39996
            X=int(cx+math.cos(a)*r); Y=int(cy+math.sin(a)*r*0.82)
            spr[(X,Y)]=R_DIS[0] if r>Rd*0.3 else R_DIS[2]
            if Rd>=6 and (X,Y-1) in spr: spr[(X,Y-1)]=ton(R_DIS,0.75,X,Y-1)
def plante2(v,p,ox,oy):
    sp=p['species']; L,wf=J.FEU.get(sp,(5,.32)); segs=p['segments']; arbre=len(segs)>3 and sp not in ('Tomato','Bean','Zucchini','Strawberry','Lavender','Thyme')
    R=R_ARB if arbre else R_HER
    if sp=='RunningBamboo': R=R_BAM
    if sp in ('Lavender','Thyme','Yarrow','Mugwort'): R=R_GLA
    spr={}; own={}; feuilles=[]; Lp=L*v.dens; bx,by=p['x_cm']+ox,p['y_cm']+oy
    def P(x,y,z): return v.proj(x+ox,y+oy,z)
    tete=None
    if len(segs)>3:
        thmax=max(sg['thickness_cm'] for sg in segs); zmax=max(sg['base'][2] for sg in segs)+1
        for i,sg in enumerate(segs):
            b=sg['base']; d=sg['dir']; l=sg['length_cm']; e=[b[0]+d[0]*l,b[1]+d[1]*l,b[2]+d[2]*l]; th=sg['thickness_cm']
            if th>=0.8 or L<4: tronc(spr,own,P(*b),P(*e),max(1,round(th*v.dens)),R_ECO,hsh(bx,i),v.dens)
            if th<max(2.2,0.3*thmax) and b[2]>40:
                n=max(3,round(l/(0.8 if L<4 else 1.1)))
                for k in range(n):
                    rr=30 if len(segs)>20 else 8
                    fx=e[0]+(rnd(i,k,1)-0.5)*rr*2; fy=e[1]+(rnd(i,k,2)-0.5)*rr*2; fz=e[2]+(rnd(i,k,3)-0.4)*rr*1.6
                    # ombre interne du houppier : feuilles basses/arrière plus sombres
                    base=0.35+0.4*(fz/zmax)+0.15*((fx+fy)-(b[0]+b[1]))/60
                    feuilles.append((fx+fy+fz*0.3,fx,fy,fz,rnd(i,k,4)*6.28,base))
    else:
        h=max(2,p['height_cm']); sil=p['silhouette']
        if sil=='tapis':
            rad=max(6,min(25,h*1.2))
            for k in range(int(rad*rad/(L*L)*1.6)+2):
                a=rnd(bx,k,1)*6.28; r=rad*math.sqrt(rnd(bx,k,2))
                feuilles.append((0,bx-ox+math.cos(a)*r,by-oy+math.sin(a)*r,1+rnd(k,3)*2,rnd(bx,k,4)*6.28,0.45+0.3*rnd(k,5)))
        elif sil=='rosette':
            for k in range(9):
                a=k*0.7+rnd(bx,k)*0.5; r=L*0.5
                feuilles.append((0,bx-ox+math.cos(a)*r,by-oy+math.sin(a)*r,1,a,0.55))
        else:
            nt=1 if sp in ('Sunflower','RunningBamboo','Hemp','Molene') else (5 if sil=='touffe' else 2)
            for t in range(nt):
                a=rnd(bx,t,7)*6.28; sx=math.cos(a)*h*0.12*(nt>1); sy=math.sin(a)*h*0.12*(nt>1)
                b=(bx-ox,by-oy,0); e=(bx-ox+sx,by-oy+sy,h)
                if sp=='Sunflower':   # tige qui s'incline vers la tête : la tête est AU BOUT de la tige
                    e=(bx-ox-h*0.06,by-oy+h*0.06,h*0.97); tete=e
                tronc(spr,own,P(*b),P(*e),max(1,round((2.5 if sp=='Sunflower' else 0.6)*v.dens)),[R[0],R[1],R[2],R[3],R[4]],hsh(bx,t),v.dens)
                n=max(2,int(h/(L*0.8)/max(1,nt/2)))
                for k in range(n):
                    tt=0.12+0.75*k/n if sp!='RunningBamboo' else 0.45+0.55*k/n
                    side=(-1)**k
                    fx=b[0]+(e[0]-b[0])*tt+side*L*0.3*math.cos(a+1.5); fy=b[1]+(e[1]-b[1])*tt+side*L*0.3*math.sin(a+1.5)
                    feuilles.append((0,fx,fy,h*tt,(0.4 if side>0 else 2.7)+rnd(bx,t,k)*0.6,0.4+0.35*tt))
    feuilles.sort()
    for idx,(_,fx,fy,fz,ang,base) in enumerate(feuilles):
        X,Y=P(fx,fy,fz); feuille2(spr,own,idx,X,Y,ang,Lp,wf,R,base)
    if tete is not None:
        X,Y=P(*tete); tete_tournesol(spr,own,X,Y-6*v.dens*0.3,10*v.dens)
    elif sp in J.FLEUR and p['floraison']>0.3:
        col,cc,sz=J.FLEUR[sp]; h=p['height_cm']; n=max(2,int(h/12))
        for k in range(n):
            fx=bx-ox+(rnd(bx,k,9)-0.5)*min(30,h*0.5); fy=by-oy+(rnd(bx,k,8)-0.5)*min(30,h*0.5); fz=h*(0.7+0.3*rnd(k,bx))
            if p['silhouette']=='tapis': fz=4
            X,Y=P(fx,fy,fz); r=max(0.6,sz*v.dens/2)
            Rf=[tuple(max(0,int(c*m)) for c in col) for m in (0.55,0.75,0.9,1.0)]+[tuple(min(255,int(c+(255-c)*0.5)) for c in col)]
            for yy in range(int(Y-r)-1,int(Y+r)+2):
                for xx in range(int(X-r)-1,int(X+r)+2):
                    uu=(xx+0.5-X)/r; vv=(yy+0.5-Y)/r
                    if uu*uu+vv*vv<=1:
                        t=0.3+0.7*eclaire(uu,vv,math.sqrt(max(0,1-uu*uu-vv*vv)))
                        if r>=3 and ((math.atan2(vv,uu)*5/3.14159)%1)<0.2: t-=0.3
                        spr[(xx,yy)]=ton(Rf,t,xx,yy); own[(xx,yy)]=-2
    if sp in ('Tomato','AppleTree'):
        frs=p.get('fruits',[])[:12] if sp=='AppleTree' else [None]*3
        for k,fr in enumerate(frs):
            sg=segs[fr['segment']] if fr else segs[-1]; b=sg['base']
            X,Y=P(b[0]+(rnd(k,1)-0.5)*20,b[1]+(rnd(k,2)-0.5)*20,b[2]-5-rnd(k,3)*10)
            r=max(0.6,(6 if sp=='AppleTree' else 4)*v.dens/2); Rf=R_ROU if sp=='Tomato' else rp('2f5139','44703f','82ac5a','a6c56e','e6c24a')
            for yy in range(int(Y-r),int(Y+r)+1):
                for xx in range(int(X-r),int(X+r)+1):
                    uu=(xx+0.5-X)/r; vv=(yy+0.5-Y)/r
                    if uu*uu+vv*vv<=1: spr[(xx,yy)]=ton(Rf,0.15+0.85*eclaire(uu,vv,math.sqrt(max(0,1-uu*uu-vv*vv))),xx,yy); own[(xx,yy)]=-3
    out=dict(spr)
    for (x,y),c in spr.items():
        for dx,dy in ((1,0),(0,1)):
            q=(x+dx,y+dy)
            if q in spr and own.get(q,-2)>=0 and own.get((x,y),-2)>=0 and own[q]!=own[(x,y)] and Lp>=5:
                out[q if own[q]<own[(x,y)] else (x,y)]=R[0]
    d=bx+by
    poser(v,{q:(d,c) for q,c in out.items()},contour=True,depth=d)

def champignon2(v,x,y,cap_cm,Rc,verr,d,seed):
    W=max(2,round(cap_cm*v.dens)); X0,Y0=v.proj(x,y,0); g={}
    hc=max(1,round(W*0.42)); cx=W/2
    for yy in range(hc):
        for xx in range(W):
            u=(xx+0.5-cx)/(W/2); vv=1-(yy+0.5)/hc     # vv : 0 au bord, 1 au sommet
            if u*u+vv*vv>1.02: continue
            nz=math.sqrt(max(0,1-u*u-vv*vv)); t=0.15+0.7*eclaire(u,-vv,nz+0.15)
            if yy==hc-1: t-=0.2
            if W>=10: t+=0.08*(vnoise(xx,yy,max(2,W/8),seed)-0.5)
            g[(xx,yy)]=ton(Rc,t,xx,yy)
    if verr:      # verrues = petites bosses blanches, en quinconce, plus nombreuses quand on zoome
        rv=max(0.5,W/22); pas=max(2.2,rv*3.2); j=0
        yyv=pas*0.5
        while yyv<hc-1:
            xxv=(pas*0.5 if j%2 else 0)+rnd(j,seed)*pas*0.4
            while xxv<W:
                if (round(xxv),round(yyv)) in g and rnd(int(xxv),j,seed)<0.75:
                    for a in range(-int(rv)-1,int(rv)+2):
                        for b in range(-int(rv)-1,int(rv)+2):
                            q=(int(xxv)+a,int(yyv)+b); rr=(a*a+b*b)/(rv*rv+0.01)
                            if q in g and rr<=1 and q[1]<hc-1:
                                g[q]=ton(R_BLA,0.35+0.65*eclaire(a/(rv+.01),b/(rv+.01),1),q[0],q[1]) if rv>=1.5 else R_BLA[4]
                xxv+=pas*(0.9+0.3*rnd(int(xxv),j))
            yyv+=pas*0.8; j+=1
    yy=hc
    if W>=10:       # lames vues sous le bord
        for xx in range(round(W*0.06),W-round(W*0.06)):
            for k in range(max(1,W//28)):
                g[(xx,yy+k)]=ton(R_BLA,0.35+0.3*((xx%2)==0)-0.15*k,xx,yy+k)
        yy+=max(1,W//28)
    ws=max(1,round(W*0.26)); hs=max(1,round(W*0.45)); x0=round(cx-ws/2)
    for j in range(hs):
        for i in range(ws):
            w=(i+0.5)/ws*2-1; t=0.2+0.8*eclaire(w,0,math.sqrt(max(0,1-w*w)))
            if W>=20 and i%3==1 and (j+int(rnd(i,seed)*5))%7<4: t-=0.12        # fibrilles
            g[(x0+i,yy+j)]=ton(R_BLA,t,x0+i,yy+j)
        if W>=14 and verr and hs//5<=j<=hs//5+max(0,W//30):                  # anneau qui retombe
            for i in range(-max(1,W//25),ws+max(1,W//25)):
                w=(i+0.5)/ws*2-1; g[(x0+i,yy+j)]=ton(R_BLA,0.5+0.3*eclaire(w,0.3,0.8)-0.2*((i+j)%3==0),x0+i,yy+j)
    if W>=14 and verr:                                                         # volve : bulbe arrondi
        rb=ws*0.62; cyb=yy+hs-rb*0.35
        for j in range(-int(rb)-1,int(rb)+2):
            for i in range(-int(rb)-1,int(rb)+2):
                uu=i/rb; vv=j/(rb*0.8)
                if uu*uu+vv*vv<=1:
                    q=(round(x0+ws/2+i),round(cyb+j)); t=0.25+0.7*eclaire(uu,vv,math.sqrt(max(0,1-uu*uu-vv*vv)))
                    g[q]=ton(R_BLA,t,q[0],q[1])
    hh=max(b for a,b in g)+1
    o={(int(X0)-W//2+a,int(Y0)-hh+b):(d,c) for (a,b),c in g.items()}
    poser(v,o,contour=True,depth=d)

def sol2(v):
    J.sol(v)
    # dalles : texture géologique au lieu de l'aplat
    for Y in range(v.H):
        for X in range(v.W):
            x,y=v.inv(X+0.5,Y+0.5)
            if not(0<=x<2000 and 0<=y<2000) or (600<=x<1400 and 600<=y<1400) or J.tuile_de(x,y)[0]: continue
            px=x%50; py=y%50
            if 5<=px<45 and 5<=py<45:
                nx,nu=coussin(px-5,45-py,40,40,3)
                t=0.5+0.3*(-nx+nu)*0.8+0.25*(vnoise(x,y,6,41)-0.5)
                if v.vis(1.3) and vnoise(x,y,1.3,42)>0.8: t-=0.3
                if v.vis(0.8) and vnoise(x,y,0.8,43)>0.86: t+=0.25
                v.img[Y][X]=ton(R_PIE[2],t,X,Y)
            continue
    if v.dens>=1.5:   # sol des tuiles aux grands paliers : marbrure lente + agrégats, jamais d'aplat
        for Y in range(v.H):
            for X in range(v.W):
                x,y=v.inv(X+0.5,Y+0.5); k,so=J.tuile_de(x,y)
                if not k: continue
                c=v.img[Y][X]; R=J.SOLS[so]
                if c not in (R[1],R[2]): continue
                t=0.42+0.3*(vnoise(x,y,7,51)-0.5)+0.18*(vnoise(x,y,2.2,52)-0.5)+(0.12 if c==R[2] else -0.05)
                if v.vis(1.2) and vnoise(x,y,1.0,53)>0.8: t-=0.25
                v.img[Y][X]=ton([R[0],R[1],R[2],R[3]],t,X,Y)

def rendre2(z,snap,cx,cy,out):
    v=J.Vue(z,cx,cy); sol2(v); maison2(v)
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
        X,Y=v.proj(*(o['x_cm']+ox,o['y_cm']+oy,0) if kind=='p' else (o[0],o[1],0))
        if not(-v.W*0.6<X<v.W*1.6 and -v.H*0.2<Y<v.H*2.5): continue
        if kind=='p': plante2(v,o,ox,oy)
        elif kind=='h': champignon2(v,o[0],o[1],12,R_HYP,False,d,int(o[0]))
        else: champignon2(v,o[0],o[1],30,R_ROU,True,d,int(o[0]))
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
        rendre2(z,snap,1000,1500,'/tmp/claude-1000/s/546510303680/scratchpad/maquettes/v2_x%s.png'%str(z).replace('.','_')); print('ok',z,flush=True)
