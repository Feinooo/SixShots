# SKINS V3 (2027-01-02) : ANDROMEDA refait d'après une vraie forme de karambit, BLACKTHORN remplace LAST TRAIN

Ce document passe avant `docs/skins_v2/DIRECTION_ARTISTIQUE.md` et `docs/bundles/*` quand il dit autre chose ; tout le reste de ces contrats reste vrai (repères, noms de pièces interdits, budgets, pièges Roblox, cartes, équité, note d'âge).
Consignes de travail (à lire en premier, elles s'appliquent mot pour mot) : `docs/skins_v2/CONSIGNES_AGENTS.md`, avec les dossiers ci-dessous à la place des siens.

## 0. Ce que le user a dit (fait foi)

- Karambit : « c'est **beaucoup trop lent**, toutes les animations sont trop lentes ». La vidéo de référence était **au ralenti** pour montrer les gestes ; il ne veut **aucun geste joué au ralenti**. La même vidéo montre ensuite la vraie vitesse.
- Il a envoyé la photo du karambit qu'il veut : « toujours sous la DA **galaxie**, juste la forme, **le corps doit être comme ça** ». Le Sheriff doit « **bien se marier** avec le karambit », même rareté (MYTHIC).
- LAST TRAIN : supprimé (couteau locomotive ET Sheriff). À la place, un couteau Bowie **EPIC**, « **le même que sur la photo** », avec les gestes de sa vidéo (sortie, inspection **moins longue**, deux coups). Finishers : « je te fais confiance ». Le Sheriff doit « bien se marier » avec lui.
- Il aime ce qui **ressemble vraiment** à sa référence, l'acier réaliste, les vraies pièces usinées. Il a refusé deux fois le décor posé sur une arme (ailes, leurre de pêche, locomotive, bijoux d'or). **Une arme d'abord, le thème ensuite.** SWITCHBACK (`blender/skins_v2/switchback/`) est le niveau validé par lui : « très bon travail ».

**Références privées (dépôt PUBLIC : jamais copiées dans le dépôt, jamais citées par un nom de jeu ou de marque)** : `C:/Users/User/Documents/SixShots_fichiers_prives/skins_v3/reference/`
`karambit.png` (photo, 2000 px), `bowie.png` (image, 512 px), `karambit_VRAIE_VITESSE_sortie_inspection.mp4`, `karambit_ralenti_complet.mp4`, `bowie_complet_60ips.mp4`, planches datées `k_reel.jpg`, `k_lent1.jpg`, `k_lent2.jpg`, `b_sortie.jpg`, `b_inspection.jpg`, `b_coups.jpg`.
Aucun son n'en est tiré. Aucun logo ni marque recopié.

## 1. ANDROMEDA (MYTHIC) : mêmes ids `Andromeda`, `K_Andromeda`

**Une phrase** : un vrai karambit de combat, manche noir quadrillé, dont la lame et l'anneau sont coupés dans un morceau de galaxie.
**Une demi-seconde** : une griffe de ciel étoilé bleu, violet et rose, un manche noir à creux de doigts, un anneau.

### Le couteau : la photo, au pixel (c'est le travail n° 1)
- **Lame** : longue griffe courbe, dos convexe tout d'une courbe, pointe fine qui file, **tranchant du côté creux** : un fil d'acier gris clair net (vrai acier, 8 à 12 % de la hauteur de la lame), petit cran de départ du fil près de la garde. Le plat est bombé, avec une gorge peu profonde qui suit la courbe.
- **Garde** : le haut du manche s'évase en un bec côté tranchant ; une languette ronde remonte sur la lame avec **un petit point rouge**.
- **Manche** : polymère noir **quadrillé fin** (losanges), panneau triangulaire **strié** sous la garde, platine en creux tenue par **deux vis en étoile argent**, **trois creux de doigts** à peau quadrillée plus grosse, dos cranté en haut (fines stries) et en bas (gros crans).
- **Anneau** : plat, à la galaxie comme la lame, **ergot pointu** en bas à gauche, petit méplat au bout.
- **Galaxie** : sur toute la lame et tout l'anneau, d'un bord à l'autre (pas de fenêtre, **plus de filets d'or, plus d'anneau qui orbite, plus de planète, plus de constellation incrustée**). Palette de la v2 (ciel profond, bras spiraux bleus, nébuleuse rose, noyau doré, étoiles de trois tailles, poussières sombres) : **une vraie structure**, un bras spiral qui suit la courbe de la lame, noyau au plus large ;
  jamais un bleu-violet flou. Laque brillante sur acier (rugosité 0,34 à 0,40), étoiles et noyau émissifs. Le manche reste noir, avec à peine quelques poussières d'étoiles dans la platine.
- **Tenue** : celle de la v2, à l'écran (anneau à gauche du poing, lame à droite qui remonte en griffe), toujours dans la géométrie. La photo montre l'autre flanc : c'est le même couteau retourné. Reprendre `blender/skins_v2/andromeda/couteau/` (banc de la tenue, outils, cuisson, peinture).
- **Pièces** : `Teinte_Lame` (lame ET languette intérieure de l'anneau si possible, un seul maillage soudé), `Corps_Anneau`, `Corps_Manche`, `Corps_Vis`. Articulations de `fiche.json` : `Avance`, `Bascule`, `Roulis`, `Anneau`, comme en v2 (mêmes noms, axe au nouveau centre de l'anneau) ; `Galaxie`, `Orbite`, `Planete` disparaissent.

### Le Sheriff (le même objet en revolver)
- **Canon et barillet = la lame** : acier laqué de galaxie, d'un bord à l'autre ; le dessus du canon file en une courbe douce. **Sous le canon, la même griffe** que le couteau, pointe en avant, fil d'acier côté creux, pièce mobile `Griffe`.
- **Carcasse, pontet et crosse = le manche** : même polymère noir quadrillé, panneau strié triangulaire sur le flanc, platine en creux à deux vis étoile argent sur la crosse, creux de doigts, dos cranté, languette ronde au point rouge.
- **Au bas de la crosse, le même anneau** à ergot, en galaxie. Visible autant que le bras le permet.
- Barillet : galaxie, cannelures nettes, liseré d'acier, culots argent. Plus de gyroscope, plus de planètes, plus d'or.
- **Pièces mobiles** : `Griffe` (`Marqueur_AxeGriffe`, pivot en travers, à l'avant de la carcasse) : 0° repliée sous le canon ; s'ouvre vers le bas et l'avant jusqu'à 100°. Zéro collision. Plus la mécanique commune (barillet, grue, chien, détente).

### Gestes : vraie vitesse
Mesures sur la vidéo (secondes) : sortie **0,70** dont 0,45 pour le tour ; inspection **4,5** dont une pose tenue de 2,2 (le premier tour : 0,45 s ; le second : 0,45 s) ; le ralenti est **environ 3 fois** plus lent que la réalité ; un coup traverse l'écran en **0,12 à 0,16 s** en vraie vitesse.
| Geste | Avant | Maintenant |
|---|---|---|
| sortie | 0,85 | **0,60** (le tour en 0,36) |
| inspection | 6,45 | **3,3** (les gestes à la vitesse de la vidéo, la pose tenue ramenée à ≈ 1,1) |
| coups 1, 2, coupe | trop mous | traversée **≤ 0,14 s**, départ franc, retour vif ; cadence et équité imposées par le jeu |
| attentes | 2,3 et 3,0 | **1,3 et 1,5** : un vrai tour autour du doigt, vif ; un roulé du poignet |
| Sheriff : sortie / inspection / attentes | 0,85 / 4,8 / 2,4 et 2,0 | **0,60 / 3,0 / 1,3 et 1,2** : le revolver tourne autour de son anneau comme le karambit, la griffe claque |
Jamais de mouvement qui s'étire pour remplir le temps. Courbes franches : départ vif, arrivée qui claque.
**Série de kills** : le noyau de la galaxie s'allume (1), les bras (2, 3), les étoiles de l'anneau (4), toute la lame respire (5). Plus d'orbite ni de planète. Finishers inchangés (EVENT HORIZON / MILKY WAY, CONSTELLATION / NEW PLANET). Couleurs : Red Giant, Pulsar, Stardust, Wormhole, repeintes sur la nouvelle forme ; l'or n'existe plus (les vis suivent la couleur).

## 2. BLACKTHORN (EPIC) : ids `Blackthorn` (Sheriff), `K_Blackthorn` (couteau)

**Une phrase** : un grand couteau Bowie de survie en acier noirci, dents de scie au dos, manche vert-de-gris boulonné : l'outil qu'on garde trente ans.
**Une demi-seconde** : une longue lame noire à ventre plein, pointe relevée qui brille, des dents sur le dos.
**Ce que ce n'est pas** : ni ronces, ni épines décoratives, ni feuilles : le nom vient des dents du dos. Aucun logo (sur la photo il y a un crâne à cornes : **remplacé** par notre marque gravée, un barillet vu de face, rond à six trous).

### Le couteau : la photo, au pixel
- **Lame** : Bowie large, dos droit avec **une dizaine de dents de scie** irrégulières sur la moitié, puis long contre-tranchant creusé (« clip ») jusqu'à une pointe relevée ; ventre plein ; **gorge** longue et fine le long du dos ; plat acier noirci usé (54 à 74 sur 255, traits de meulage, éclats gris), **large biseau d'acier clair** côté tranchant (120 à 170, fil 214) qui s'élargit vers la pointe ; talon à petit cran ; marque gravée près de la garde.
- **Garde** noire à deux quillons dissymétriques (celui du dos plus court, l'autre recourbé vers la lame).
- **Manche** : plaquettes de micarta **vert-de-gris** (120,132,112 ; creux 74,84,72 ; arêtes frottées 158,166,146), grain de toile visible, galbé (ventre, puis rétréci, puis évasé), **deux boulons ronds** acier noirci à fente, liseré de soie d'acier.
- **Pommeau** noir en bec, avec un téton fileté au bout.
- Tenue : celle du Classic (lame vers la gauche). Pièces : `Teinte_Lame` (un seul maillage soudé, dents comprises), `Corps_Garde`, `Corps_Manche`, `Corps_Boulons`, `Corps_Pommeau`. Aucune pièce mobile ; articulations libres sans pièce propre, comme le karambit v2 (`Avance`, `Bascule`, `Roulis`, `Pivot`), pour que tout le couteau puisse tourner dans la main (il passe en prise inversée pendant la sortie et l'inspection).

### Le Sheriff
- **Canon = la lame** : acier noirci usé, flancs plats, gorge longue, **large biseau d'acier clair** qui court dessous et remonte vers la bouche comme la pointe relevée ; **dents de scie** sur la bande supérieure, entre hausse et guidon, sous la ligne de mire.
- **Carcasse** noire mate ; l'avant du pontet prolongé en petit quillon, comme la garde ; marque au barillet gravée.
- **Crosse** : deux plaquettes de micarta vert-de-gris, même galbe, deux boulons, pommeau noir en bec à téton.
- **Barillet** acier noirci, cannelures dont les arêtes usées brillent, culots laiton vieilli.
- **Ce qui vit** : `Baionnette` (`Marqueur_AxeBaionnette`, pivot en travers sous la bouche) : une courte lame Bowie, la même en petit, repliée sous le canon (0°), qui claque ouverte vers l'avant (180°, ou l'angle maximal sans collision). Sortie, inspection, fermeture du barillet, kills ; **jamais ouverte en visée**.

### Gestes (`bowie_complet_60ips.mp4`, vraie vitesse, à recopier image par image)
- **Sortie** 0,67 s : la main monte du bas à droite, couteau **à l'envers, manche vers le haut**, bascule de la paume, la lame jaillit vers le haut à gauche, se couche à plat.
- **Inspection** : 8 s dans la vidéo ; **3,0 s** chez nous. Garder chaque moment : la lame se dresse, le couteau bascule et se retrouve en prise inversée, plat de la lame le long de l'avant-bras (pose A), la main se lève et montre le fil (pose B), le manche se redresse, le couteau pivote et repart au repos. Une seule fois A et B (la vidéo les fait deux fois), vitesse des transitions = celle de la vidéo.
- **Coup 1** : du haut à droite vers le bas à gauche, traversée 0,13 s. **Coup 2** : la lame surgit du bas à gauche, le poing pousse en avant au centre, sort en bas à droite. Coupe après un kill : libre.
- **Attentes** (libres, 1,2 à 1,5 s) : la lame tourne dans la paume et retombe ; le pouce teste les dents.
- **Sheriff** : sortie 0,60 (la baïonnette claque), inspection 2,8, attentes 1,2, recharge imposée par le jeu. **Série de kills** : des étincelles de meule le long du biseau, de plus en plus longues ; à 5, le biseau rougit une seconde comme à la forge.

### Finishers (un seul chacun : EPIC)
- **Couteau : « PLANTED »** (1,5 s, corps caché à 0,40). Un Bowie géant de 7 studs tombe du ciel pointe en bas et **se plante juste derrière la victime** (0,22) ; le choc la soulève, elle tourne et disparaît dans un nuage de poussière et de copeaux (0,40) ; la lame vibre (note d'acier qui bat), puis s'enfonce et s'efface. Jamais le corps coupé, percé ni écrasé.
- **Sheriff : « ROPED IN »** (1,6 s, corps caché à 0,70). Une corde vert-de-gris part de l'impact, fait quatre tours autour de la victime (0,05 à 0,35), un nœud claque, la corde tire : elle tourne comme une toupie (0,35 à 0,70) et disparaît dans un « pop » ; les boucles vides tombent et s'effacent.
Budget de pièces : celui des EPIC actuels ; rien qui cache un adversaire plus d'un quart de seconde ; règles de `docs/couteaux/AJOUTER_UN_COUTEAU.md` §5 et `docs/bundles/CONTRAT_FINISHERS.md`.

### Quatre couleurs (10 R$)
**Sandstorm** (micarta sable 196,164,118, lame grise grenaillée), **Redwood** (bois rouge sombre verni 112,44,30, boulons laiton, lame satinée claire), **Snowblind** (micarta os 222,218,206, lame polie, boulons bleu acier), **Night Patrol** (micarta bleu nuit 34,48,82, lame noire à trempe violette et bleue). L'acier reste de l'acier. Mêmes noms pour le couteau et le Sheriff.

## 3. Tirs et sons
- ANDROMEDA : mêmes sons, **recalés** sur les nouveaux gestes (sortie, inspection, attentes, recharge si elle change). Tir inchangé.
- BLACKTHORN : `Tir_Blackthorn`, d'après `docs/skins_v2/CONTRAT_TIRS.md` : gros calibre sec et boisé, culasse lourde, **dent de scie** (courte râpe d'acier, 3 à 5 crans très rapides) dans la queue. Jamais proche d'un des 46 tirs existants.
- Préfixes : couteau `KT_`, Sheriff `ST_`.

## 4. Dossiers
| Mission | Dossier |
|---|---|
| Couteau ANDROMEDA | `blender/skins_v3/andromeda/couteau/` |
| Sheriff ANDROMEDA | `blender/skins_v3/andromeda/sheriff/` |
| Couteau BLACKTHORN | `blender/skins_v3/blackthorn/couteau/` |
| Sheriff BLACKTHORN | `blender/skins_v3/blackthorn/sheriff/` |
| Gestes ANDROMEDA (couteau puis Sheriff) | `docs/skins_v3/gestes/andromeda/` |
| Gestes BLACKTHORN (couteau puis Sheriff) | `docs/skins_v3/gestes/blackthorn/` |
| Finishers BLACKTHORN | `docs/skins_v3/finishers/planted/`, `docs/skins_v3/finishers/roped_in/` |
| Sons | `audio/skins_v3/` |
Planches de comparaison avec les références : `C:/Users/User/Documents/SixShots_fichiers_prives/skins_v3/<mission>/`.
Noms dans le jeu : `KnifeMesh_Blackthorn`, `AnimsBlackthorn`, `FinisherBlackthorn`, `BlackthornEffets` ; `SheriffMesh_Blackthorn`, `AnimsSheriffBlackthorn`, `FinisherSheriffBlackthorn`, `SheriffBlackthornEffets`. Un nom de geste contient le nom du skin (`sortieBlackthorn`, `sortieSheriffBlackthorn`).
Masques de lueur pour Roblox : en **gris, un canal** (`_Emissif_Gris.png`).
