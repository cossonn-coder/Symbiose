import sys; sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/sprints/rendu/splatting/sprint_stylisation_pixelart/maquettes/outil')
from png import lire, ecrire
from maq import texte
P='/home/nico/Nextcloud/projects/symbiose/sprints/rendu/splatting/sprint_stylisation_pixelart/planche/06_jeu_vs_maquette_x%s.png'
def sol(c):
    r,g,b=c; return r>g+6 and g>=b-4 and r<235 and not (r>200 and g>180)
def traite(img, ombre=True):
    out=[]
    for row in img:
        o=[]
        for (r,g,b) in row:
            if sol((r,g,b)):
                v=(r+g+b)/3
                k=0.30  # variance du sol divisée par ~3 : sol calme
                base=(92,62,42)  # brun sombre (cf. maquette tomate)
                d=(v-140)*k
                o.append(tuple(max(0,min(255,int(base[i]+d))) for i in range(3)))
            else:
                # vivant / bâti : contraste local un peu relevé autour de la moyenne
                o.append(tuple(max(0,min(255,int(128+(x-128)*1.12))) for x in (r,g,b)))
        out.append(o)
    return out
for z in ('4','8','2'):
    im=lire(P%z); W=len(im[0]); jeu=[row[:960] for row in im]
    t=traite(jeu)
    pl=[[ (16,20,18) ]*(960*2+36) for _ in range(540+40)]
    for j in range(540):
        for i in range(960): pl[j+36][12+i]=jeu[j][i]; pl[j+36][24+960+i]=t[j][i]
    texte(pl,'x'+z,12,8,sc=4,col=(240,240,240)); texte(pl,'x'+z,984,8,sc=4,col=(240,240,240))
    ecrire('contraste_x%s.png'%z,pl)
print('ok')
