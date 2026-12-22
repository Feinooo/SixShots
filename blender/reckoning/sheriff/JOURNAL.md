# Journal : Sheriff RECKONING

## État (à jour au fil de l'eau)
- [x] Lu : contrats, direction artistique, AnimsReckoning.lua, méthode Dawnlotus, commun_basique.py, studio_rendu.py
- [x] outils_reckoning.py (outils) + build_reckoning.py (dessin) + suite_reckoning.py (contrôles, cuisson, rendus, export)
- [x] Tours 1 à 5 d'auto-critique sur images (avant cuisson)
- [x] UV, cuisson 2048, rendus, export (`RK_ETAPES=tout`, 6 min) : 1re version à 3 h 34, version FINALE à 4 h 01
- [x] verifier_fbx.py : FBX réimporté, charnières rejouées depuis fiche.json seule : 0 erreur, 0 contact
- [ ] montage en direct dans le Blender du user : PAS FAIT (verrou pris puis rendu, rien créé : le pilote a demandé le compte rendu tout de suite)

## Commandes
`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\build_reckoning.py`
- `RK_ETAPES=geo` : géométrie + tous les contrôles (30 s) ; `RK_ETAPES=apercu` + `RK_PLANS=jeu,dos,detail,avant,...` + `RK_ECH=16` + `RK_APERCU_DIR=...` : rendus rapides
- `RK_ETAPES=tout` (défaut) : contrôles, atlas, cuisson, FBX, .blend, triangles.txt, rendus. `RK_ETUDES=1` force les études de contact dans un aperçu.

## Décisions
1. **Contrat > message** : le marbre clair est un marbre BLANC FROID veiné (222, 222, 230), pas un ivoire (= Seraph).
2. **Caméra du jeu** mesurée en (152, 269, 190) mm : elle voit l'oeil depuis (0,42 ; 0,78 ; 0,46). A plat sur le flanc l'oeil serait écrasé :
   son axe est tourné vers l'arrière-gauche (60 deg depuis +Y, 14 deg vers le haut).
3. **Oeil = fuseau de révolution** autour de l'axe des coins : les paupières glissent exactement sur elles-mêmes.
4. **Fléau = collier d'or qui tourne sur la colonne** (pivot = axe du canon), bras balayés vers l'avant + jambes de force : jamais une croix.
5. **Billes** : plateau gauche = marbre NOIR (la faute ; la balance penche de ce côté avec la série), droit = BLANC (l'innocence).
6. **Hausse = fronton brisé** (la brèche est le cran), **guidon = gnomon** ; carcasse = capuchon de marbre noir sculpté.
7. **Maillet** : AnimsReckoning le lève de 30 deg EN PLUS des 24 deg armés à l'inspection (54 deg en tout) : la gorge du capuchon est creusée pour.
8. **Pupille** : le code la rétrécit autour de son centre ; c'est une lentille dont le centre affleure au-dessus de l'iris (elle ne s'y noie pas).

## Tours d'auto-critique
1. (30 165 tri) L'oeil, le maillet et la balance se lisent déjà ; MAIS sourcil d'or qui retombe sous l'oeil = « oeil d'Horus » (symbole réel),
   capuchon bosselé, maillet en gélule, robe plate, chapiteau à coins = oreilles de chat, budget dépassé.
2. (26 486) Liseré redessiné : il longe la gorge du maillet et descend au collet, loin de l'oeil. Maillet tourné (deux bagues, bouton d'or), bras plus
   droits, plateaux de 25 mm. Reste : chapiteau, creux du capuchon, rampants lourds.
3. (21 500) Chapiteau ROND à feuilles lisses ; lame graduée comme un instrument de mesure ; coupes dans la sculpture dense (plus de copeaux) ;
   études de contact à zéro ; gorge du maillet jusqu'à 54 deg.
4. Trou dans la joue du capuchon bouché ; galon brodé d'amandes au dos de la robe ; pupille-lentille ; audit des faces vues de dos (Roblox ne les
   dessine pas) : iris retourné trouvé et corrigé.
5. Veines du marbre noir : les courbes de niveau faisaient des gribouillis -> réseau anguleux qui se ramifie (façon portor) ; tirage choisi sur
   images, un croisement en X retiré.
6. (images cuites de 3 h 34) Veines du dos du capuchon qui dessinaient un signe en visée -> une seule veine en diagonale ; pli de marbre qui finissait
   en copeau contre l'ourlet -> retiré ; anneau de l'iris lu comme un petit sourire en vue de jeu -> bord en 20 rayons courts ; coin de l'amande et
   pointe des paupières qui ressortaient en or dans la gorge du maillet -> amande coupée, coiffe de marbre ; sceaux plus ronds (16 côtés).
7. OR (retour du jeu : crème sous le ciel de Roblox) : (206, 140, 52), lame (222, 158, 66), rugosité 0,34-0,42. Ourlet reposé sur le marbre
   (il s'y noyait par endroits). Veines d'or du marbre laissées telles quelles (demande du pilote : ne pas toucher au marbre).

`verifier_fbx.py` (même commande Blender) : contre-vérification indépendante, écrite à la fin de triangles.txt.
`RK_OUV=80` : aperçu barillet basculé ; `RK_VEINES` : tirage des veines d'or.
