# SNOWGLOBE (id `Snowglobe`) : compte rendu
**Plan** (208 x 208, `demi` 104, rotation de 180°). Au centre, une place : le **grand sapin** (45 de haut, bac octogonal, collision pleine en cylindres empilés, étoile dorée) sur une **patinoire** plate, avec 4 bandes de patinoire et 8 cadeaux au pied (couverts de poitrine de 2,4 à 4) et 4 boules géantes.
Autour, le **marché de Noël** : 4 rangées de 5 échoppes (8 de haut, faîtage 13,8) en moulinet, soit 4 sorties en biais et aucun couloir droit à travers la place.
Anneau extérieur : au nord l'**atelier du Père Noël** (rouge, 6 ouvertures, établi, vitrines de jouets) avec le **Père Noël sur son traîneau** chargé de cadeaux ; au sud la poste (verte, traîneau à la hotte) ; au NO et au SE la **maison en pain d'épices**, des bonshommes de neige, un fort de neige et des piles de cadeaux ; au NE et au SO des chalets ; à l'est et à l'ouest une **terrasse de luge** de 8 de haut (rampe de 18°) avec kiosque, tours de cadeaux et bûches.
Enceinte : maisons rouges, vertes, crème et bois (guirlandes, couronnes, fenêtres éclairées), lampadaires sucre d'orge contre les murs.
**Lignes de vue** : au sol, 0,27 % des rayons dépassent 120 (GRIDLOCK : 8,9 %), la plus longue fait 173. En 3D depuis les spawns, on voit 7,7 % des têtes (GRIDLOCK : 23,8 %), aucune à plus de 120. 16 spawns abrités (32 au moins entre deux), 6 barils.
**Choix** :
- 8 familles de textures faites maison : neige 225,234,252 aux ombres bleutées, bardage rouge, planches vertes, bois, crème, écailles de sapin, glace, atlas « deco ».
- Guirlandes lumineuses du sapin aux faîtages du marché, sans collision (fil fin, à plus de 13 studs du sol).
- Toits de l'enceinte sans collision (derrière les murs invisibles).
**Auto-critique** :
- Plan v1 trop ouvert (9 % des rayons au-delà de 120), remplacé par le marché en moulinet.
- Collisions : de 431 à 335.
- Chevauchements de faces : de 134 à 0 (normales retournées, fonds de creux au ras du sol, bandes et plancher dans le même plan que le sol, barrières).
- Bandes de patinoire vides : ajout de flocons et d'une plinthe.
- Visage du Père Noël caché : avant du traîneau baissé, volutes dorées ajoutées, rênes qui flottaient retirées.
- Dos des échoppes décoré. Caméra qui était dans le traîneau déplacée.
**Lumière proposée** (`snowglobe_donnees.json` → `lumiere`) : heure 13,2, latitude 35, éclat 1,5 ; ambiance (168,176,200), dehors (182,192,216) ; shift haut (255,250,240), shift bas (130,160,225) ; envDiff 0,12 ; ombre 0,4 ; atmosphère : densité 0,10, offset 0,20, brume 0,15 ; saturation 0,06, contraste 0,04, luminosité -0,02, expo -0,05 ; bloom {0,03, 12, 2,4} ; ciel de GRIDLOCK en attendant un ciel d'hiver.
**À vérifier en jeu** :
1. **On peut monter sur les toits en sautant** (comptoirs à 3,9, boules, bonshommes, piles de cadeaux jusqu'à 14,6). Depuis les faîtages du marché, on voit 32 % des têtes, dont 2,3 % à plus de 120 (plateformes de GRIDLOCK : 33 % et 9 %). Si ça gêne : supprimer les comptoirs, visuel et collision (`rangee_marche`, `chalet`).
2. La neige ne doit pas éblouir.
3. Régler les teintes de SurfaceAppearance à l'écran.
4. Option : flocons qui tombent (ParticleEmitter).
5. Vérifier que les bots passent les portes de l'atelier.
