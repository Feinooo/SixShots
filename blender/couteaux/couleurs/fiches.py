# -*- coding: utf-8 -*-
"""Les fiches des 12 couleurs : noms, idées, teintes de l'interface et des effets. assembler.py en fait palettes_couteaux.json et COULEURS.md.
effets : principal, clair, sombre, second = les rôles lus par CouleursSkins (voir ancres.py). lumieres : teintes qui ont leur propre rôle.
fond_icone (icones.py seulement) : centre et bord du fond de l'icône de produit, quand la lueur se confondrait avec le couteau."""

FICHES = [
    # ------------------------------------------------------------------ WINGBEAT : d'autres vrais papillons
    dict(base="Monarch", cle="Morpho", fond_icone=((30, 180, 230), (18, 38, 128)), court="Morpho", idee="Le grand papillon bleu des tropiques : ses ailes sont en métal bleu qui vire au turquoise.",
         matiere="Ailes de métal bleu irisé, laque noire, revers brun à ocelles ; lame bleuie à la flamme, du violet au paille jusqu'à l'acier nu", lueur="Bleu électrique",
         pastille=(22, 104, 246), corps=(18, 96, 240), crosse=(20, 18, 30), detail=(196, 204, 216), accent=(28, 190, 255),
         effets=dict(principal=(24, 104, 235), clair=(96, 190, 235), sombre=(18, 38, 128), second=(30, 180, 230))),
    dict(base="Monarch", cle="LunaMoth", court="Luna Moth", idee="Le papillon lune : ailes vert d'eau, bord prune, et un croissant de lune dans chaque aile.",
         matiere="Écailles vert d'eau poudrées, cadre prune, points et lunes jaunes ; acier clair gravé d'or", lueur="Vert tendre, revers lilas",
         pastille=(116, 220, 150), corps=(116, 216, 150), crosse=(104, 34, 86), detail=(255, 206, 66), accent=(150, 235, 140),
         effets=dict(principal=(70, 205, 116), clair=(176, 226, 120), sombre=(104, 34, 86), second=(232, 186, 50))),
    dict(base="Monarch", cle="Glasswing", court="Glasswing", idee="Le papillon de verre : on voit à travers ses ailes, serties dans du cuivre rose.",
         matiere="Verre à reflets, cuivre rose poli (métal), vis d'acier ; acier de la base, gravé d'une plume bleue", lueur="Bleu glacé, revers corail",
         pastille=(226, 156, 130), corps=(150, 214, 232), crosse=(204, 132, 114), detail=(138, 148, 164), accent=(110, 200, 226),
         effets=dict(principal=(70, 176, 206), clair=(160, 212, 222), sombre=(48, 96, 124), second=(226, 158, 134))),
    dict(base="Monarch", cle="Peacock", fond_icone=((46, 104, 235), (40, 34, 130)), court="Peacock", idee="Le paon-du-jour : velours rouge et quatre grands ocelles bleus pour faire peur aux oiseaux.",
         matiere="Velours rouge brique, cadre brun, ocelles bleus cerclés de jaune ; acier gris gravé d'or", lueur="Rouge braise, ocelles bleus",
         pastille=(204, 28, 34), corps=(190, 28, 26), crosse=(58, 40, 38), detail=(250, 210, 112), accent=(235, 60, 44),
         effets=dict(principal=(228, 40, 30), clair=(236, 176, 92), sombre=(40, 34, 130), second=(46, 104, 235))),
    # ------------------------------------------------------------------ BIG CATCH : d'autres leurres, d'autres poissons de lac
    dict(base="BigCatch", cle="FireTiger", fond_icone=((250, 112, 20), (110, 34, 10)), court="Fire Tiger", idee="La peinture de leurre la plus connue des pêcheurs : jaune fluo, ventre orange, rayures de tigre.",
         matiere="Peinture fluo sur écailles, rayures noires, anneau d'acier bruni et bague d'aluminium vert acide ; lame rayée à l'acide", lueur="Aucune (couleurs fluo)",
         pastille=(208, 232, 36), corps=(204, 230, 40), crosse=(255, 104, 16), detail=(186, 224, 44), accent=(190, 240, 40),
         effets=dict(principal=(184, 218, 44), clair=(226, 240, 130), sombre=(80, 112, 16), second=(110, 205, 96))),
    dict(base="BigCatch", cle="Bobber", fond_icone=((60, 160, 215), (20, 50, 110)), court="Bobber", idee="Le bouchon qui flotte sur le lac : une moitié rouge, une moitié blanche, une bague bleu nuit.",
         matiere="Émail brillant rouge et blanc sur écailles (plus de métal dans le corps), acier chromé ; gravure bleu nuit", lueur="Aucune",
         pastille=(228, 36, 36), corps=(214, 26, 26), crosse=(244, 242, 234), detail=(196, 201, 208), accent=(235, 60, 50),
         effets=dict(principal=(218, 216, 210), clair=(250, 248, 240), sombre=(34, 56, 122), second=(98, 170, 204))),
    dict(base="BigCatch", cle="Bluegill", court="Bluegill", idee="Le crapet bleu, le petit poisson que tout le monde attrape en premier : écailles bleues, poitrail orange.",
         matiere="Écailles bleu ardoise irisées, poitrail orange, joues à vermicules turquoise, bague de cuivre ; lame bleuie près de la queue", lueur="Aucune",
         pastille=(66, 98, 206), corps=(80, 108, 200), crosse=(244, 124, 24), detail=(214, 126, 66), accent=(90, 170, 246),
         effets=dict(principal=(220, 144, 62), clair=(170, 214, 244), sombre=(38, 54, 146), second=(84, 160, 204))),
    dict(base="BigCatch", cle="RainbowTrout", fond_icone=((80, 190, 190), (40, 60, 110)), court="Rainbow Trout", idee="La truite arc-en-ciel : écailles d'argent, large bande rose et poivre noir sur le dos.",
         matiere="Écailles de métal argent et rose (feuille holographique), dos sarcelle, nageoires roses mouchetées ; gravure prune", lueur="Aucune (reflets des écailles)",
         pastille=(246, 120, 166), corps=(240, 130, 172), crosse=(88, 146, 150), detail=(196, 200, 210), accent=(255, 120, 170),
         effets=dict(principal=(220, 128, 168), clair=(250, 214, 228), sombre=(92, 54, 124), second=(120, 200, 200))),
    # ------------------------------------------------------------------ LAST TRAIN : d'autres locomotives
    # lumieres : eteint, allume, plein_feu = le foyer à 0, 3 et 5 kills ; vapeur = les bouffées du couteau ; fumee = la vapeur du finisher ;
    # volume = la masse sombre du train fantôme du finisher (ses arêtes en Neon sont « principal »)
    dict(base="LastTrain", cle="GoldenSpike", fond_icone=((60, 90, 170), (24, 30, 70)), court="Golden Spike", idee="Le clou d'or qui a terminé la première grande ligne de chemin de fer : une locomotive toute en or.",
         matiere="Châssis d'or gravé en losanges, cheminée et cadres d'acier bruni, roues ivoire ; dos et fil de la lame dorés, plat en acier", lueur="Or fondu",
         pastille=(236, 180, 62), corps=(222, 162, 58), crosse=(236, 222, 190), detail=(96, 98, 110), accent=(255, 190, 60),
         effets=dict(principal=(200, 134, 26), clair=(200, 160, 88), sombre=(96, 66, 24), second=(200, 168, 112)),
         lumieres=dict(eteint=(72, 40, 6), allume=(204, 130, 16), plein_feu=(235, 178, 44), vapeur=(255, 248, 232), fumee=(226, 216, 194), volume=(108, 88, 56))),
    dict(base="LastTrain", cle="Snowplow", court="Snowplow", idee="Le chasse-neige : il passe quand plus rien ne passe. Blanc, orange, et un feu bleu glace.",
         matiere="Émail blanc givré, cheminée et bielle orange de sécurité (peinture, plus de laiton), roues bleues, neige posée dessus ; acier givré", lueur="Bleu glace",
         pastille=(236, 242, 248), corps=(226, 234, 242), crosse=(244, 108, 14), detail=(34, 84, 168), accent=(60, 170, 255),
         effets=dict(principal=(34, 132, 200), clair=(110, 176, 200), sombre=(24, 50, 100), second=(200, 104, 30)),
         lumieres=dict(eteint=(8, 32, 74), allume=(20, 120, 204), plein_feu=(70, 180, 235), vapeur=(236, 247, 255), fumee=(204, 220, 236), volume=(84, 112, 150))),
    dict(base="LastTrain", cle="Turquoise", court="Turquoise", idee="Un bijou de l'Ouest : la locomotive est taillée dans une turquoise et sertie d'argent.",
         matiere="Pierre turquoise à veines brunes, argent poli et noirci, roues corail ; barreaux d'argent, numéro incrusté de pierre", lueur="Feu vert (le cuivre brûle en vert, et la turquoise contient du cuivre)",
         pastille=(40, 190, 180), corps=(44, 176, 170), crosse=(236, 96, 72), detail=(206, 211, 220), accent=(110, 232, 80),
         effets=dict(principal=(24, 172, 156), clair=(112, 200, 184), sombre=(16, 72, 76), second=(200, 120, 96)),
         lumieres=dict(eteint=(8, 50, 16), allume=(34, 168, 48), plein_feu=(112, 226, 70), vapeur=(240, 253, 250), fumee=(200, 220, 218), volume=(52, 98, 106))),
    dict(base="LastTrain", cle="NightOwl", court="Night Owl", idee="Le dernier train de la nuit est un hibou : des plumes violettes, et deux roues jaunes comme ses yeux.",
         matiere="Émail violet à plumes, argent, roues jaunes à pupille noire ; acier un peu violet, numéro jaune", lueur="Rose néon",
         pastille=(112, 74, 200), corps=(98, 66, 178), crosse=(255, 204, 36), detail=(198, 202, 218), accent=(245, 80, 190),
         effets=dict(principal=(132, 74, 200), clair=(200, 160, 52), sombre=(50, 30, 96), second=(200, 150, 30)),
         lumieres=dict(eteint=(70, 10, 52), allume=(204, 36, 136), plein_feu=(235, 86, 182), vapeur=(250, 244, 255), fumee=(216, 208, 230), volume=(74, 62, 118))),
]
