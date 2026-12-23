"""Part des racines par étage (0-20 / 20-60 / 60-200 cm) : Y = 1 - b^d (Jackson 1996), coupée à la profondeur maximale.
b : herbes 0,944 et arbustes 0,977 (déduits de 44 % et 21 % dans les 10 premiers cm), arbres 0,966 (moyenne mondiale, faute de valeur vérifiée)."""
B={"h":.944,"b":.977,"a":.966}
F="FAO 56, table 22"
T=[("Ail","h",50,F),("Carotte","h",100,F),("Poivron","h",100,F),("Tomate","h",150,F),("Courgette","h",100,F),("Haricot","h",70,F),
("Fraisier","h",30,F),("Menthe","h",80,F),("Tournesol","h",150,F),("Blé","h",180,F+" (blé d'hiver)"),
("Framboisier","b",120,F+" (petits fruits)"),("Pommier","a",200,F),("Cerisier","a",200,F),
("Seigle","h",180,"proche : blé d'hiver, FAO"),("Moutarde","h",150,"proche : colza, FAO"),("Trèfle","h",90,"proche : trèfle d'Alexandrie, FAO"),
("Minette","h",90,"proche : trèfle d'Alexandrie, FAO"),("Dactyle","h",100,"proche : ray-grass, FAO"),("Fétuque rouge","h",100,"proche : gazon de saison fraîche, FAO"),
("Plantain lancéolé","h",188,"mesuré en champ, Suisse"),("Achillée millefeuille","h",22,"USDA Forest Service"),("Pissenlit","h",46,"Bugwood, cas courant (jusqu'à 460)"),
("Myrtille","b",30,"synthèse, 20 à 30"),("Bambou traçant","h",40,"rhizomes de moso, 4 à 38"),("Noisetier","b",60,"Oregon State, l'essentiel des racines"),
("Chêne","a",240,"LWF Bavière [n=1 arbre]"),("Hêtre","a",180,"Köstler 1968 (autre source : 570 à 620)"),("Charme","a",75,"LWF Bavière, cas courant (200 en sol perméable)"),
("Sapin","a",200,"LWF Bavière"),("Bouleau","a",90,"Sinn 1988, essai en substrat homogène"),("Consoude","h",180,"répartition estimée et profondeur : choix de Nico ; valeur courante, sans mesure trouvée (30 sur un pied déterré [n=1 plante])")]
PIVOT={"Consoude":(.40,.35,.25)}   # répartition estimée, hors courbe : plante à pivot (décision de Nico, 2026-12-23)
if __name__=="__main__":
    print("| Espèce | Profondeur max (cm) | 0-20 | 20-60 | 60-200 | Source |\n|---|---|---|---|---|---|")
    for n,t,m,s in T:
        f=lambda d:(1-B[t]**min(d,m))/(1-B[t]**min(m,200))
        a,b=f(20),f(60)
        if n in PIVOT: a,b=PIVOT[n][0],PIVOT[n][0]+PIVOT[n][1]
        print(f"| {n} | {m} | {100*a:.0f} % | {100*(b-a):.0f} % | {100*(1-b):.0f} % | {s} |")
