# Exemple de 24 s avec les images de test de style-ryuga/moteur/exemple/prepare.py : à remplacer
from outils import *
F(0,"demo:0.5","UN EXTRAIT",.4)
RY(2.2,EX("demo",3),[FEU("LE MOT FORT",2.5)])
T(4.2,"SUSPECT 1 : *ADRIEN*","demo_0")
FICHE(6,"demo_1","LE PASSÉ DE","*NATHALIE*",[("FILLE *ADOPTIVE*",6.5),("CHASSEUSE DE *TRÉSORS*",7.4)])
RY(9,("cards","demo_1",[("demo_0","UN",OR,9.2),("demo_1","DEUX",CY,9.7)]),[PL("COMPARER",9.4,640,118,BLU)])
BD(11.5,[C("L",11.6,"demo_0",Y,"AVANT"),C("Rr",12.3,"demo:1",R,"APRÈS")],"LE *CHOIX*",11.6,links=[("L","Rr",12.6)],slots="d")
BARRES(14.5,"LE DANGER *MONTE*",("demo_0","DANGER",R,.2,1,14.8,16),("demo_1","ESPOIR",B,1,.2,15.2,16.4))
RY(17.5,"demo_0",[("b","PUISSANCE",17.7,10,100,520,1.2)])
BD(20,[C(f"q{i}",20.2+.4*i,f"demo_{i%2}",c,n) for i,(n,c) in enumerate((("ADRIEN",O),("MARINETTE",R),("KAGAMI",Y),("FÉLIX",B)))],"QUI *?*",20.1,slots="q")
F(22.5,"demo:4","À SUIVRE...",22.8,Y)
BRUITS=[("photo",.05,.3),("coeur",4.6,.14)]
DUR=24.0
