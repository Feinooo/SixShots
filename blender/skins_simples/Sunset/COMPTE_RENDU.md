# Sunset (titane anodise, coucher de soleil)
- Intention : skin de palette et de matieres, degrade de chauffe le long de l'arme (or crosse -> cuivre -> magenta -> violet canon), sans motif dessine.
- Corps : Metal 0,92, rugosite 0,24-0,42 (brossage longitudinal : bruit etire sur Y) ; couleur via Texture Coordinate Object -> Separate Y -> Map Range -> ColorRamp (violet 128,58,206 / magenta 226,36,140 / cuivre 244,108,34 / or 255,188,52).
- Detail : titane gris (150,156,166), Metal 1, rug 0,3 ; cuivre : or (240,178,60) ; crosse : gunmetal (60,62,72) + quadrillage fin en relief (Checker + Bump), matCrosse Metal.
- Neons (235,100,74), orange-rose (canal fort <= 235, un canal <= 140 : pas de brulure). Verre par defaut.
- Couteau : garde magenta (222,34,138) Metal reflet 0,15, manche gunmetal (58,60,70), stries (40,42,50) DiamondPlate, lame acier normale.
- Auto-critique : 1re version trop orange/or, violet quasi invisible ; stops du degrade decales (violet 0-0,26, magenta 0,5, cuivre 0,74, or 0,96) -> violet et magenta lisibles sur le canon.
- A surveiller en jeu : la vue FPS montre surtout l'arriere (or/cuivre) et le canon en perspective ; le violet pourrait ternir. Le degrade depend des coordonnees Objet, bake OK sans couture visible.
- Aucun outil manquant dans commun_skin.py ; l'apercu en direct n'a pas ete lance (verrou non pris), le script le gere (EN_DIRECT).
