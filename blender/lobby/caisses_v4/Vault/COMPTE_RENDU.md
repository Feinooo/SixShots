# LEGEND VAULT v4 : compte rendu (2026-12-12)

- **Même modèle que la v3.** Même silhouette, même taille (4,54 x 3,39 x 3,54 studs), mêmes 13 pièces, même charnière A -> B (ouverture libre jusqu'à 180°), mêmes marqueurs (+ 2 nouveaux). **7 464 triangles** (v3 : 8 666, budget 9 000) : 1 200 faces cachées retirées (dessous du socle, fonds, bouchons collés).
- **Texture nette.**
  - Atlas 1024 mieux rempli (60 % au lieu de 41 %) : 62 px/stud au lieu de 46 (+35 % de netteté).
  - Peinture faite en 2048 puis réduite : les filets et gravures n'ont plus d'escaliers.
  - **Bug de la v3 corrigé** : à la cuisson, les marges d'une pièce écrasaient la texture d'une autre (14 % du Corps). C'étaient les taches claires des charnières et les coutures aux coins du socle et de la ceinture. Il n'y en a plus aucune.
- **Matières et détails (peints, pas de nouvelle pièce).**
  - Couronne-soleil refaite : demi-jonc d'or + 16 rayons taillés à arêtes vives (avant : 8 rayons plats).
  - Bagues d'or sur les colonnes. Moulure gravée sur la ceinture et la bande du couvercle. 2 sillons sur la lunette de la porte.
  - 12 index d'or sur la porte. Gâches bordées d'or. Moraillons gravés (bordure + chevron).
  - Gloire de 24 rayons derrière la porte, soleil gravé au dos.
  - Ombres de contact nettes sous les boulons, les moraillons et au pied des colonnes. Or moins blanc au sommet.
- **Vie sur le socle** (`fiche.json`, `animations`) : la couronne tourne (12 s/tour) ET lévite (+0,06 stud, 4 s). À l'ouverture, elle fait un dernier tour rapide (0,9 s). Le volant cherche la combinaison (+-25°, 5 s), puis 2 tours pendant les secousses. Monde.lua et Ouverture.lua savent déjà tout jouer : aucun code à changer. Éclats : + `Marqueur_Eclat_7` / `_8` (coins avant du socle d'or).

## À envoyer (pilote)
1. `Caisse_Vault.fbx` (remplace le modèle v3 ; mêmes noms de pièces).
2. Les 4 textures `Vault_Couleur.png`, `Vault_Normale.png`, `Vault_Rugosite.png`, `Vault_Metal.png` : une SurfaceAppearance sur Corps, Couvercle, Serrure, Anim_Cadran, Anim_Couronne_C (les `Neon_*` restent sans texture).
3. `icone_Vault.png` (512, fond transparent, même cadrage que la v3).
4. L'attribut `Animations` = la liste `animations` de `fiche.json` (5 entrées).

**Textes affichés nouveaux** : aucun. **Patchs** : aucun.

## À vérifier en jeu
- La couronne tourne et monte/descend doucement, sans toucher la gemme. À l'ouverture, elle fait un tour rapide qui ralentit.
- Le volant oscille en attente, puis fait 2 tours pendant les secousses.
- L'or n'est pas noir dans le ViewportFrame. Les néons prennent la couleur de la rareté. Pas de couture claire aux coins.
- En Play, côté client (barre de commande) :
  `local m=game.ReplicatedStorage.LobbyCaisses.Vault print(#game.HttpService:JSONDecode(m:GetAttribute("Animations"))) for _,n in {"Corps","Couvercle","Serrure","Anim_Cadran","Anim_Couronne_C"} do print(n, m:FindFirstChild(n,true):FindFirstChildOfClass("SurfaceAppearance")~=nil) end local c=workspace:FindFirstChild("Caisse_Vault",true):FindFirstChild("Anim_Couronne_C",true) local y=c.Position.Y task.wait(2) print("levitation", c.Position.Y-y)`
  On doit voir 5, puis 5 fois true, puis un petit écart non nul.
