# Skin « RECKONING » (MYTHIC) : direction artistique (2026-12-22)

Document commun au modèle du revolver, aux objets du finisher, aux sons et aux effets. Demande du user : un Sheriff
**MYTHIC**, « **Le Juge du Jugement Dernier** », thème **angélique / céleste**. Carte blanche sur les animations, les sons
et les effets. **Revolver seul** (il garde le couteau Classic).

## 1. L'idée en une phrase

**L'arme du Juge du dernier jour** : deux marbres, le **blanc** (l'innocence) et le **noir** (la faute), une **balance**
qui penche toute seule, un **œil** qui s'ouvre à mesure que le procès avance, un chien en forme de **maillet** qui frappe
la sentence à chaque tir. Solennel, immense, un peu effrayant de beauté.

Nom : **RECKONING** (« the day of reckoning » = le jour du Jugement). Identifiant partout : `Reckoning`.

**Céleste imaginaire** : pas de croix (attention à la garde de la lame : jamais une forme de croix), pas de prière, pas de
texte sacré, aucun symbole d'une religion réelle. Aucun texte ni logo.

## 2. Ce qui le rend unique ici (à ne pas confondre avec)

| Skin existant | Son terrain à lui | Donc, sur le Reckoning |
|---|---|---|
| **Seraph** (EPIC), le gros piège | ivoire brillant, or jaune, saphir ; plumes, halo, ailes ; cloches et harpe ; rayon + ailes dans le dos | **aucune plume, aile ni halo, aucun bleu** ; le blanc est un **marbre froid veiné et mat** face à un **marbre noir** ; silhouette de tribunal : colonne, lame, balance |
| **Requiem** (MYTHIC) | obsidienne et argent, violet, gothique, cloche, glas, cathédrale, « VERDICT DES ÂMES » | pas de violet, pas d'argent, pas de cloche ni de glas, pas d'ogive ni de vitrail, jamais le mot « verdict » |
| Astral (EPIC) | anneaux d'astrolabe, bleu nuit, étoiles | pas d'anneaux qui tournent, pas d'étoiles |
| Valkyrie (RARE) | ailes | pas d'ailes |
| Kitsune (EPIC) | blanc + rouge, objet qui pend sous le canon | le rouge = seulement les 6 sceaux et un cordon ; ce qui pend = les **deux plateaux** d'une balance, de chaque côté |
| Viper / Zenith | gris anthracite + or, anguleux | marbre veiné sculpté, œil, lame |
| Hollyquill | piquants dressés, lumières qui comptent les balles, tour sur soi, frisson, barillet au pouce, spirale, boule qui éclate, paillettes, neige | rien de tout ça ; donc aucune rangée de pointes ni de lumières |

## 3. Silhouette

- Lue **de derrière à gauche** (la vue FPS) : l'**Œil** dans son amande d'or sur la carcasse de marbre noir ; le
  **maillet** de marbre blanc (le chien) ; les **deux plateaux d'or** de la balance suspendus de part et d'autre, juste
  devant le barillet ; au bout, la **lame de lumière** sous le canon.
- De profil : canon = **colonne cannelée** de marbre blanc (tribunal antique) avec un chapiteau d'or à la bouche ; dessous,
  une **large lame de glaive** en or pâle avec une gouttière de lumière, qui dépasse un peu la bouche vers le bas ;
  carcasse de marbre noir veiné d'or aux moulures d'or ; crosse de cuir **cramoisi** drapée comme une robe de juge,
  pommeau en **socle de maillet** (disque d'or et de marbre).
- Barillet de marbre noir à bagues d'or, portant **6 sceaux de cire cramoisie** (un par chambre).

## 4. Palette (sRGB 0-255)

| Rôle | Couleur | Matière |
|---|---|---|
| Marbre blanc (canon, maillet, détails) | (222, 222, 230), veines gris-bleu (150, 154, 170) | non métal, rugosité 0,4-0,5, plutôt froid et mat (surtout pas ivoire) |
| Marbre noir (carcasse, barillet) | (58, 54, 64) → (84, 78, 90) sur les arêtes, veines d'or (222, 178, 96) | non métal, rugosité 0,34-0,42 ; lisible, JAMAIS noir pur |
| Or pâle ancien (lame, balance, amande de l'œil, moulures) | (238, 206, 140) | métal 1, rugosité 0,34-0,42 |
| Cramoisi (sceaux de cire, crosse, cordon) | (164, 22, 38) | non métal ; cire 0,35, cuir 0,6 |
| Lumière du jugement (iris, gouttière de la lame, fissures) | blanc chaud (255, 236, 196) → cœur (255, 252, 240) | pièces `Lueur_*`, allumées par le jeu |
| Pupille | (20, 16, 22) | mat |

Répartition visible en vue FPS : **marbre noir 35 %, or pâle 30 %, marbre blanc 20 %, cramoisi 10 %, lumière 5 %**.

## 5. Ce qui bouge (codé par le pilote)

- **L'Œil** : deux paupières d'or et un iris de lumière sur chaque flanc. Clos à 0 kill, il s'entrouvre d'un cran par
  kill ; à 5 et plus il est **grand ouvert**, l'iris brûle et **regarde** autour de lui.
- **La balance** : le fléau pivote, les plateaux restent d'aplomb et se balancent quand on bouge (inertie). Elle penche
  du côté de la faute avec la série de kills ; à 5 et plus, elle est à fond.
- **Le maillet** (le chien) : armé, il frappe à chaque tir.
- **Les 6 sceaux** : à chaque tir, celui de la chambre tirée se brise ; à la recharge, ils sont apposés un par un.
- **La lame** : la lumière de sa gouttière monte avec la série et court jusqu'à la pointe au tir.

## 6. Univers sonore

**Maillet** de juge (bois dur sur pierre, sec, avec une salle immense autour), **trompettes célestes** (cuivres nobles,
synthétisés), **chœur** sans paroles, **chaînes et plateaux** de la balance (métal fin), **pierre** qui glisse, **cire** qui
craque, **lumière** (souffle clair et tendu). Mode **ré dorien, qui s'ouvre en ré majeur** à la sentence. Jamais de cloche,
de glas, de harpe, d'orgue ni de carillon.

La série de kills est un **procès** : 1 « silence dans la salle » (un coup de maillet) ; 2 l'accusation (deux coups, la
balance tinte) ; 3 la balance penche (plateau qui tombe, premières trompettes) ; 4 les sceaux se brisent (six craquements
qui accélèrent, trompettes, chœur) ; 5 **la sentence** (maillet colossal, cuivres et chœur au complet).

## 7. Tir

Éclair **blanc-or** bref en losange étiré vers l'avant, éclats de lumière, deux ou trois fragments de cire rouge ; traînée
de balle blanc-or, fine et droite comme un trait. Tout a disparu en 0,2 s et rien ne cache la cible en visée.

## 8. Finishers

**Normal, « THE WEIGHING »** (3,00 s) : une **balance géante** d'or et de marbre sort du sol derrière la victime, soulevée
sur un plateau ; elle hésite, puis **tombe du côté de la faute** ; l'**œil** s'ouvre au-dessus du fléau ; un **maillet de
lumière** s'abat : la victime n'est plus que feuilles d'or et éclats noirs qui montent. La balance vide revient d'aplomb
et s'efface.

| s | |
|---|---|
| 0,00 | un coup sec ; la victime est figée dans la lumière |
| 0,15-0,60 | la balance monte du sol, le plateau soulève la victime |
| 0,75 / 1,00 | elle penche à droite, puis à gauche |
| 1,25 | **le plateau tombe** (choc au sol) |
| 1,30-1,55 | l'œil s'ouvre |
| 1,55-1,75 | le maillet tombe du ciel |
| 1,75 | **SENTENCE** (le corps disparaît) |
| 1,75-3,00 | feuilles d'or et éclats qui montent, la balance s'efface |

**À 5 kills et plus, « DAY OF RECKONING »** (4,20 s) : un **soleil noir** à couronne blanche s'ouvre au-dessus ; **le Juge**
se dresse derrière la victime, colosse de marbre drapé, sans visage, un seul œil de lumière sous le capuchon ; **six sceaux**
se brisent autour d'elle, de plus en plus vite ; il lève son maillet, un silence, et **la sentence tombe**.

| s | |
|---|---|
| 0,00 | grondement grave, le soleil noir s'ouvre, un cône de lumière tombe |
| 0,30-1,10 | le Juge se dresse |
| 0,60 / 0,80 / 1,00 / 1,18 / 1,34 / 1,48 | les six sceaux se brisent |
| 1,60-2,05 | il lève le maillet |
| 2,10-2,25 | silence |
| 2,25 | **SENTENCE** (le corps disparaît), onde de choc, le soleil noir devient blanc |
| 2,30-4,20 | feuilles d'or qui montent ; l'œil se ferme, le Juge s'efface |

Règles : rien ne se voit à travers un mur, rien ne gêne le tueur, rien ne reste au sol.

## 9. Place dans la hiérarchie

MYTHIC : au niveau du Water Gun, du Wyrmfire et du RGX, ou au-dessus ; plus spectaculaire que le Dawnlotus.
HOLLYQUILL reste le plus beau et le plus rare.
