# Direction artistique : MONARCH, BIG CATCH, QUICKDRAW, LAST TRAIN

Écrite le 2026-12-31, avant toute modélisation. Règles communes : [CONTRAT_COMMUN.md](CONTRAT_COMMUN.md). Format des gestes et des
modules : [AJOUTER_UN_COUTEAU.md](AJOUTER_UN_COUTEAU.md). Contours exacts : `silhouettes.py` (tableaux `monarch`, `big_catch`,
`quickdraw`, `last_train`). Chronologies contrôlées des pièces mobiles : `gestes_pieces.py`.

| | Rareté | Une phrase | Ce qu'on reconnaît en une demi-seconde |
|---|---|---|---|
| **MONARCH** | LEGENDARY | Un couteau papillon dont les deux manches sont les ailes d'un vrai monarque. | Une lame en feuille qui sort de deux ailes orange cernées de noir |
| **BIG CATCH** | EPIC | Un leurre de pêche de collection, verni et lourd, dont l'hameçon est une vraie lame de karambit. | Un anneau en haut, un grand crochet d'acier en bas |
| **QUICKDRAW** | RARE | Le couteau le plus rapide de l'Ouest : on pousse, il claque. | Une aiguille droite, sans garde, aux couleurs du titane chauffé |
| **LAST TRAIN** | MYTHIC | Un grand Bowie forgé avec les pièces de la dernière locomotive à vapeur. | Une lame énorme à pointe relevée, une cheminée, deux roues qui tournent |

---

## 0. À lire par tout le monde

### 0.1 Le repère et les signes

- Modèle Blender : `-y` = vers la pointe, prise en `y = 0`, pointe du Classic en `y = -2,30` ; `z+` = **bas** de l'écran, `z-` = haut ;
  `x-` = vers l'œil. 1 unité = 1 stud dans la vue. À 1080p, 1 unité = 156 px le long de la lame, 168 px en hauteur.
- Pour les articulations, dans le repère de l'outil, tous les pivots des quatre couteaux ont `direction = Vector3.xAxis`, sauf « Roulis ».
  Dans `fiche.json` (repère Blender), cette même direction s'écrit `[-1, 0, 0]`, et `Vector3.zAxis` s'écrit `[0, 1, 0]`.
- Tous les temps sont en **secondes**. Pour un geste (sortie, inspection, attente), le module attend 0 à 1 : divisez par la durée.
- Toutes les longueurs (glisse, main décalée) sont dans l'échelle où prise -> pointe = 2,3. À l'intégration, vérifiez si `glisse` attend
  cette échelle ou celle de la vue (`ECHELLE_VUE`, 0,25) : je ne l'ai pas testé.
- **Angles : + = sens inverse des aiguilles d'une montre à l'écran.** La lame pointe à gauche : + la fait descendre, - la fait monter.
  C'est aussi le signe de `flip`.
- Courbes citées : `doux` (par défaut), `lin`, `vif` (freine), `lent` (accélère).

### 0.2 Ce que le poing laisse voir (mesuré dans `mesures_classic.py`)

Au repos, **tout ce qui est à `y > -0,45` est caché par le poing**. On voit de -0,45 à -2,30, et ce qui dépasse au-dessus du poing
(`z < -0,9`). Donc le thème vit **devant** le poing. C'est pour ça que les pivots du MONARCH, le manche du QUICKDRAW, le foyer et les
roues du LAST TRAIN sont avancés. Ne mettez pas de temps dans les pommeaux : ils se voient à l'inventaire et chez les autres, pas en jeu.

### 0.3 Le trajet imposé des coups

Position de la **moitié de lame** du Classic, en % de l'écran (x depuis la gauche, y depuis le haut), 16:9 :

| Coup 1 | 0,000 | 0,027 | 0,043 | 0,060 | 0,077 | 0,093 | 0,110 | 0,143 | 0,160 | 0,177 |
|---|---|---|---|---|---|---|---|---|---|---|
| x, y | 99, 43 | 86, 35 | 67, 42 | 60, 47 | 56, 51 | 51, 55 | 43, 64 | 33, 76 | 28, 83 | 21, 96 |

| Coup 2 | 0,075 | 0,092 | 0,109 | 0,125 | 0,142 | 0,159 | 0,192 | 0,242 | 0,292 | 0,342 | 0,392 | 0,425 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x, y | 10, 96 | 21, 78 | 32, 65 | 41, 58 | 50, 54 | 56, 54 | 63, 56 | 73, 63 | 80, 70 | 87, 77 | 91, 83 | 93, 90 |

- **Les mains gardent le trajet du Classic** : `piste` et `pisteG` ne s'écrivent pas, le module les reprend tout seul. On n'ajoute que
  `flip`, `roule` et `pieces` (moments en **secondes**).
- **Pendant la frappe** (coup 1 : 0 à 0,19 s ; coup 2 : 0,06 à 0,45 s), la lame est ouverte et verrouillée. Aucune pièce ne bouge.
- La lame est **hors de l'écran** de 0,18 à 0,55 s (coup 1) et de 0,44 à 0,54 s (coup 2). C'est là qu'on prépare le retour.
- Quand on enchaîne, le coup suivant part à **0,48 s**. Coup 1 : on peut préparer dès 0,24 s (le coup 2 n'apparaît qu'à 0,075 s, les
  pièces ont 0,08 s pour se remettre). Coup 2 : **rien avant 0,50 s**, car le coup 1 se voit dès sa première image.
- Le retour visible (0,55 à 0,78 s) est l'endroit où chaque couteau montre son caractère.
- Son du coup : 0,187 s (coup 1), 0,189 s (coup 2), comme aujourd'hui.

### 0.4 La coupe du finisher (`COUPS[3]`)

Elle part 0,30 s après le kill et dure 0,80 s. La lame va de gauche à droite et passe le milieu de l'écran à **0,20 s**, soit 0,50 s
après le kill. Jusqu'à 0,24 s, on ne touche à rien. Après, chaque couteau fait son petit geste.

### 0.5 Règles pour les tours

- Le bras n'a pas de doigts et le poing est un bloc. Un couteau qui tourne à sa place le traverse : jusqu'à 51 % du MONARCH et 79 % du
  BIG CATCH dans le bras. **Avancé de 0,85 stud vers l'œil, il passe devant** (0 % à partir de 0,80). D'où une première articulation
  « Avance » (`glisse`, `Vector3.xAxis`, 0 à 0,85), dont tout le reste est l'enfant. Le couteau roule sur le dos de la main, puis
  rentre dans la paume au moment du dernier claquement.
- Jamais plus de 1 950°/s pour une pièce visible (32° par image à 60 images/s) : au-delà, on ne lit plus rien.
- Aucune figure ne cache le réticule (cercle de 40 px, contrôlé par script). Pour le BIG CATCH, il faut baisser la main pendant les tours.
- Toute figure finit à 0 (ou ±360) : couteau ouvert, prêt.

### 0.6 Matières : les valeurs communes

| Matière | Couleur de base (RVB) | Métal | Rugosité |
|---|---|---|---|
| Plat de lame, acier satiné | 188, 194, 204 | 1 | 0,40 |
| Biseau et bandes `Poli_*` | 214, 219, 227 | 1 | 0,33 |
| Creux de gravure sur acier | 112, 118, 130 | 1 | 0,50 |

Jamais sous 0,32 de rugosité, jamais de métal plus sombre que 85. Aucune fente entre `Teinte_Lame` et ses bandes : elles se
recouvrent de 0,004.

---

## 1. MONARCH (papillon, LEGENDARY)

### 1.1 Silhouette

Proportions, comparées au Classic (lame 1,82 de long, 0,318 de haut) :

- **Lame** : de `y = -0,98` à la pointe (-2,30 ; -0,016). 1,32 de long (0,73 fois), 0,292 de haut au plus large (0,92 fois).
  C'est une **feuille** : étroite au talon (0,21), ventre à `y = -1,58`, puis pointue. Épaisseur 0,058.
  - fil (haut de l'écran) : (-1,10 ; -0,118) (-1,32 ; -0,158) (-1,58 ; -0,170) (-1,84 ; -0,146) (-2,08 ; -0,090) (-2,30 ; -0,016)
  - dos (bas) : (-1,06 ; 0,092) (-1,32 ; 0,118) (-1,60 ; 0,122) (-1,86 ; 0,098) (-2,10 ; 0,052)
- **Manches** : 1,55 de long, de `y = -1,065` à 0,48. Chacun est une aile en deux lobes. Contour du Manche A (bas de l'écran) :
  (-1,055 ; 0,120) (-0,88 ; 0,205) (-0,76 ; 0,275) (-0,64 ; 0,352) **(-0,50 ; 0,390)** (-0,36 ; 0,355) (-0,27 ; 0,280, le creux entre
  les deux lobes) (-0,13 ; 0,345) (0,05 ; 0,365) (0,22 ; 0,300) (0,455 ; 0,065) (0,480 ; -0,010). Manche B = miroir (`z` devient `-z`).
- **Le jour entre les ailes** : un vide en amande de 0,08 de haut, de `y = -0,93` à -0,46. Il est indispensable. Sans lui, les deux
  manches fondent en une seule goutte et on ne lit plus « couteau papillon ».
- Ouvert et en main, on voit 1,32 de lame et 0,55 d'ailes.

### 1.2 Pièces mobiles

Deux pivots **au bord du talon**, comme un vrai balisong : `Marqueur_AxeLame` (y -0,98 ; z 0,085) et `Marqueur_AxeMancheB`
(y -0,98 ; z -0,085).

| Articulation | Parent | Type | Course | Pièces |
|---|---|---|---|---|
| Avance | aucun | glisse, vers l'œil | 0 à 0,85 | (aucune à elle, voir Roulis) |
| Roulis | Avance | pivot, axe de la lame (`Vector3.zAxis`, `Marqueur_AxeRoulis` en y -0,98 ; z 0) | ±360 | `Corps_MancheA`, `Corps_JadeA`, `Corps_PivotA` |
| Lame | Roulis | pivot | 0 (ouvert) à 180 (fermé) | `Teinte_Lame`, `Poli_Biseau`, `Corps_Talon` |
| MancheB | Lame | pivot | 0 (ouvert) à 180 (fermé) | `Corps_MancheB`, `Corps_JadeB`, `Corps_PivotB` |

- Le **Manche A** reste dans la main. La lame tourne sur lui, et le Manche B tourne sur la lame. C'est la vraie mécanique : chaque
  pièce a son axe et son élan. Aucune ne fait plus de 180° autour de son pivot (deux butées sur le talon, comme en vrai).
- **Épaisseurs emboîtées**, pour que rien ne se traverse : lame |x| ≤ 0,029 ; flasques du Manche B |x| de 0,035 à 0,070 ; flasques du
  Manche A |x| de 0,076 à 0,111. Fermé, les ailes se superposent et cachent 98 % de la lame (mesuré).
- Pas de loquet qui pend : la fermeture est un cran à ressort dans l'épaisseur du manche.

### 1.3 Palette et matières

| Zone | RVB | Matière |
|---|---|---|
| Panneaux d'aile, bord | 212, 82, 10 | non métal, rugosité 0,38 |
| Panneaux d'aile, cœur | 235, 138, 30 | idem, émissif (235, 118, 20) à 35 % au cœur, 0 au bord |
| Cadre et nervures | 24, 22, 25 | non métal (0), rugosité 0,45, laque noire |
| Points du bord | 236, 232, 222 | non métal, rugosité 0,5 |
| Intérieur jade | 30, 132, 98 | non métal, rugosité 0,34 |
| Points d'or du jade | 216, 166, 72 | métal 1, rugosité 0,36 |
| Pivots (2 vis à tête ronde, Ø 0,09) | 216, 166, 72 | métal 1, rugosité 0,36 |

- **« Laissent passer la lumière » = peint, pas transparent.** Un vrai panneau translucide perd le contour noir et se trie mal devant
  le bras. Panneau opaque, dégradé clair au cœur, émissif doux : l'œil lit un vitrail d'ambre.
- Cinq cellules par aile. **Nervures de 0,022 au moins** (3 à 4 px), en relief de 0,006. Bord noir de 0,055 avec **une** rangée de
  points blancs de Ø 0,032 à 0,042 (5 à 7 px), 7 visibles par aile. Plus petit, ça disparaît en jeu.
- Lame gravée d'une nervure centrale et de 5 paires de nervures courbes, traits de 0,012, creux de 0,004.
- Jade : faces intérieures des flasques et chant intérieur. On ne le voit **que** pendant les tours et le roulis.
- Usure : presque rien. Fin liseré clair sur les arêtes du cadre, deux micro-rayures près des pivots.
- 9 000 à 11 000 triangles, atlas 2048 avec émissif.

### 1.4 Gestes

Toutes ces clés sont dans `gestes_pieces.py`, contrôlées : poing traversé 0,7 % au plus, réticule jamais caché, fin à 0.
L = Lame, B = MancheB, Av = Avance, Ro = Roulis, F = flip. Temps en secondes.

**Sortie (0,85 s, on frappe dès 0,16 s)**

| Temps | Ce qu'on voit | Pièces |
|---|---|---|
| 0,00 à 0,14 | Il monte **fermé** du bas à droite, en pivotant dans la paume | F 95 à 0 ; L 180, B 180 ; Av 0,85 |
| 0,10 à 0,25 | La lame tombe des manches, l'aile B la quitte | L 180 à 90 ; B 180 à 90 (départ 0,14) |
| **0,25 à 0,33** | **LE MONARQUE** : ailes à l'horizontale, lame en bas, un petit battement | L 90, 78, 96 ; B 90, 102, 84 |
| 0,33 à 0,40 | L'aile B se rabat contre la lame, tic | L à 56 ; B à 172 |
| 0,40 à **0,57** | Grand fouet : tout s'ouvre et se verrouille, **CLAC** | L à 0 ; B à 0 |
| 0,57 à 0,64 | Il rentre dans la paume, petit choc sourd | Av à 0 |
| 0,64 à 0,85 | Rebond de 2°, calme | |

Si on frappe à 0,16 s, les pièces rejoignent l'ouvert en 0,08 s : la lame est droite avant de passer le milieu de l'écran (0,093 s).

**Coup 1** : trajet du Classic, lame verrouillée. De 0,24 à 0,42 s (hors écran), B passe à 165 et Av à 0,85. Au retour, on le voit
revenir à moitié fermé. De 0,53 à **0,67**, l'aile B claque en place. Av à 0 à 0,73.
**Coup 2** : même règle, autre retour. De 0,50 à 0,54 s, L passe à 70, et de 0,56 à **0,66** la lame se redresse d'un coup de poignet.
**Coupe du finisher** : à 0,24 s, l'aile B se soulève à 25° puis retombe à 0,38 s, comme si le petit monarque venait d'en partir.

**Inspection A, « LE BATTEMENT » (2,30 s)**

| Temps | Ce qu'on voit | Pièces |
|---|---|---|
| 0,00 à 0,12 | Le couteau glisse devant le poing | Av 0,85 |
| 0,12 à **0,30** | L'aile B fait le tour et se ferme sur la lame, tic | B 0 à 180 |
| 0,30 à 0,58 | Tout descend, puis B s'ouvre | L 0 à 90 ; B 180 à 90 |
| **0,58 à 0,74** | **Le monarque**, un battement lent | L 90, 78, 96 ; B 90, 102, 84 |
| 0,74 à **0,90** | Il se referme, clac sourd | L et B à 180 |
| 0,90 à 1,22 | Fermé, un tour complet dans la paume | F 0 à -360 |
| 1,24 à **1,58** | Double ouverture, CLAC | L à 90 puis 0 ; B à 172 puis 0 |
| 1,58 à 1,86 | Tour sur sa longueur : éclair d'acier, de jade et d'or | Ro 0 à 360 |
| 1,86 à 2,30 | Rentre dans la paume, retour au repos | Av à 0 |

**Inspection B, « LA CHRYSALIDE » (2,50 s)**

| Temps | Ce qu'on voit | Pièces |
|---|---|---|
| 0,10 à **0,26** | La lame rentre dans l'aile A, tic | L 0 à 180 |
| 0,26 à **0,42** | L'aile B retombe dessus, clac sourd | B 0 à 180 |
| 0,42 à 0,80 | Fermé, à la verticale : **la chrysalide**. Elle frémit deux fois et montre son jade | F à 84 ; L et B 180, 168, 180, 164 |
| 0,80 à 0,98 | Elle éclôt | F à 0 ; L et B à 90 |
| **0,98 à 1,16** | **Le monarque**, un battement | L 90, 78, 98 ; B 90, 102, 82 |
| 1,16 à **1,32** | Il s'ouvre, clac | L et B à 0 |
| 1,32 à 1,64 | Aile puis lame : refermé | B à 180, puis L à 180 |
| 1,68 à **1,86** | Ouverture d'un seul fouet, CLAC | L et B à 0 |
| 1,86 à 2,14 | Tour sur sa longueur, dans l'autre sens | Ro 0 à -360 |
| 2,14 à 2,50 | Rentre dans la paume, retour | Av à 0 |

**Attente A (1,10 s)** : l'aile B s'ouvre à 62° et retombe (0,46), s'ouvre à 50° et retombe (0,86). Deux petits tics.
**Attente B (1,70 s)** : l'aile B se ferme lentement sur la lame (0,42), la lame plonge de 34° et remonte (0,84), l'aile se rouvre (1,08).

### 1.5 Sons

Léger, précis, jamais métallique au point de fatiguer. Un fichier par geste, coupé en 0,05 s si le geste s'arrête.

| Fichier | Durée | Moments et couleur |
|---|---|---|
| `MN_Sortie` | 0,75 | 0,02 souffle ; 0,24 et 0,33 froissement d'aile (bruit 2 à 5 kHz, -20 dB) ; 0,40 tic ; **0,57 CLAC d'ouverture** ; 0,63 choc mat |
| `MN_Swish_1`, `MN_Swish_2` | 0,40 | sommet à 0,04 ; aussi doux que les swishs du Classic, avec un souffle d'aile dans la traînée |
| `MN_Retour_1`, `MN_Retour_2` | 0,15 | joués à 0,67 et 0,66 s du coup ; tic léger, à -8 dB du CLAC |
| `MN_InspectA` | 1,95 | tic 0,30 ; aile 0,64 ; clac sourd 0,90 ; souffle 1,05 ; **CLAC 1,58** ; léger tintement 1,72 ; choc mat 1,95 |
| `MN_InspectB` | 2,25 | tic 0,26 ; clac sourd 0,42 ; frémissements 0,65 et 0,76 ; aile 1,06 ; clac 1,32 ; tic 1,48 ; clac sourd 1,64 ; **CLAC 1,86** ; choc mat 2,23 |
| `MN_AttenteA`, `MN_AttenteB` | 0,95 / 1,15 | tics 0,46 et 0,86 ; tic 0,42, tic 1,08. Très bas (-12 dB) |
| `MN_Kill_1` à `_5` | 0,6 à 0,9 | posés **sur** le son de kill commun, à -6 dB : 1 à 5 notes de lame de bois et de verre (ré, mi, fa dièse, la, si), chacune avec un battement d'aile. Ça monte, ça ne devient jamais plus fort que le kill |
| `MN_Finisher` | 2,60 | voir 1.6 |

**Deux claquements différents** : ouverture = clair et sec (2,6 et 5,1 kHz, 60 ms). Fermeture = plus grave et feutré (900 Hz, 40 ms).

### 1.6 Finisher : BUTTERFLY EFFECT (2,60 s, un seul)

L'humour vient du contraste : un tout petit papillon, un silence, une énorme bourrasque.

| Temps depuis le kill | Déroulé |
|---|---|
| 0,00 à 0,30 | La victime part mollement en arrière puis se fige, comme la coupe commune. Teinte ambrée légère, pas blanche |
| 0,50 | La lame passe **devant** elle sans la couper. Un point de lumière orange quitte la pointe : c'est le monarque |
| 0,50 à 0,95 | Il vole en boucle, 3 battements, et se pose **sur la tête**. Envergure 1,1 stud |
| 0,95 à 1,35 | **Silence.** Il replie ses ailes. Rien ne bouge. La victime est toujours figée, penchée |
| 1,35 à 1,50 | Il ouvre lentement les ailes |
| **1,50** | **Il bat des ailes. Une fois.** |
| 1,50 à 1,75 | La bourrasque : 3 croissants d'air orange, 5 à 7 studs de large, 2,5 de haut, filent à l'**horizontale**, dans le sens opposé au tueur |
| 1,52 à 1,95 | La victime est emportée comme une feuille : 9 studs, monte de 2,5, un tour et demi. Elle s'effrite en écailles de lumière dès 1,70 |
| **1,95** | `eclat` : le corps a disparu. Il reste 50 écailles orange de 0,15 à 0,35 stud qui planent |
| 1,60 à 2,40 | Le monarque, reculé de 0,5 stud par son propre vent, se secoue, puis s'envole et s'efface |
| 2,60 | Fin, rien au sol |

- **De près** : le papillon posé, ses ailes qui se lèvent. **De loin** : l'éclair orange et les croissants de 6 studs qui filent.
- **Mur** : un rayon part dans le sens du vent. Trajet = distance au mur moins 1,5, 9 au plus. S'il reste moins de 3 studs, on essaie à
  60° puis 90° à gauche et à droite et on prend le plus libre. Si tout est bouché, elle tourne sur place et s'effrite.
- **Plafond** : la montée s'arrête 0,5 stud dessous. S'il y a moins de 1,2 stud au-dessus de la tête, le papillon se pose sur l'épaule
  côté tueur. **En l'air** : tout se joue autour du corps figé à sa place, rien n'est posé au sol.
- Couleurs : ailes (235, 118, 20), écailles (235, 104, 14) vers (150, 52, 8), croissants (235, 132, 40) à 45 % d'opacité au plus.
  Aucun autre insecte, jamais de nuée. Le vent ne pousse aucun joueur et ne bouge pas la caméra.
- Son `MN_Finisher` : 0,50 petite cloche de bois ; 0,55 / 0,70 / 0,85 trois battements minuscules ; 0,95 posé, puis **vrai silence** ;
  **1,50 un seul « flap » suivi d'un souffle énorme**, grave et rond, qui s'éloigne ; 1,70 à 2,40 écailles qui tintent très bas.

---

## 2. BIG CATCH (karambit, EPIC)

### 2.1 Silhouette

- **Tenue** : anneau en haut, lame en bas, le manche traverse le poing presque à la verticale. On voit l'anneau au-dessus du poing, la
  tête du poisson, puis la queue et la lame.
- **Anneau** : centre (y -0,30 ; z -0,86), rayon extérieur 0,235, intérieur 0,140, épaisseur 0,13.
- **Lame** : talon vers (-0,55 ; 0,24), pointe en **(-2,10 ; 0,06)**. Corde 1,55 (0,85 fois la lame du Classic), 0,325 au plus large
  (1,02 fois). Rayon de courbure extérieur : 0,93. C'est une griffe pleine, pas une faucille fine.
  - dos (dehors) : (-0,545 ; 0,250) (-0,70 ; 0,415) (-0,92 ; 0,535) (-1,18 ; 0,580) (-1,45 ; 0,545) (-1,72 ; 0,430) (-1,94 ; 0,265) (-2,10 ; 0,060)
  - fil (dedans, vers le haut) : (-1,95 ; 0,155) (-1,82 ; 0,205) **ardillon (-1,765 ; 0,145)** (-1,725 ; 0,240) (-1,55 ; 0,280) (-1,36 ; 0,285) (-1,17 ; 0,255) (-0,99 ; 0,190) (-0,80 ; 0,085)
- L'**ardillon** (petite pointe d'hameçon, 0,08) est le seul détail qui dit « hameçon ». Il reste discret.
- Une **nageoire** dépasse devant le poing (de y -0,60 à -0,775), et la **queue** du poisson enserre le talon de la lame, comme une
  mitre (de -0,47 à -0,87).
- `Marqueur_Bout` reste celui du Classic, même s'il n'y a pas de matière à cet endroit.

### 2.2 Pièces mobiles

| Articulation | Parent | Type | Course | Pièces |
|---|---|---|---|---|
| Avance | aucun | glisse, vers l'œil | 0 à 0,85 | (aucune) |
| Tour | Avance | pivot, `Marqueur_AxeTour` au centre de l'anneau | libre | **toutes** |

### 2.3 Palette et matières

| Zone | RVB | Matière |
|---|---|---|
| Écailles argent | 176, 190, 178 | métal 0,75, rugosité 0,36 |
| Écailles vertes | 78, 122, 70 | métal 0,65, rugosité 0,36 |
| Dos du poisson | 52, 78, 50 | non métal |
| Ventre | 226, 214, 186 | non métal |
| Points rouges, cerclés de crème | 190, 46, 34 | non métal, Ø 0,05 à 0,07 (8 à 11 px) |
| Œil : iris, puis pupille | 222, 170, 60, puis 20, 20, 22 | Ø 0,085, bombé, à (-0,33 ; -0,58) |
| Anneau, cerclage de la queue | 182, 188, 196 | acier poli, rugosité 0,34 |

- **Les écailles qui changent de couleur** : pas d'effet spécial. Une écaille sur deux est argent, l'autre verte, et leurs normales
  sont penchées de 12° en sens opposés. Quand il tourne, les unes s'allument quand les autres s'éteignent. Écailles de 0,07 (11 px).
- **Vernis épais** : rugosité 0,32 à 0,36 partout sur le poisson, fines craquelures d'âge près de la nageoire, coups de pinceau
  visibles sur les points. Usure : peinture partie jusqu'au laiton (206, 160, 84) au bord de l'anneau et sur l'arête du dos.
- La lame est en acier (0.6), nue, avec un biseau poli de 0,06. Aucun fil, aucun anneau brisé, rien qui pend.
- 7 000 à 9 000 triangles, atlas 2048, pas d'émissif.

### 2.4 Gestes

T = Tour. mx et my = main décalée (studs, droite et haut). **Pendant les tours, la main descend de 1,10 à 1,30 et part de 0,95 à
droite**, sinon la lame passe sur le réticule.

**Sortie (0,85 s)** : le couteau arrive déjà en train de tourner.

| Temps | Ce qu'on voit | Pièces |
|---|---|---|
| 0,00 à 0,40 | Un tour et quart autour de l'anneau, à vitesse constante, pendant que la main monte | T 450 à 0 ; mx 1,10 à 0 ; my -2,10 à 0 |
| **0,40** | **Arrêt net**, lame vers le bas | T 0 |
| 0,40 à 0,52 | Il dépasse de 7° et revient ; il rentre dans la paume | T -7 puis 0 ; Av à 0 à 0,49 |
| 0,52 à 0,85 | Calme | |

**Coup 1 et coup 2** : `flip = -20` pendant la frappe. Sans ça, la lame courbe passerait 70 px trop bas. Avec, sa moitié tombe à 12 px
de celle du Classic. Clés, coup 1 : `{0, 0}`, `{0,03, -20}`, `{0,19, -20}`, puis `{0,45, 15}` hors écran. Au retour, il se balance :
`{0,66, -5}`, `{0,75, 0}`. Coup 2 : `{0, -20}` à `{0,45, -20}`, `{0,54, 18}`, `{0,75, 0}`. On lit des **griffures** : le poignet se
casse vers l'intérieur juste après le passage.
**Coupe du finisher** : à 0,24 s, le poignet **ferre** : `flip` -20 à -55 en 0,08 s, retour à 0 à 0,60 s.

**Inspection (2,20 s)** : 0,00 à 0,16 la main descend. 0,10 à **0,80** deux tours dans un sens, qui accélèrent (T 0 à 720), arrêt net.
0,80 à 1,00 pause : les écailles brillent. 1,00 à **1,60** deux tours dans l'autre sens (T 720 à 0), arrêt net. 1,60 à 1,74 la main
remonte. 1,74 à 2,20 le couteau roule de 20° et revient, pour montrer les points rouges.
**Attente A (1,30 s)** : il nage. T 0, 34, -10, 20, 0. **Attente B (1,50 s)** : un seul tour lent (T 0 à 360 de 0,16 à 1,18).

### 2.5 Sons

| Fichier | Durée | Moments et couleur |
|---|---|---|
| `BC_Sortie` | 0,75 | cliquetis de moulinet, un clic tous les 24° (0,02 à 0,38), **arrêt sec 0,40**, choc mat 0,49, une goutte d'eau à 0,64 |
| `BC_Sortie_b` | 0,75 | la même sans goutte ; on tire une fois sur trois celle avec goutte |
| `BC_Swish_1`, `BC_Swish_2` | 0,35 | sommet à 0,04 ; plus courts et plus aigus que ceux du Classic, même volume |
| `BC_Inspect` | 1,80 | moulinet 0,12 à 0,80 qui accélère ; arrêt 0,80 ; moulinet plus aigu 1,02 à 1,60 qui ralentit ; arrêt 1,60 ; choc mat 1,72 |
| `BC_AttenteA`, `BC_AttenteB` | 1,1 / 1,3 | 3 ou 4 clics isolés ; 15 clics lents. -12 dB |
| `BC_Finisher` | 1,60 | voir 2.6 |

Un clic = 8 ms de bruit filtré à 3 kHz, plus un petit bois à 700 Hz. Les clics suivent l'**angle**, pas le temps. Son de kill : le
commun, sans rien de plus (c'est un EPIC).

### 2.6 Finisher : REELED IN (1,60 s, un seul)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,30 | La victime part mollement en arrière, se fige |
| 0,30 à 0,45 | Une ligne de lumière (0,06 stud d'épaisseur) descend du ciel. Elle finit par une **boucle** qui se pose autour de la taille (Ø 3 studs) |
| 0,45 à 0,50 | La boucle se serre, la ligne se tend et vibre |
| **0,50** | **Ferrage** : la lame passe, le poignet tire. La victime sursaute de 0,4 stud, bras le long du corps, l'air surpris |
| 0,50 à 0,62 | Un instant suspendu : elle lève la tête, tout s'arrête |
| 0,62 à 1,00 | **Aspirée vers le ciel** : 30 studs, en accélérant, en frétillant de ±20° (3 allers-retours), 8 gouttes de lumière tombent |
| **1,00** | `eclat` : un petit « ploc », un rond de lumière de 4 studs, comme à la surface de l'eau |
| 1,00 à 1,60 | Les gouttes s'éteignent avant le sol |

- **Rien ne se plante dans le corps** : pas d'hameçon, seulement la boucle.
- **Plafond** : un rayon mesure la hauteur libre. Le « ploc » se fait 1 stud sous le plafond, et la victime se change en gouttes sur les
  2 derniers studs : elle ne le touche jamais. Sous 8 studs, elle monte d'1 stud et se défait de haut en bas. La ligne part du plafond.
- **Mur** : le mouvement est vertical, rien à faire. **En l'air** : même déroulé depuis sa place.
- **De près** : le sursaut et le frétillement. **De loin** : un trait vertical clair et une silhouette qui file.
- Couleurs : ligne (150, 220, 150), gouttes et rond (120, 205, 165) à 60 % au plus. Pas de turquoise lumineux, pas de vague.
- Son : 0,30 fil qui siffle ; **0,50 « twang »** ; 0,62 à 1,00 moulinet qui s'emballe et monte ; **1,00 ploc** ; 3 gouttes.

---

## 3. QUICKDRAW (automatique, RARE)

### 3.1 Silhouette

- **Manche** : une barre droite sans garde, de `y = -1,04` à 0,72, 0,256 de haut, 0,15 d'épaisseur, coins cassés de 0,04. On en voit 0,59
  devant le poing.
- **Lame** : 1,26 visible (0,69 fois), **0,170 de haut (0,53 fois)** : une aiguille droite et symétrique, qui s'affine à partir de
  `y = -1,84`. Épaisseur 0,05.
- **Poussoir** sur le dessus (haut de l'écran), de y -0,86 à -0,655, hauteur 0,09, en forme de chien de revolver couché. C'est le seul
  accident de la silhouette : il doit se voir.

### 3.2 Pièces mobiles

| Articulation | Parent | Type | Course | Pièces |
|---|---|---|---|---|
| Lame | aucun | glisse, vers l'arrière (`Vector3.zAxis`) | 0 (sortie) à 1,30 (rentrée) | `Teinte_Lame`, `Poli_Biseau` |
| Poussoir | aucun | glisse, vers l'arrière | 0 (avant) à 0,24 | `Corps_Poussoir` |

Rentrée, 100 % de la lame est dans le manche (mesuré). La bouche du manche est une fente de 0,06 sur 0,19, sombre et mate.

### 3.3 Palette et matières

- **Titane chauffé**, un seul dégradé qui suit la chaleur, de la bouche vers le poing : paille (206, 160, 84), rose cuivré
  (168, 92, 86), violet (112, 58, 132), bleu profond (44, 62, 150), puis titane nu (150, 148, 146). Métal 1, rugosité 0,36.
  Les bandes n'ont pas la même largeur, et leurs bords sont flous et un peu ondulés, comme sur du vrai métal chauffé.
- **Gravures en volutes** sur les deux flancs : traits de 0,014, creux de 0,005, fond (98, 92, 96). Trois grandes volutes devant le
  poing, pas vingt petites.
- Poussoir et vis : acier (188, 194, 204), rugosité 0,38, stries sur le dessus.
- Usure : bleu parti sur les arêtes, titane nu qui reparaît, trace de pouce polie près du poussoir. Aucune lueur, aucune particule.
- 5 000 à 6 500 triangles. Atlas 2048 (la gravure en a besoin).

### 3.4 Gestes

**Sortie (0,85 s)** : 0,00 à 0,12 le manche monte, lame rentrée. 0,105 à 0,130 le poussoir avance. **0,130 à 0,160 la lame jaillit,
CLAC à 0,160** : l'instant exact où l'on peut frapper. Le manche recule de 0,05 stud sous le choc et revient à 0,26. De 0,34 à 0,60, un
tour sur sa longueur (`roules`) fait passer toutes les couleurs. 0,60 à 0,85 calme.
Clés : Lame `{0, 1,30}`, `{0,130, 1,30, "lin"}`, `{0,160, 0}` ; Poussoir `{0, 0,24}`, `{0,105, 0,24, "vif"}`, `{0,130, 0}`.

**Coup 1** : retour lame rentrée. Hors écran, Lame à 1,30 de 0,24 à 0,30. On voit revenir le manche seul, et **à 0,64 s la lame
rejaillit** (départ 0,61). **Coup 2** : lame sortie tout du long, demi-tour du poignet au retour (`roule` 180 à 0,54, 0 à 0,72).
**Coupe du finisher** : celle du Classic, puis à 0,40 s la lame rentre et à 0,62 elle ressort.

**Inspection (1,90 s)** : 0,00 à 0,25 on lève. **0,33** elle rentre, clac. 0,42 à 1,05 le manche roule lentement de 180° et revient :
les couleurs défilent. **1,20** elle sort, CLAC. **1,36** rentre. **1,52** sort, CLAC. 1,55 à 1,90 retour.
**Attente A (1,20 s)** : dedans 0,20, dehors 0,48, dedans 0,68, dehors 0,96. **Attente B (1,00 s)** : le manche roule d'un tour, lame sortie.

### 3.5 Sons

C'est lui qui doit donner envie de recommencer.

| Fichier | Durée | Couleur |
|---|---|---|
| `QD_Sort` | 0,22 | 0,000 poussoir (clic mat) ; 0,025 ressort (glissé montant, 25 ms) ; **0,055 verrou** : clair, plein, 1,9 et 4,2 kHz, plus une masse à 180 Hz |
| `QD_Rentre` | 0,20 | 0,000 clic ; 0,030 glissé descendant ; **0,060 butée**, plus sourde (1,1 kHz) |
| `QD_Swish_1`, `QD_Swish_2` | 0,35 | sommet à 0,04 ; fins, même volume que le Classic |
| `QD_Roule` | 0,30 | frottement de métal doux, -14 dB |

Tous les gestes réutilisent ces fichiers, lancés 0,055 s avant le contact visible (0,060 pour la rentrée). Trois variantes de chaque,
à ±3 % de hauteur. Son de kill et finisher : les communs, inchangés.

---

## 4. LAST TRAIN (Bowie, MYTHIC)

### 4.1 Silhouette

- **Lame** : de `y = -0,76` à la pointe (-2,30 ; -0,016). Visible 1,54, **0,505 de haut (1,59 fois)**. Épaisseur 0,058.
  - dos, le **rail** (haut de l'écran) : droit à z -0,185 jusqu'à y -1,62, puis le creux du Bowie (-1,74 ; -0,150) (-1,90 ; -0,085)
    (-2,08 ; -0,040) jusqu'à la pointe
  - fil (bas) : (-2,20 ; 0,105) (-2,05 ; 0,215) (-1,86 ; 0,290) **(-1,62 ; 0,320)** (-1,42 ; 0,318) (-1,225 ; 0,300), puis encoche (-1,195 ; 0,215)
- **Le tranchant est vers le bas de l'écran, à l'inverse du Classic.** C'est ce qui fait lire la pointe relevée. Conséquence sur le
  coup 1 : voir 4.5.
- **Châssis-garde** : de y -1,175 à -0,42, 0,24 d'épaisseur. **Cheminée** évasée au-dessus : de z -0,21 à -0,50, 0,28 au plus large.
- **Deux roues égales** sous le châssis : rayon 0,170, centres (-0,625 ; 0,330) et (-1,000 ; 0,330), 5 rayons, bielle qui les relie. Une
  seule grande roue, essayée d'abord, se lisait comme un **canon**. Deux roues et leur bielle disent « locomotive » tout de suite.
- **Foyer** : fenêtre de y -0,76 à -0,50 et z -0,14 à 0,10, derrière 5 barreaux verticaux. Ni hublot, ni manomètre.
- **Manche** : bois dur riveté, 0,25 de haut, pommeau en tampon de wagon. Caché en jeu : rester simple.

### 4.2 Pièces mobiles

| Articulation | Parent | Type | Axe | Pièces |
|---|---|---|---|---|
| RoueA | aucun | pivot | y -0,625 ; z 0,330 | `Corps_RoueA` |
| RoueB | aucun | pivot | y -1,000 ; z 0,330 | `Corps_RoueB` |
| Bielle | RoueA | pivot | maneton de RoueA, à 0,092 du centre : y -0,539 ; z 0,361 | `Corps_Bielle` |

RoueA = RoueB, toujours. **Bielle = moins l'angle de RoueA** : elle reste horizontale et fait un petit cercle, comme en vrai.
Roues |x| ≤ 0,155, bielle de 0,160 à 0,190 : rien ne se touche. + = le train avance vers la pointe.

### 4.3 Palette et matières

| Zone | RVB | Matière |
|---|---|---|
| Fonte rivetée | 58, 64, 74 | métal **0,65**, rugosité 0,55, grain de moulage |
| Laiton poli : cheminée, bielle, filets, rivets | 214, 166, 84 | métal 1, rugosité 0,34 |
| Roues, rouge sombre | 146, 34, 22 | non métal, rugosité 0,48 ; bandage en acier nu |
| Rail (bande `Poli_Rail` sur le dos, 0,055) | 214, 219, 227 | acier, rugosité 0,33 : le trait le plus brillant du couteau |
| Bois du manche | 74, 44, 30 | non métal, rugosité 0,6 |

- La fonte tire vers le **bleu graphite** et non vers le noir : elle s'éloigne du Pirate Buccaneer, la couleur la plus proche.
- Lame en acier satiné, forgée : ondes très légères au-dessus du fil, et le profil d'un rail gravé sous le dos. Gravure au pochoir près
  du châssis : `N° 5`. Aucun vrai nom de compagnie.
- Rivets de Ø 0,035 au moins (5 px), 9 visibles. Usure : suie mate autour de la cheminée, laiton frotté aux arêtes, bandages rayés.
- 10 000 à 12 000 triangles, atlas 2048 avec émissif.

### 4.4 La série de kills

| Série | Foyer (émissif) | Roues au repos | Vapeur |
|---|---|---|---|
| 0 | braise froide 70, 16, 6 | arrêtées | aucune |
| 1 | 124, 30, 10 | 0,3 tour/s | une bouffée au kill |
| 2 | 168, 46, 12 | 0,6 | une bouffée au kill |
| 3 | 204, 70, 16 | 1,0 | deux bouffées au kill |
| 4 | 224, 98, 22 | 1,5 | deux bouffées au kill |
| 5 et plus | **235, 128, 34**, bat à chaque tour de roue (±10 %) | 2,2 | trois bouffées au kill, puis une toute petite toutes les 2,5 s |

- **Au kill** : les roues prennent un coup de fouet (3 tours/s pendant 0,4 s) puis se posent sur leur nouvelle vitesse. Le foyer monte en
  0,25 s. À la mort ou à la fin de la série, tout redescend en 1,2 s.
- **Vapeur** : Ø 0,12 à 0,35 stud, vie de 0,35 à 0,60 s, 35 % d'opacité au plus. Elle sort de la cheminée vers le **haut à droite** et
  s'arrête à 0,35 stud. **Zone interdite : 150 px autour du réticule** (à 1080p). Aucune vapeur pendant une frappe.
- Aucun son lié à l'état : les roues tournent en silence. Chez les autres joueurs, seul le foyer change, jamais la vapeur.

### 4.5 Gestes

F = flip. R = RoueA et RoueB. Lourd et sûr : départ lent, arrivée qui pèse, un seul rebond.

**Sortie (0,85 s)** : le levier d'aiguillage.

| Temps | Ce qu'on voit | Clés |
|---|---|---|
| 0,00 à 0,16 | La main monte, pointe en l'air | F -85 ; main 1,30 puis 0,55 plus bas, 0,45 à droite |
| 0,16 à **0,36** | La lame bascule de tout son poids | F -85 à 7 (`lent`) |
| **0,36** | **Choc**. La main s'enfonce de 0,12 stud | main à sa place |
| 0,38 | Une bouffée de vapeur | |
| 0,36 à 0,54 | Un rebond | F 7, -2, 0 |
| 0,16 à 0,62 | Les roues font un tour et s'arrêtent | R 0 à 360 (`vif`) |

**Coup 1** : `roule` `{0, 0}`, `{0,03, 180}`, `{0,24, 180}`, `{0,45, 0}`. Le demi-tour se fait au bord de l'écran, dans les deux
premières images : ainsi le tranchant mène la coupe. Il se défait hors écran. Au retour, la pointe arrive haute et **retombe** à 0,70 s.
**Coup 2** : aucun roulé. Le tranchant, déjà en bas, mène de lui-même de 0,19 à 0,33 s. Retour : R +180 de 0,56 à 0,74, un « tchouf ».
**Coupe du finisher** : à 0,26 s, R +360 en 0,3 s, puis une bouffée.

**Inspection (2,60 s)** : 0,00 à 0,35 on lève, la lame se couche de 25° et montre le rail. **0,50, 0,78, 1,00, 1,16** quatre « tchouf »
de plus en plus serrés, un demi-tour de roue à chaque fois. 1,30 freinage, bouffée. 1,45 à 1,85 demi-tour sur sa longueur, un éclair
court le long du rail. **2,05** la pointe retombe, choc. 2,60 fin. À 5 kills, les roues ne s'arrêtent pas.
**Attente A (1,40 s)** : la main soupèse, la pointe descend de 6° et remonte, les roues reculent d'un quart de tour puis avancent.
**Attente B (1,20 s)** : la pression s'échappe : une seule petite bouffée à 0,40, la lame tremble de 1° pendant 0,2 s.

### 4.6 Sons

Aucun bruit de vapeur continu : chaque bouffée dure moins de 0,20 s, pour ne pas couvrir les pas.

| Fichier | Durée | Moments et couleur |
|---|---|---|
| `LT_Sortie` | 0,80 | 0,04 cuir et métal ; 0,20 grincement court ; **0,36 choc** (120 Hz, plus un tintement de fonte à 640 Hz) ; 0,38 bouffée ; 0,62 cliquet |
| `LT_Swish_1`, `LT_Swish_2` | 0,45 | sommet à 0,04 ; plus graves que le Classic, **pas plus forts** |
| `LT_Tchouf` | 0,18 | une bouffée ; retours, attentes et inspection ; 3 variantes |
| `LT_Inspect` | 2,20 | tchouf 0,50 / 0,78 / 1,00 / 1,16 ; frein 1,30 (doux, sous 3 kHz) ; tintement d'acier 1,65 ; choc 2,05 |
| `LT_Kill_1` à `_5` | 0,5 à 1,0 | sur le son de kill commun, à -6 dB : 1 à 4 = un à quatre « tchouf » rapides, de plus en plus aigus ; 5 = les mêmes et un **petit** coup de sifflet lointain |
| `LT_AllAboard` | 2,00 | voir 4.7 |
| `LT_EndOfLine` | 3,20 | voir 4.8 |

Le sifflet : deux notes ensemble (587 et 740 Hz), attaque soufflée, fabriqué par synthèse. Il est réservé à 5 kills et plus.

### 4.7 Finisher : ALL ABOARD (2,00 s)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,30 | La victime part en arrière, se fige |
| 0,36 à 0,45 | À gauche du tueur, à 10 studs de la victime, un rond de vapeur de 4 studs s'ouvre |
| 0,40 à 0,62 | Une **petite locomotive** de vapeur et de lumière en sort (7 studs de long, 4,5 de haut, 3 de large). Elle roule à 45 studs/s, dans le sens de la lame |
| **0,62** | Elle cueille la victime, qui se retrouve **assise à l'avant**, bras en l'air |
| 0,62 à 0,85 | Elle l'emmène 10 studs plus loin et entre dans un second rond de vapeur |
| **0,85** | `eclat` : plus personne |
| 0,85 à 2,00 | 5 bouffées rondes montent et s'effacent. La dernière fait un anneau |

Son : 0,40 à 0,85 quatre « tchouf » très rapides qui passent de gauche à droite ; 0,62 cloche de gare, une note ; pas de sifflet.

### 4.8 Finisher : END OF THE LINE (5 kills et plus, 3,20 s)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,30 | La victime part en arrière, se fige |
| 0,30 à 0,80 | **Deux rails de lumière** filent de gauche à droite, 36 studs au plus, écartés de 3,2. Les traverses se posent une à une |
| 0,70 à 1,15 | **Le sifflet** |
| 0,90 | Une lueur chaude grandit à gauche. À 1,00, la victime figée tourne juste la tête vers elle |
| **1,20** | **Le train entier** : locomotive de 9 studs et 3 wagons de 7, 6 de haut, à 70 studs/s. Il cueille la victime |
| 1,20 à 1,65 | Il défile devant le tueur. On la voit **à la fenêtre du dernier wagon, qui fait signe** |
| **1,55** | `eclat` |
| 1,65 à 1,90 | Le dernier wagon et ses deux lanternes disparaissent dans le rond de vapeur |
| 1,90 à 2,40 | Les rails s'effacent dans le même sens. 2,40 à 3,20 : quelques anneaux de vapeur |

Son : 0,30 rails qui chantent, en montant ; 0,70 sifflet ; 1,00 « ding ding » ; **1,20 à 1,65 le passage**, grave et rythmé, de gauche à
droite ; 1,90 un dernier « tchouf » au loin.

### 4.9 Règles des deux trains

- **La voie est toujours en travers de la vue du tueur**, jamais vers lui. Elle passe **1,5 stud derrière la victime** : le train ne
  frôle pas la caméra. À moins de 5 studs de la victime, tout est réduit à 75 %.
- **Il emmène, il n'écrase pas** : aucun choc, aucun corps projeté, aucun bruit d'impact.
- **Translucide** : 45 % d'opacité au plus, 35 % sur le flanc côté tueur. Phare : (235, 176, 90) sur un disque de 0,8 stud, sans faisceau.
  Locomotive (70, 84, 110), arêtes (235, 140, 50), vapeur (206, 212, 222).
- **Murs** : on mesure le vide à gauche et à droite à 1, 3 et 5,5 studs de haut, moins 1 stud. Les ronds de vapeur se posent là, et rien
  n'existe en dehors : une pièce ne se dessine qu'entre les deux ronds. S'il reste moins de 4 studs d'un côté, la voie pivote de 30 puis
  60°. Si tout est bouché, version courte entre deux ronds à 2 studs. Jamais visible à travers un mur.
- **Plafond** : hauteur = plafond moins 0,5, sinon 6 (4,5 pour ALL ABOARD). Sous 3,5 studs, version courte.
- **En l'air** : les rails flottent à la hauteur des pieds de la victime. Rien ne reste au sol.
- Pas de collision, pas de requête, pas d'ombre. Une lumière au plus, portée 12 studs, faible.
- **De près** : le mécanisme, la victime assise. **De loin** : deux rails lumineux et une longue forme qui passe.

---

## 5. Silhouettes : le contrôle

![Silhouettes](silhouettes.png)

Taille réelle du jeu en 1080p, puis profils entiers, pièces mobiles, vues en mouvement, et au tiers de la taille avec un bras noir (le pire
cas). Classic et Hollyquill viennent de leurs vrais fichiers. Recouvrement des ombres visibles (1 = même ombre) :

| | Classic | Hollyquill | MONARCH | BIG CATCH | QUICKDRAW | LAST TRAIN |
|---|---|---|---|---|---|---|
| MONARCH | 0,62 | 0,62 | | 0,18 | 0,51 | 0,53 |
| BIG CATCH | 0,10 | 0,10 | 0,18 | | 0,11 | 0,30 |
| QUICKDRAW | 0,65 | 0,67 | 0,51 | 0,11 | | 0,37 |
| LAST TRAIN | 0,48 | 0,46 | 0,53 | 0,30 | 0,37 | |

Repère : le Classic et le Hollyquill sont à 0,81 entre eux. Aucun nouveau ne dépasse 0,67. Le plus proche est le QUICKDRAW, une lame
droite lui aussi : il se distingue par sa finesse, l'absence de garde et son poussoir. **Ne l'épaississez pas.**

Corrigé en regardant l'image, en cinq tours : ailes du MONARCH trop lisses, puis fondues en une goutte (creux entre les lobes, jour
ajouté) ; lame du BIG CATCH trop fine, poisson illisible (lame élargie, nageoire et queue) ; LAST TRAIN qui ressemblait à un canon (deux
roues) ; lame du QUICKDRAW trop haute.

---

## 6. Ce qui les sépare du reste du jeu

Les couleurs les plus proches ont été cherchées par calcul dans les 76 palettes.

| Couteau | Voisin | Ce qui les sépare |
|---|---|---|
| **MONARCH** | Seraph Mosaic | Vitrail multicolore serti de plomb. Ici un seul orange, des nervures de papillon |
| | Obsidian et Ashfall | Braise dans des fissures irrégulières. Ici des cellules nettes, sans rouge ni roche |
| | Kitsune Lantern (noir et orange, le plus proche) et Maple | Laque à poudre d'or, lanternes ; pelage roux. Ici de grands panneaux orange, du jade caché, pas d'or dehors |
| | Mosquito, Rosy Moth, Wasp, Dragonfly | Insectes en chitine, rose, jaune ou bleu. Ici un objet mécanique en acier et laque |
| | Obsidian Malachite, Wyrmfire Jade | Vert partout. Ici le jade ne se voit que pendant les tours |
| | Finisher THE QUEEN (Mosquito) | Reine géante, nuée, tout éclate sur place. Ici un papillon d'un stud, seul, et la victime part au loin à l'horizontale |
| | Finishers SUPERNOVA, PHANTOM VANISH | Lumière qui aspire ou efface. Ici du vent |
| **BIG CATCH** | Kraken, Pearl, Coral ; Water Gun | La mer, le plongeur, la nacre, l'eau. Ici un poisson de lac peint à la main |
| | Cursed Treasure, Parrot | Trésor, émaux vifs. Ici argent, vert sourd, crème |
| | Frostwyrm Viking (rouge et crème proches) | Fer laqué rouge partout. Ici le rouge n'est que des points |
| | Finisher ABYSSAL GRASP (Kraken) | Tire vers le **bas**. Ici vers le haut |
| | Finisher RADIANT ASCENSION (Seraph) | Montée lente et sacrée, colonne de lumière. Ici 0,38 s, un fil, un frétillement |
| | Finisher KOI ASCENSION (Dawnlotus), boule d'eau | Un poisson de lumière, une bulle. Ici aucun poisson dans l'effet, et presque pas d'eau |
| **QUICKDRAW** | Cobalt ; Kraken Abyss (bleu très proche) | Bleu uni ou nacré. Ici un dégradé de chauffe, dont le bleu n'est qu'un cinquième |
| | Viper | Titane à facettes, sans couleur de chauffe ni gravure |
| | Nova Prism | Arc-en-ciel complet. Ici ni vert, ni cyan, ni rouge |
| | Specter Thermal, Titan Big Rig | Peinture. Ici du métal, avec gravure et usure |
| | Reckoning Imperial (violet et or) | Pierre et or. Ici tout est métal |
| **LAST TRAIN** | Titan Locomotive | Vert bouteille, filets crème, sur un revolver. Ici fonte graphite, roues rouges, pièces qui tournent, foyer vivant, vrai Bowie |
| | Titan, SEISMIC DROP | Chantier, jaune, choc au sol. Ici aucun jaune, aucun choc |
| | Pirate Buccaneer (le plus proche : fonte, or, rouge) | Laque rouge dominante, rubis, or vif. Ici le rouge n'est que sur les roues, et l'acier domine |
| | Plasma Bakelite, Kraken | Brun-rouge marbré, lampes ; hublot et manomètre. Ici ni l'un ni l'autre |
| | Chronos | Or fin, rouages d'horloger. Ici deux roues à rayons, de la fonte |
| | Wyrmfire, Obsidian, Solaris | Fumée de dragon, lave, soleil. Ici vapeur blanche et foyer derrière une grille |
| | Reckoning, Cursed Treasure (finishers) | Un personnage juge ou emporte. Ici une machine, sans visage |
| **Tous** | Hollyquill | Ni piquant, ni givre, ni grelot, ni boîte, ni couteau lancé en l'air |
| | Coupe commune | Seul le QUICKDRAW la garde. Les trois autres ne coupent pas le corps |

---

## 7. Les noms

Cherché le 2026-12-31 dans les listes de couteaux de Valorant, CS2 (papillon, Bowie, karambit) et Roblox RIVALS, et par recherche libre.

| Nom | Skin de couteau connu ? | Trouvé ailleurs | Décision |
|---|---|---|---|
| **MONARCH** | Non trouvé | **CS2 a un revolver « R8 Revolver \| Monarch »** ; Fortnite a une tenue « Monarch » ; un vrai couteau papillon du commerce s'appelle « Monarch Butterfly » | Gardé, **avec une réserve** |
| **QUICKDRAW** | Non trouvé | un graffiti CS2 | Gardé |
| **BIG CATCH** | Non trouvé | rien dans un jeu | Gardé |
| **LAST TRAIN** | Non trouvé | rien | Gardé |

**La réserve sur MONARCH** : la consigne de cette direction artistique vise les skins de **couteau**, et le nom est libre de ce côté. Mais la
demande du user dit plus large : « pas déjà un skin connu d'un autre jeu ». Or Six Shots est un jeu de revolvers, et CS2 a un revolver
Monarch. Le pilote doit trancher. Remplaçants cherchés de la même façon, sans résultat : **FLUTTERBY** (mon choix) ou **WINGBEAT**.
Écartés : CHRYSALIS (déjà pris dans d'autres jeux) et MILKWEED (« weed »). Rien d'autre ne change si le nom change.

Évitez aussi « Karambit » et « Balisong » comme noms affichés : ce sont déjà des skins de RIVALS.

Sources : [liste des couteaux Valorant](https://thespike.gg/news/valorant-knife-skins/5371),
[deuxième liste Valorant](https://www.ginx.tv/en/?p=43629), [couteaux papillon CS2](https://csdb.gg/skins/knives/butterfly-knife/),
[R8 Monarch](https://csgoskins.gg/items/r8-revolver-monarch), [tous les « Monarch » de CS2](https://csgoskins.gg/families/monarch),
[RIVALS, mêlée](https://techwiser.com/roblox-rivals-melee-weapons-skins/), [RIVALS, tous les skins](https://www.propelrc.com/all-weapon-skins-in-rivals/),
[Monarch, Fortnite](https://www.fortnite.com/news/announcing-monarchs-level-up-quest-pack-in-fortnite),
[Monarch Butterfly, le vrai couteau](https://www.bladehq.com/item--Daggerr-Knives-Monarch-Butterfly--182159),
[graffiti Quickdraw](https://www.steamanalyst.com/name/quickdraw). Les trois derniers liens viennent des résultats de recherche : je
ne garantis pas la lecture complète de ces pages.

**Pas pu vérifier** : les wikis Fandom, et les listes complètes de MM2, Standoff 2, BloxStrike et Murder Duels (lecture refusée).

---

## 8. Le questionnaire d'âge

| Réponse donnée | Toujours vraie ? |
|---|---|
| Violence irréaliste | Oui. Emportée par le vent, pêchée, ou assise sur un train |
| Sang : un peu, irréaliste | Oui. Aucun ajout. Les points rouges du BIG CATCH sont de la peinture sur un poisson |
| Gore : non | Oui. Les trois nouveaux finishers ne coupent pas le corps, donc moins que la coupe commune |
| Peur : rarement, à 5 kills et plus | Oui. Un train lumineux sans visage, rien d'horrible |
| Jeux d'argent : non | Oui. Univers du rail et du métal, jamais du saloon : ni cartes, ni dés, ni jetons |
| Alcool, tabac, drogue : non | Oui. La vapeur sort d'une cheminée de locomotive, blanche, jamais près d'une bouche |
| Contenu d'autres jeux : non | Oui, avec la réserve de nom du § 7 |

À surveiller : l'hameçon du BIG CATCH ne doit **jamais** toucher un corps, même sur une vignette. Le train ne doit jamais percuter.

---

## 9. Ce que j'ai changé par rapport au prompt

| Prompt | Ici | Pourquoi |
|---|---|---|
| MONARCH : panneaux qui laissent passer la lumière | Panneaux opaques, lumière peinte et émissive | Le translucide perd le contour noir et se trie mal |
| MONARCH : « s'ouvre en quelques tours » | Un pivot, un déploiement en monarque, un grand fouet | En 0,57 s, plus de tours devient illisible |
| LAST TRAIN : une roue et sa bielle | Deux roues égales couplées par la bielle | Une seule roue sous la lame se lit comme un canon |
| LAST TRAIN : rien sur le sens de la lame | Tranchant en bas, demi-tour caché au coup 1 | Sinon la pointe relevée du Bowie pointe vers le bas |
| BIG CATCH : finisher sans nom, une ligne | REELED IN, une boucle à la taille | Un hameçon dans le corps serait une blessure |
| Finishers des trains | Voie en travers et 1,5 stud derrière la victime, entre deux ronds de vapeur | Personne n'est aveuglé, et le mur le plus proche ne pose plus de problème |
| QUICKDRAW | Verrouillage à 0,160 s pile | Le clac dit « tu peux frapper » |

## 10. Doutes, à vérifier en jeu

1. **MONARCH, le glissement devant le poing** (0,85 stud en 0,12 s) : contrôlé en ombre, pas en vrai volume. S'il se voit trop, cachez-le
   dans une rotation du poignet.
2. **Le LAST TRAIN couvre 1,9 fois la surface du Classic** à l'écran. Il reste loin du réticule, mais regardez-le sur un petit téléphone.
3. **Le demi-tour du LAST TRAIN au coup 1** se fait en 0,03 s. S'il se remarque, retirez-le : le dos mènera la coupe, c'est moins juste
   mais invisible à cette vitesse.
4. **Les coups eux-mêmes n'ont pas été rejoués avec les nouvelles lames.** Seuls le trajet du Classic et l'alignement du BIG CATCH ont
   été calculés. Les gestes du QUICKDRAW et du LAST TRAIN sont écrits, pas simulés.
5. Les écailles du BIG CATCH à deux normales : idée à essayer tôt, avant de peindre tout le poisson.
