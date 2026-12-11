# Contrat : les CAISSES 3D et les ICÔNES du lobby — 2026-12-11

Le jeu (SixShot Revolvers, FPS revolver + couteau sur Roblox) reçoit un lobby avec économie : pièces, caisses de
skins, passe de combat, mode classé, boutique Robux. Il faut des **modèles 3D de caisses** et des **icônes** propres,
originaux, dans la DA du jeu. Le pilote (Opus) envoie tout sur Roblox, installe, code les animations et l'interface.

## DA commune (lis avant de commencer)
- Le jeu : arène « cartoon propre » façon shooter Roblox moderne, très lumineux, couleurs saturées et franches,
  formes nettes à petits biseaux, peu de détails mais bien choisis. Regarde `blender/maps/vertex/rendus`,
  `blender/maps/snowglobe/rendus`, `blender/hollyquill/` (rendus du bundle de Noël), `page_jeu/images/*.png` (les
  visuels de la page du jeu : c'est le ton voulu), `images_ui/couronne/couronne.py` (icône faite maison).
- Couleurs de rareté du jeu (barres, lueurs) : STANDARD 125,132,146 ; UNCOMMON 80,195,110 ; RARE 70,140,255 ;
  EPIC 165,90,245 ; LEGENDARY 255,165,40 ; MYTHIC 43,255,110 ; LIMITED = dégradé rouge 255,46,86 / or 255,196,70 /
  vert sapin 46,214,120.
- Rien d'un autre jeu, aucune marque, **aucun texte écrit dans les modèles ni les images** (le jeu écrit les noms).
- Skill locale : `C:\Users\User\.claude\skills\blender-armes` (studio de rendu, goûts du user) si elle existe ;
  rendus en view transform **Standard** (AgX rend les rouges saumon).

## Agent B1 — les 5 caisses (dossier `blender/lobby/caisses/`)
| Id | Nom en jeu | Idée (libre à toi, original) | Accent |
|---|---|---|---|
| `Starter` | STARTER CRATE | caisse en bois cerclée de fer, simple et robuste | vert UNCOMMON |
| `Outlaw` | OUTLAW CRATE | caisse d'armes peinte, coins métal, plus nerveuse | bleu RARE |
| `Bounty` | BOUNTY CRATE | coffre de prime, ferrures dorées, plus riche | violet EPIC |
| `Vault` | LEGEND VAULT | petit coffre-fort blindé, cadran, or et orange, impressionnant | orange LEGENDARY |
| `Noel` | CHRISTMAS CRATE | caisse cadeau de Noël 2026 (papier, ruban, gros nœud, houx, or) : la plus festive | rouge / or / vert |
- Une progression qu'on lit d'un coup d'œil : plus la caisse est chère, plus elle est riche et brillante. Même
  gabarit pour les 4 premières (~4,5 x 3,2 x 3,2 studs, la `Noel` peut être un peu plus haute), posées à plat.
- **Pièces nommées** (pour l'animation d'ouverture codée par le pilote) : `Corps` (tout ce qui reste fixe),
  `Couvercle` (tout ce qui s'ouvre ; pour `Noel` : le couvercle avec le nœud), `Serrure` (pièce qui saute à
  l'ouverture, optionnelle mais conseillée), `Neon_*` (bandes / gemmes qui s'allument à la couleur de la rareté
  sortie : le pilote les met en Neon et choisit leur couleur), `Marqueur_Charniere_A` / `Marqueur_Charniere_B`
  (2 petits cubes sur l'axe de rotation du couvercle), `Marqueur_Centre`, `Marqueur_Dessous` (centre de la face du
  dessous), `Marqueur_Avant` (1 stud devant le centre de la face avant).
- Matières : **une texture atlas par caisse** (`<Id>_Couleur.png` 1024, + `_Normale`, `_Rugosite`, `_Metal` si utile),
  faite maison (numpy ou nœuds Blender cuits), sauf les `Neon_*` (sans texture). <= 6 000 triangles par caisse.
- Livrables par caisse dans `blender/lobby/caisses/<Id>/` : `Caisse_<Id>.fbx`, textures, `fiche.json` (noms des
  pièces, taille, axes), `rendus/vitrine.png` (3/4, fond studio), `rendus/ouverte.png` (couvercle ouvert à 110°), et
  **l'icône** `icone_<Id>.png` 512 x 512 **fond transparent** (3/4 face légèrement plongeant, caisse fermée, bien
  cadrée, léger contour sombre lisible sur fond sombre ou clair). Un script `caisses.py` relançable (headless) qui
  fait tout, et `COMPTE_RENDU.md` (15 lignes max).

## Agent B2 — les icônes (dossier `blender/lobby/icones/`), toutes en PNG 512 x 512 fond transparent
1. **Emblèmes de rang** (mode classé) : `rang_IRON`, `rang_BRONZE`, `rang_SILVER`, `rang_GOLD`, `rang_PLATINUM`,
   `rang_DIAMOND`, `rang_SIXSHOOTER` (le plus haut, unique : barillet de revolver, or et rouge/blanc lumineux).
   Une même famille de formes (écusson / insigne), qui se complexifie et brille de plus en plus. Les divisions
   I / II / III sont dessinées par le jeu par-dessus : laisse de la place en bas.
2. **Pièce du jeu** (`piece.png`) + **5 tas de pièces** pour les packs (`pieces_1` petit sac … `pieces_5` montagne /
   coffre débordant). La pièce du jeu existe déjà dans le HUD : face dorée en dégradé, cercle gravé, **éclair jaune
   clair cerné d'orange** au centre, reflet blanc, tranche orange foncé (206,104,24). Garde-la reconnaissable.
3. **Passe** : `passe_premium` (badge or et violet, prestigieux), `passe_gratuit` (même badge, sobre, bleu),
   `saut_1` (+1 palier : chevron), `saut_10` (+10 paliers : double chevron doré).
4. **Boutique** : `starter_pack` (petit paquet : pièces + une caisse en bois), `x2_pieces` (2X : deux pièces
   superposées avec un éclat ; pas de chiffre écrit, le jeu écrit « 2X »).
5. **Connexion** : `cadeau` (cadeau du jour), `cadeau_gros` (le gros cadeau du 10e jour, doré).
6. **Mode** : `mode_normal` (revolver + cible, orange), `mode_classe` (revolver + couronne / laurier, violet et or).
- Script `icones.py` relançable (headless), `planche.png` (toutes les icônes sur une grille pour les comparer) et
  `COMPTE_RENDU.md` (10 lignes max). Lisible en petit (64 px) : formes simples, contour sombre.

## Règles (B1 et B2)
- N'écris QUE dans ton dossier. Lecture libre du dépôt. Pas de Studio, pas d'upload, pas de git.
- Blender **headless** (il n'y a qu'un Blender ouvert, celui du user, et d'autres agents l'utilisent) :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script> -- <args>` avec des
  chemins ABSOLUS. Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
- Auto-critique (au moins 2 tours) sur tes rendus : regarde-les vraiment (outil de lecture d'image), compare entre
  eux, corrige ce qui fait « IA », chargé, flou ou terne. Le user rejette vite ce qui fait « IA ».
