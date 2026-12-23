# Exemple de 12 s : images generees par prepare.py, a remplacer par de vraies images
DUR = 12.0; G = OR; FIX = []; SOUS_TITRES = False
P = lambda s, t0, x=640, y=590, c=None, z=64: ("p", s, t0, x, y, c or RD, z)
X = lambda s, t0, z=130, x=640, y=520: ("f", s, t0, z, x, y)
V = lambda f, p, **o: ("v", f, p, o)
SC = [
 (0.0, "demo_0", "MON SUJET", [X("LE TITRE", .4)]), (2.2, V("demo", 0), "MON SUJET", [P("UN EXTRAIT", 2.5, c=BLU)]),
 (4.4, ("cards", "demo_1", [("demo_0", "UN", G, 4.6), ("demo_1", "DEUX", CY, 5.2)]), "MON SUJET", [P("COMPARER", 4.8, 640, 118, BLU)]),
 (7.0, ("fiche", "demo_1", "FICHE", [("CONCEPT", "LA LUMIÈRE", 7.2), ("ARME", "UN BOUCLIER", 7.7), ("POUVOIR", "UNE ONDE", 8.2)]), "MON SUJET", []),
 (9.6, "demo_0", "MON SUJET", [("b", "PUISSANCE", 9.8, 10, 100, 520, 1.2)]),
]
