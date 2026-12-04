import math, sys
sys.path.insert(0, '/tmp/claude-1000/s/546510303680/scratchpad/maquettes')
from png import lire, ecrire
H=lambda s: tuple(int(s[i:i+2],16) for i in (0,2,4))
PAL={'K':'2e3038','R':'b8323a','r':'8a3f26','h':'c77137','W':'f2efe6','w':'b5b0a2','g':'8a8e93',
 'k':'1c3328','d':'2f5139','G':'44703f','V':'5f8a47','L':'82ac5a','l':'a6c56e','B':'5a4030','b':'836556',
 'J':'e3dbb3','j':'c9c29a','1':'3f4550','2':'5a616c','3':'8a8e93','4':'836556','5':'918a72','6':'b5b0a2',
 '7':'8a8e93','8':'b5b0a2','9':'d2d3a0','m':'44703f','y':'a6c56e'}
PAL={k:H(v) for k,v in PAL.items()}
SOL=H('967961'); SOL2=H('836556'); FOND=H('1a1a1e'); BLANC=H('f2efe6')
F={1:1,2:2,4:2,8:2,16:3,32:4}   # taille du pixel de dessin (en px internes) par palier
NIV=[1,2,4,8,16,32]
def contour(g):
    out=dict(g)
    for (x,y) in g:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) not in g: out[(x+dx,y+dy)]='K'
    return out
def hsh(*a):
    h=2166136261
    for v in a: h=((h^(v&0xffffffff))*16777619)&0xffffffff
    return h
# ---------- AMANITE ----------
VERR=[(-0.3,0.35),(0.3,0.2),(0.05,0.68),(-0.62,0.75),(0.58,0.62),(-0.05,0.05),(0.75,0.35),(-0.35,0.95)]
def amanite(z):
    W=round(3.9*z/F[z]); g={}; hc=max(2,round(W*0.45)); cx=W/2
    for y in range(hc):
        t=(y+0.5)/hc; hw=W/2*math.sqrt(max(0,1-(1-t)**2))+0.3
        for x in range(W):
            nx=(x+0.5-cx)/(W/2)
            if abs(x+0.5-cx)<=hw:
                sc=-nx*0.6+(1-t)*0.7
                c='r' if (y==hc-1 or nx>0.6) else ('h' if sc>(0.75 if W<20 else 0.95) and W>=8 else 'R')
                g[(x,y)]=c
    n={1:1,2:1,4:3,8:5,16:6,32:8}[z]; s={1:1,2:1,4:1,8:2,16:2,32:3}[z]
    for (vx,vy) in VERR[:n]:
        x0=round(cx+vx*W/2*0.8-s/2); y0=round(vy*(hc-1.5))
        for i in range(s):
            for j in range(s):
                if (x0+i,y0+j) in g and y0+j<hc-1: g[(x0+i,y0+j)]='W'
        if z>=16 and (x0+s,y0+s) in g and y0+s<hc-1: g[(x0+s,y0+s)]='r'
    y=hc
    if z>=8:
        for x in range(round(W*0.08),W-round(W*0.08)):
            g[(x,y)]='g' if (z>=16 and x%2==0) else 'w'
        y+=1
    ws=max(1,round(W*0.26)); hs=max(1,round(W*0.5)); x0=round(cx-ws/2)
    for j in range(hs):
        for i in range(ws):
            c='w' if (i==ws-1 and ws>1) else 'W'
            if z>=32 and i==1 and j%3==1: c='w'
            g[(x0+i,y+j)]=c
        if z>=8 and j==max(1,hs//4):
            g[(x0-1,y+j)]='w'; g[(x0+ws,y+j)]='w'
    if z>=8:
        yb=y+hs
        for i in range(-1,ws+1): g[(x0+i,yb)]='w'
        for i in range(-1,ws+1): g[(x0+i,yb-1)]=g.get((x0+i,yb-1),'W')
        if z>=16:
            g[(x0-2,yb)]='w'; g[(x0+ws+1,yb)]='g'
    return contour(g)
# ---------- RAMEAU D'AULNE ----------
def feuille(g,own,idx,px,py,ang,L):
    ca,sa=math.cos(ang),math.sin(ang); R=int(L)+2
    for y in range(int(py)-R,int(py)+R+1):
        for x in range(int(px)-R,int(px)+R+1):
            dx,dy=x+0.5-px,y+0.5-py; u=dx*ca+dy*sa; v=-dx*sa+dy*ca; s=u/L
            if s<0 or s>1: continue
            hw=0.46*L*math.sqrt(max(0,1-((s-0.6)/0.6)**2))
            if abs(v)>hw+0.15: continue
            if L>=24 and abs(abs(v)-hw)<0.7 and (int(s*L))%3==0: continue   # dents
            vn=v/max(hw,0.5)
            c='G'
            if vn*(-sa)+(-ca)*0.0 < 0 or (v<0): c='V'
            if (u*ca*0+ (dx*-0.7+dy*-0.7))>L*0.35 and abs(vn)<0.8 and L>=6: c='l' if s>0.3 else c
            if abs(vn)>0.75 and v>0: c='d'
            if L>=10 and abs(v)<0.55 and s<0.95: c='L'
            if L>=16 and abs(v)>1 and abs(vn)<0.8:
                ph=(s*L - abs(v)*0.9)%(L/5.5)
                if ph<1.0: c='L' if v<0 else 'V'
            g[(x,y)]=c; own[(x,y)]=idx
def rameau(z):
    L=0.39*z*8/F[z]; g={}; own={}
    sc=L/8
    # branche
    pts=[(4+i*0.9*sc*2.2, 40*sc/4+ -i*0.35*sc*2.2) for i in range(12)]
    leaves=[(1,-2.2),(3,-1.0),(4,-0.2),(6,-2.0),(7,0.5),(9,-1.3),(10,-0.4)]
    for (i,a) in leaves:
        px,py=pts[i]; feuille(g,own,i,px,py,a,L)
    for k in range(len(pts)-1):
        x0,y0=pts[k]; x1,y1=pts[k+1]
        for t in range(8):
            x=int(x0+(x1-x0)*t/8); y=int(y0+(y1-y0)*t/8)
            if (x,y) not in g or z<=2: g[(x,y)]='B'; own[(x,y)]=-1
    # lignes internes : bord d'une feuille sur une autre -> vert nuit
    out=dict(g)
    if L>=6:
        for (x,y),c in g.items():
            for dx,dy in ((1,0),(0,1)):
                q=(x+dx,y+dy)
                if q in g and own[q]!=own[(x,y)] and own[q]>=0 and own[(x,y)]>=0:
                    tgt=q if own[q]<own[(x,y)] else (x,y)
                    out[tgt]='k'
    mx=min(x for x,y in out); my=min(y for x,y in out)
    out={(x-mx+1,y-my+1):c for (x,y),c in out.items()}
    return contour(out)
# ---------- MUR DE MOELLONS ----------
RAMPES=[('1','2','3'),('4','5','6'),('2','3','8')]
def mur(z, wart, hart):
    d=0.39*z/F[z]; jt=max(1,round(1.5*d)); g={}
    for y in range(hart):
        for x in range(wart): g[(x,y)]='J'
    ycm=0; row=0
    while ycm*d<hart:
        hcm=12+hsh(row,7)%7; xcm=-(hsh(row,3)%20); k=0
        while xcm*d<wart:
            lcm=18+hsh(row,k)%15; ram=RAMPES[hsh(row,k,9)%3]
            x0=round(xcm*d); y0=round(ycm*d); x1=round((xcm+lcm)*d)-jt; y1=round((ycm+hcm)*d)-jt
            fis = z>=8 and hsh(row,k,5)%4==0
            for y in range(y0,y1):
                for x in range(x0,x1):
                    if not (0<=x<wart and 0<=y<hart): continue
                    if z>=16 and (x in (x0,x1-1)) and (y in (y0,y1-1)): continue
                    c=ram[1]
                    if y==y0 or x==x0: c=ram[2]
                    if y==y1-1 or x==x1-1: c=ram[0]
                    if z>=16 and (x,y) in ((x0+1,y0+1),(x0+2,y0+1),(x0+1,y0+2)): c='W' if (x,y)==(x0+1,y0+1) else ram[2]
                    if z>=32 and hsh(row,k,4)%3==0:
                        lx=x0+(x1-x0)//4; ly=y0+(y1-y0)//2; rr=(x-lx)**2+((y-ly)*1.4)**2; R2=(1.8*d)**2
                        if rr<=R2: c='9' if rr>R2*0.35 else 'y'
                    g[(x,y)]=c
                if 0<=y1<hart:
                    for x in range(x0,x1):
                        if 0<=x<wart: g[(x,y1)]='j'
            if fis:
                fx=x0+(x1-x0)//2; fy=y0+1
                xx=fx
                for t in range(max(2,(y1-y0)*2//3)):
                    xx+= (1 if hsh(row,k,t)%3==0 else (-1 if hsh(row,k,t)%3==1 else 0))
                    q=(xx,fy+t)
                    if q in g and g[q] not in 'Jj':
                        g[q]='1'
                        if z>=16 and (xx-1,fy+t) in g and g[(xx-1,fy+t)] not in 'Jj1': g[(xx-1,fy+t)]=ram[2]
            if z>=32 and hsh(row,k,8)%3==0:
                for t in range(jt*2):
                    q=(x1+t%jt,y1-1-t//jt)
                    if q in g and g[q] in 'Jj': g[q]='m' if t%2 else 'y'
            xcm+=lcm; k+=1
        ycm+=hcm; row+=1
    return g
# ---------- composition ----------
def sol_px(x,y): return SOL2 if hsh(x,y,77)%5==0 else SOL
def bloc(g, f, cw=None, ch=None, sol=True, pad=3):
    xs=[x for x,y in g]; ys=[y for x,y in g]; w=max(xs)+1; h=max(ys)+1
    cw=cw or w+2*pad; ch=ch or h+2*pad; ox=(cw-w)//2; oy=(ch-h)//2
    S=f*2  # pixel ecran = 2 px internes x f
    img=[[None]*(cw*S) for _ in range(ch*S)]
    for Y in range(ch):
        for X in range(cw):
            c=PAL[g[(X-ox,Y-oy)]] if (X-ox,Y-oy) in g else (sol_px(X,Y) if sol else FOND)
            for j in range(S):
                for i in range(S): img[Y*S+j][X*S+i]=c
    return img
FONT={'0':'111101101101111','1':'010110010010111','2':'111001111100111','3':'111001111001111','4':'101101111001001',
'6':'111100111101111','8':'111101111101111','x':'000101010101000'}
def texte(img,s,x,y,sc=3,col=BLANC):
    for n,ch in enumerate(s):
        m=FONT[ch]
        for i in range(15):
            if m[i]=='1':
                for a in range(sc):
                    for b in range(sc): img[y+(i//3)*sc+a][x+n*4*sc+(i%3)*sc+b]=col
def planche(blocs, gap=12, top=24):
    W=sum(len(b[0][0]) for b in blocs)+gap*(len(blocs)+1); Hh=max(len(b[0]) for b in blocs)+top+gap
    img=[[FOND]*W for _ in range(Hh)]; x=gap
    for b,lab in blocs:
        for j,row in enumerate(b):
            for i,c in enumerate(row): img[top+j][x+i]=c
        texte(img,lab,x,4); x+=len(b[0])+gap
    return img
def recadre(path,x,y,w,h,s=2):
    p=lire(path); return [[p[y+j//s][x+i//s] for i in range(w*s)] for j in range(h*s)]
