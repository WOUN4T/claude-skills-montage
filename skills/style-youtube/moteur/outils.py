# Vocabulaire de plan.py. Coordonnées 1920x1080, instants en secondes.
W,Y,R,O,V,B="#cfd8ea #ffcf3f #ff5a4a #ff8a3a #a98bff #6fb7ff".split()   # blanc jaune rouge orange violet bleu
S=[]
def F(t,src,label=None,tl=None,c=O,**o):
    "extrait plein écran ; options b=luminosité, big=1, mid=1, y=hauteur du texte"
    S.append(dict(t=t,k="full",src=src,label=label,tl=tl or t+.3,c=c,**o))
def T(t,txt,src): "gros titre sur fond flouté ; *mot* = jaune"; S.append(dict(t=t,k="title",txt=txt,src=src))
def C(slot,t,src,c=W,label=None,dim=None): return dict(slot=slot,t=t,src=src,c=c,label=label,dim=dim)
def BD(t,cards,title=None,tt=None,links=(),tags=(),slots=None,**o):
    "tableau sombre ; places : L Rr | t0-t2 | q0-q3 | g0-g3 | P (fiche, à droite) | M (centre) ; slots='d t q g' = cadres vides"
    S.append(dict(t=t,k="board",cards=cards,title=title,tt=tt if tt is not None else -1,links=list(links),tags=list(tags),slots=slots,**o))
def FICHE(t,src,petit,grand,infos,c=O,autres=()):
    "fiche perso : infos=[(texte, instant)], autres=[(src, instant)] pour changer l'image"
    BD(t,[C("P",t+.05,src,c)]+[C("P",i,s,Y) for s,i in autres],head=[[petit,t+.1,58,"#fff",190],[grand,t+.15,120,c,310]],pills=[list(x) for x in infos])
def BARRES(t,titre,a,b):
    "a, b = (src, nom, couleur, valeur début, valeur fin, instant début, instant fin), valeurs 0 à 1"
    S.append(dict(t=t,k="bars",title=titre,cards=[C(f"b{i}",t+.05+.2*i,x[0],x[2],x[1]) for i,x in enumerate((a,b))],v=[list(x[3:]) for x in (a,b)]))
def RY(t,visuel,elements=(),bandeau="",**o):
    "scène du style Ryuga : mêmes visuels et éléments que style_combat.py"
    S.append(dict(t=t,k="full",src="ryuga",ry=[visuel,bandeau,list(elements),o],label=None,tl=t,c=O))
# éléments Ryuga
OR,CY,RD,WH=(255,176,32,255),(70,215,255,255),(255,62,70,255),(240,246,255,255);VIO,BLU=(108,40,190,255),(20,96,200,255)
def PL(s,t0,x=640,y=590,c=RD,z=64): return ("p",s,t0,x,y,c,z)          # plaque colorée
def FEU(s,t0,z=130,x=640,y=520): return ("f",s,t0,z,x,y)                # titre de feu
def EX(f,p,**o): return ("v",f,p,o)                                      # extrait clips/f.mp4

def A(t,nom,**p):
    "animation maison de anim.js ; bruits=[(nom, instant, volume)]"
    S.append(dict(t=t,k="anim",nom=nom,p=p,label=None))
