import sys; sys.path.insert(0,'/home/nico/Nextcloud/projects/symbiose/sprints/rendu/splatting/sprint_stylisation_pixelart/maquettes/outil')
from png import lire, ecrire
M='/home/nico/Nextcloud/projects/symbiose/sprints/rendu/splatting/sprint_stylisation_pixelart/maquettes/'
S='/tmp/claude-1000/s/996821855075/scratchpad/maq/'
def cote(paths,out):
    ims=[lire(p) for p in paths]; H=540; W=sum(960 for _ in ims)+12*(len(ims)+1)
    pl=[[(16,20,18)]*W for _ in range(H+24)]
    x=12
    for im in ims:
        for j in range(H):
            for i in range(960): pl[12+j][x+i]=im[j][i]
        x+=972
    ecrire(out,pl)
cote([M+'tomate_x2.png',S+'x2_d2.png'],'c/paliers_x2.png')
cote([M+'tomate_x16_agrandi.png',S+'x16_d8.png'],'c/paliers_x16.png')
cote([M+'tomate_x32_agrandi.png',S+'x32_d8.png',M+'tomate_x32_recuit.png'],'c/paliers_x32.png')
