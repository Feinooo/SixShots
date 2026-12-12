# STARTER CRATE v4 : compte rendu, 2026-12-12

- **Même modèle que la v3** : même silhouette, mêmes pièces, même charnière (A-B = 2,5, réimport FBX vérifié), mêmes marqueurs aux mêmes places + `Marqueur_Eclat_6_C` (coin avant droit du couvercle). Gabarit 4,556 x 3,44 x 3,711 studs (largeur +1,5 % : les anneaux des médailles autour des poignées). Ouverture libre jusqu'à 180°. **8 288 triangles** (v3 : 8 768 ; budget 9 000). Atlas 1024, 40 px/stud, Metal <= 0,22.
- **Vie (code inchangé)** : 2 **médailles porte-bonheur** (`Anim_Breloque_G`, `Anim_Breloque_D`) pendent aux poignées et se balancent (oscillation ±8°, 2,6 s, la droite décalée de 0,35 de phase). L'anneau est concentrique à la barre : aucun contact pendant le balancement. Médaille ivoire guillochée, petit trèfle vert, filet vert, œillet d'acier.
- **Matières** : laque verte plus profonde posée sur un vrai fil du bois (veines « flamme » larges et douces) ; un seul reflet de fenêtre doux (le trait fin de la v3 se lisait comme une rayure) ; bois miel à veines flamme + liseré clair + bande satinée ; acier « chrome cartoon » (ciel clair, horizon net, sol bleuté) réglé par zone : feuillards, moraillon, poignées, coins ; trèfle poinçonné sur les 4 coins du couvercle.
- **Détails** : lunette du médaillon tournée (profil en gorge) + 4 rivets ; trèfle aux feuilles bombées, un point de vernis par feuille ; cadenas avec 4 rivets en relief, écusson vert sans la bague peinte crénelée de la v3, reflet en croissant ; dessous du couvercle : 16 rayons crème doux derrière le grand trèfle.
- **Ménage** : faces cachées des planches supprimées (triangles rendus aux médailles et aux rivets). Les détails plus petits qu'un pixel de texture (clous peints, rivets peints) sont passés en géométrie ou retirés.
- **Auto-critique (4 tours)** : anneau rond trop large (gabarit +4,1 %) -> anneau serré en « stade » ; rayures des reflets -> une seule bande douce ; dessus des feuillards blanc pur et écusson crénelé -> acier bleuté, bord lisse ; planches « plastique » -> fil du bois sous la laque. Comparée aux v4 Outlaw, Bounty, Vault, Noël : même studio, Starter reste la plus simple (bois + acier, ni or ni gemme).
- **Rendus** (`rendus/`) : vitrine, vitrine_sombre, ouverte, gros_plan, lobby, `comparaison_v3_v4.png` (v3 à gauche) + `gros_plan_face.png` (contrôle cadenas + médaille) ; `icone_Starter.png` (512, mêmes réglages que la v3, lisible à 64 px).
- **Blender du user** : la v4 texturée est dans la scène `CV4_Starter` (objets `CV4_Starter_V4_*`). Scène affichée et scènes `CV2_*` pas touchées.

## Pour le pilote (installer)
1. Envoyer `Caisse_Starter.fbx`, `Starter_Couleur.png`, `Starter_Normale.png`, `Starter_Rugosite.png`, `Starter_Metal.png`, `icone_Starter.png`.
2. Remplacer `ReplicatedStorage.LobbyCaisses.Starter` comme en v3 : même SurfaceAppearance sur les **7** pièces `Corps`, `Couvercle`, `Serrure`, `Anim_Trefle_C`, `Anim_Anse`, `Anim_Breloque_G`, `Anim_Breloque_D` ; les 5 `Neon_*` en Neon sans texture ; `Marqueur_*` invisibles sans collision ; attribut `Suit = "Serrure"` sur `Neon_Serrure` (comme en v3).
3. Attributs : `Animations` = `fiche.animations` sans les « note » (4 entrées) ; `Effets` = `fiche.effets` (6 éclats).
4. `src/StarterPlayerScripts/ClientLobby/Style.lua` ligne 651 : `caisse_Starter` = le nouvel ID de l'icône.
5. Aucun code nouveau, **aucun texte de jeu nouveau**.

## À vérifier en jeu
- Les 2 médailles se balancent sous les poignées sans entrer dans les planches, aussi pendant les secousses de l'ouverture ; le trèfle du médaillon tourne toujours avec le couvercle ; l'anse s'ouvre avec le cadenas.
- Chrome lisible dans le ViewportFrame (pas noir) ; `Neon_Filet_C` visible dans la vitrine.

```lua
local m = game.ReplicatedStorage.LobbyCaisses.Starter
print((m.Marqueur_Charniere_A.Position - m.Marqueur_Charniere_B.Position).Magnitude) -- ~2.5
print(#game.HttpService:JSONDecode(m:GetAttribute("Animations")), m.Neon_Serrure:GetAttribute("Suit"), m:FindFirstChild("Anim_Breloque_D") ~= nil) -- 4  Serrure  true
```
