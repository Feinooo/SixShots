# METAMORPHOSIS : finisher du Sheriff WINGBEAT (id interne Wingbeat)

La victime est la chenille. Un ruban de soie la serre, une chrysalide d'émail se ferme en trois crans, comme un barillet. Silence. Ça toque de
dedans. Elle se fend : il est là, entier, avec deux grandes ailes de monarque dans le dos. Il regarde la gauche, puis la droite, bat n'importe
comment, puis une bonne fois, file au ciel et se change en écailles de lumière. 2,80 s, skin LEGENDARY : une seule version.

**Moments : ceux de la DA §1.6, tous. Aucun n'a bougé, le son peut être fait dessus.**

**État : dans le jeu depuis le 2027-01-01, essayé dans Studio sur plusieurs maps (voir §7). Les images de `etude/` sont des dessins rapides, pas des
rendus.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffWingbeat.lua` | le module, à poser dans ReplicatedStorage |
| `SheriffWingbeat_Effets.fbx` | 16 maillages, 5 810 triangles en jeu, + 3 repères. Fait par `effets.py` (et `formes.py`), mesures dans `fiche.json` |
| `SW_Eclat.png` | 512 x 512, planche 4 x 4 : un éclat d'émail qui tourne sur lui-même. Fait par `textures.py` |
| `etude/*.jpg`, `etude/film.mp4` | le déroulé : écran du tueur, à 40 studs, de côté, cas difficiles |
| `etude/banc.py` + `.lua`, `croquis.py`, `fbx2npz.py`, `couverture.py`, `planche.py`, `etude.py`, `rendu.py`, `objets.py` | les outils (rien à mettre dans le jeu) |
| `JOURNAL.md` | ce qui a été essayé, et pourquoi |

## 2. À poser dans le jeu

1. **Modèle** : importer `SheriffWingbeat_Effets.fbx`, le nommer **`SheriffWingbeatEffets`**, dans ReplicatedStorage. Garder les noms des pièces et
   les trois `Marqueur_*` (échelle et orientation). Les couleurs sont dans les sommets : pas de texture, `Color` blanc (le module la règle).
   Sans ce modèle, `demarrer` rend nil : le corps disparaît au bon moment, sans erreur.
2. **Module** : `ReplicatedStorage.FinisherSheriffWingbeat`. La fiche de `SkinsPremium.FICHES.Wingbeat` y pointe déjà, avec `cache = 2.40`.
3. **Ids à mettre en tête du module** : `SON.normal` (SW_Finisher) et `IMAGES.eclat` (`SW_Eclat.png`, type Image). Tant qu'ils valent 0 : des
   bruits du jeu aux bons moments (3 clacs, 2 toc, l'ouverture, 2 souffles), et la lueur commune à la place des éclats.
   Les écailles de la fin sont celles du couteau jumeau (`MN_Ecaille`, déjà en ligne) : rien à envoyer.
4. **Rien à changer dans `OutilsPremium`**, ni dans `Finishers.client.lua`.

## 3. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `C` | voir le module | tous les instants. Le son est calé dessus : ne pas y toucher seul |
| `ENVERGURE`, `MINI` | 8 / 4 | la taille des ailes, et la plus petite (studs). Mesuré ouvertes : 7,1 bout à bout en plein air, 3 au plus serré ou à 2 studs |
| `MONTEE`, `HOP` | 12 / 1,5 | l'envol, **au plus** : il s'arrête à 31 degrés au-dessus du regard du tueur (9,8 studs à 14 studs) ; les battements ratés |
| `RAYON` | 1,62 | la place que prend la chrysalide (mesure du modèle, pas un goût) |
| `RETARD` | 0,055 s | les ailes arrière suivent les ailes avant |
| `PLEIN`, `VERRE` | 0,06 / 0,28 | transparence des vitraux d'une aile quand elle joue, et entre-temps (équité, voir §7 : ne pas descendre sous 0,20) |
| `FEUX` | instants | quand chaque aile « joue » : elle claque, il la regarde, elle bat |
| `VITRAIL` | tiré d'`ORANGE` | la teinte d'une aile au repos, plus dorée : sans elle, l'orange translucide est rose devant un mur bleu |
| `LACET` | 9° | de trois quarts, à peine |
| `ANTENNES` | true | deux antennes à ressort dans les cheveux ; `false` les enlève |
| `POSES`, `AILES`, `VOL` | degrés | toute l'animation, en clés lisibles : corps, chaque aile, hauteur et roulis |

## 4. Coût mesuré (banc, le vrai module, 464 situations)

| | Budget | Mesuré, au plus |
|---|---|---|
| Pièces | 45 | **34** (29 maillages, la fente, les supports) |
| Triangles affichés en même temps | 6 000 | **5 554** (5 810 dans le modèle) |
| Particules vivantes | 60 | **58** |
| Pièces déplacées par image, en un seul `BulkMoveTo` | | 43 (corps compris) |
| Lumières / traînées | 1 / | 1 / 2 |
| Rayons, une fois au départ | | 76 en plein air, 326 au plus près des murs |
| Objets créés / oubliés à la fin | | 50 / 0 |
| Temps par image (LuaJIT, sur ce PC) | | environ 0,8 ms en plein air, 1 à 2 ms contre les murs |

Plusieurs kills à la suite (`f.charge` 2 à 5) : 32 pièces, 5 416 triangles, 39 / 29 / 20 / 21 particules, 59 rayons. Quatre kills en 1,8 s : 132 pièces,
14 000 triangles affichés, 79 particules, 131 pièces déplacées par image, rien d'oublié. Le temps par image sur téléphone n'est pas connu.

## 5. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

1. **Plein air, à 14 studs.** À figer à 0,50 (la dernière porte se ferme sur son visage), 0,93 (toc), 1,40 (FLAP), 1,55 et 1,67 (il regarde), 2,11
   (ailes jointes au-dessus de sa tête), 2,42 (l'éclat).
2. **Le vrai avatar** : le seul point que le banc ne peut pas juger. Regarder l'attache des ailes au dos (gros sac à dos, cape, cheveux longs : les
   ailes passent derrière ou au travers), et les antennes dans des cheveux très hauts (elles sortent à 0,45 stud au-dessus du crâne, au plus).
3. **Les vitraux de la chrysalide** sont en néon : le jeu triple leur lumière. À 0,93 ils doivent être orange, pas jaunes ni blancs. Sinon, baisser
   les 0,60 et 0,86 de `BRAISE` et `VIF`.
4. **Murs** à 7, 3 et 1,5 studs, couloir, coin : les ailes se replient, la coquille rétrécit. Regarder aussi **depuis l'autre côté du mur**.
5. **Plafond** à 6, 8 et 12 : il monte d'un stud au plus sous 8, sinon s'arrête un stud dessous.
6. **Victime en l'air** : à moins de 3,2 studs du sol, elle se pose ; plus haut, tout se passe sur place, sans toucher le sol.
7. **Tueur à 2 studs** : ailes de 3 studs, tout ce qui est contre la caméra devient transparent.
8. **4 kills en 2 s**, au téléphone d'entrée de gamme. 9. **Kill refusé** à 0,5, 0,9 et 1,5 s : le vrai corps revient entier.
10. **Le plein soleil et la nuit** : les ailes ne sont pas du néon, une lampe les éclaire à l'ombre (`f.ombre`).

## 6. Teintes repères (8) et couleurs à 10 Robux

Tout est teinté par le code : le FBX ne porte que du gris, sauf le cadre noir et les points blancs des ailes (et la laque des filets). Lignes prêtes
pour `ANCRES` dans `CouleursSkins.lua` (à fusionner avec celles de l'arme) :

| Teinte | Rôle | Sert à |
|---|---|---|
| 235, 118, 20 | principal | vitraux des ailes, vitraux de la chrysalide, écailles |
| 235, 104, 14 | second | fin des écailles |
| 235, 166, 84 | clair | lumière du dedans, voile sur la victime, traînées, étincelles |
| 42, 166, 124 | **jade** (rôle à créer) | émail de la chrysalide, éclats |
| 18, 104, 80 | **jade_f** (rôle à créer) | vitraux éteints, poussière |
| 216, 166, 72 | **or** (rôle à créer) | anneau, fils, perles, vis, bouts d'antennes |
| 235, 232, 222 | garde | soie, souffle |

Les rôles `jade`, `jade_f` et `or` existent déjà, sous ces noms, dans `blender/couteaux/couleurs/Monarch/palettes.py`, pour chaque variante : les
reprendre tels quels (Morpho : brun ; Luna Moth : lilas ; Glasswing : or argenté ; Peacock : bleu). **Peacock** a des ailes rouges : le voile sur la
victime prend la teinte `clair`, à garder ambrée. Cadre noir et points blancs restent les mêmes dans toutes les couleurs ; si une variante veut un
cadre prune ou brun, il faut ressortir le FBX dans `EffetsCouleurs` (`effets.py`, teintes `NOIR`, `NOIR_C`, `NOIR_F`).

## 7. Vérifié / pas vérifié

**Vérifié**, hors de Roblox, avec le vrai module et le vrai `OutilsPremium` dans un faux moteur (`etude/banc.py`) :

- 470 situations (murs, coins, couloirs, plafonds, en l'air, glissade, trapu, grand, tueur à 2 et 40 studs, 400 tirages au hasard) : rien n'est
  oublié à la fin, et rien ne dépasse derrière un mur, un plafond ou le sol **au-delà des marges du banc** : 0,17 stud pour les pièces (relevée de 0,14 à
  0,17 en fin de travail : un anneau dépassait de 0,16 stud pendant une image), 0,30 pour les traînées, 0,40 pour le centre des particules, 0,45 pour les
  mains et les pieds (plus si le passage est plus étroit que ses épaules), **0,65 pour une caisse étroite** tombée entre deux rayons.
- Modèle absent ou incomplet (rend nil, sans erreur), panne en préparation, effet coupé à 8 instants, FBX importé tourné, avatar sans tête ou sans
  repères R15, 12 images par seconde.
- Dans un couloir de 4 studs, les ailes n'ont plus que 3 studs de large et dépassent surtout au-dessus des épaules : la blague passe, le spectacle moins.

**Équité, mesurée** (`etude/couverture.py` : des rayons depuis l'oeil du tueur à 14 studs ; « caché » = la pièce laisse passer moins de 20 %) :

| Un adversaire entier, caché à plus de 70 % | 5 studs derrière | 10 studs derrière |
|---|---|---|
| ailes seules (1,45 à 2,80 s) | 0,17 s | 0,17 s |
| ouverture, morceaux et ailes (1,05 à 2,80 s) | 0,23 s | **0,32 s** |
| chrysalide fermée (0 à 1,05 s), sans la règle ci-dessous | 0,83 s | 0,83 s |
| chrysalide fermée, **telle qu'elle est dans le jeu** | **0,07 s** | **0,07 s** |

**La coque s'efface quand quelqu'un est derrière** (ajouté le 2027-01-02 après une relecture) : si un adversaire vivant et visible est derrière la
chrysalide, vu de la caméra, elle passe à 75 % de transparence en 0,09 s, et redevient pleine en 0,20 s quand il en sort (`translucide`, `derriere`,
`DERRIERE = 0.75` ; vérifié 15 fois par seconde ; la détection est commune avec le billet : `OutilsPremium.adversaireDerriere`). Personne derrière = la coque
reste pleine et lourde, comme la DA le demande. Un corps rendu invisible (la vraie victime d'une mort prédite) ou caché par un mur ne compte pas.
La règle du quart de seconde est donc **tenue pour la chrysalide et pour les ailes, dépassée de peu à l'ouverture**.

Essayé dans Studio (Play, GRIDLOCK, 2027-01-02) : un bot 8 studs derrière la victime -> coque à 0,75 dès 0,05 s, on lit son nom et son corps au travers ;
personne derrière -> coque à 0. Départ du finisher : 4 ms (7,7 ms au pire) sur GRIDLOCK et CARGO.

**Pas vérifié** :

- **Les images finales ne sont pas des rendus.** `etude/*.jpg` et `film.mp4` sont dessinés par `croquis.py` (le vrai FBX, les vraies positions, une
  lumière simplifiée, pas d'ombres ; les particules sont des ronds, sans leur image). Les rendus Blender ont servi aux trois premiers tours ;
  ceux de la version finale n'ont pas eu de place dans la file. Pour les faire : `etude/etude.py`. Dans le jeu, l'effet a été vu sur plusieurs maps.
- Un vrai avatar (sac, cape, cheveux, accessoires) avec ces ailes au dos ; le rythme avec le vrai son ; un téléphone.

## 8. Écarts avec la DA, et pourquoi

1. **Ailes** : 7,1 studs mesurés de bout en bout (réglage 8). Plus petites, elles se perdaient derrière les épaules à 14 studs.
2. **Chrysalide** : 3,2 studs de large au lieu de 2,6 ; un avatar trapu ne tenait pas dedans. En goutte, pointe d'or en bas, dôme à trois segments.
3. **L'envol** s'arrête plus tôt quand le tueur est près (9,8 studs à 14 studs) : sinon l'éclat se passait au-dessus de son écran.
4. **Une aile à la fois est pleine de couleur** ; l'autre pâlit et se replie. C'est l'équité, et cela montre aussi laquelle il regarde.
5. **Ajoutés** : deux antennes (`ANTENNES = false` les enlève), une plaque d'or vissée qui tient les ailes.
6. **Écailles de la fin** : l'image du couteau jumeau, déjà en ligne, au lieu d'une nouvelle.
7. De 2,23 à 2,33 s, les ailes restent surtout derrière et sous le corps : c'est le moment le moins joli. De 1,07 à 1,30 s, il sort tête baissée : on
   voit ses cheveux avant son visage.
