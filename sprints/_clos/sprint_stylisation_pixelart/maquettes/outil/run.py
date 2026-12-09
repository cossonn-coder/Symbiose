from maq import *
ecrire('amanite.png', planche([(bloc(amanite(z),F[z],pad=3),'x%d'%z) for z in NIV]))
ecrire('rameau.png', planche([(bloc(rameau(z),F[z],pad=2),'x%d'%z) for z in NIV]))
def m(z): d=0.39*z/F[z]; return bloc(mur(z,max(4,round(40*d)),max(3,round(28*d))),F[z],pad=0)
ecrire('mur.png', planche([(m(z),'x%d'%z) for z in NIV]))
