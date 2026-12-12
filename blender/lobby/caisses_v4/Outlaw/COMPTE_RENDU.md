# OUTLAW CRATE v4 : compte rendu

- **Même modèle que la v3** : même silhouette, même gabarit (4,47 x 3,215 x 3,38 studs), mêmes pièces, même charnière (2,68 studs), mêmes marqueurs (mêmes places) + `Marqueur_Eclat_7`. Ouverture libre jusqu'à 180°, loquets 170°. **8 682 triangles** (v3 : 8 828 ; budget 9 000). Atlas 1024 un peu plus fin (59 px/stud, v3 : 56).
- **Bijoux** : bague de laiton crantée autour du barillet ; jonc de laiton incrusté tout autour du bandeau du couvercle ; les cartouches croisées sont posées sur une **boucle de ceinturon** émaillée bleu nuit (lunette chromée, filet de laiton, reflet de vernis) ; lunettes chromées autour des 4 barrettes néon et des chevrons du couvercle ; nervure bleue vernie en relief sur les 2 leviers (v3 : un aplat).
- **Chrome qui ne fait plus « plastique blanc »** : en v3 la ligne d'horizon peinte était plus fine qu'un pixel de la texture, donc invisible ; elle fait maintenant 4 pixels (ciel blanc, horizon bleu nuit net, retour de sol bleuté). Rivets bombés lisses (v3 : cônes à 8 pans), culots à 14 pans.
- **Peinture** : laque bleue plus profonde, 2 reflets francs sur le dessus du couvercle, flancs de la trappe en dégradé, gorges sombres autour des néons, dessous du couvercle (soleil + médaillon chromé + cartouches) net.
- **Ménage** : les faces noyées dans les murs (pieds des coiffes, embases, pattes) sont supprimées : triangles et place de texture rendus aux détails.
- **Vie (même code, rien à changer)** : le barillet avance **cran par cran** (60° toutes les 2 s, arrêt net sur chaque cran) = la rotation v3 30°/s + 2 oscillations sur le même axe (Monde.lua et Ouverture.lua additionnent les entrées « attente » d'une pièce). La plaque d'identité garde son balancier ±7° et tourne aussi un peu sur elle-même (±6°, 4,3 s) ; aucun contact vérifié aux 4 extrêmes.
- **Effets** : mêmes couleurs, même ambiance (étincelles électriques + douilles), `Marqueur_Eclat_7` ajouté sur la lunette de la boucle.
- **Rendus** (`rendus/`) : vitrine, vitrine_sombre, ouverte, gros_plan, lobby, `comparaison_v3_v4.png` (v3 à gauche) + `icone_Outlaw.png` (512, mêmes réglages que la v3, lisible à 64 px). 3 tours d'auto-critique (émail trop clair assombri, boucle agrandie, horizon du chrome épaissi, nervure des leviers passée en relief, culots arrondis). Comparée aux v4 Starter, Bounty, Vault, Noël : Outlaw reste « chrome + quelques touches de laiton », sous le Bounty tout en or.
- **Blender du user** : la v4 texturée est dans la scène `CV4_Outlaw`. Scène affichée pas touchée, `CV2_*` pas touchées.

## Pour le pilote (installer)
1. Envoyer `Caisse_Outlaw.fbx`, les 4 textures `Outlaw_Couleur.png`, `Outlaw_Normale.png`, `Outlaw_Rugosite.png`, `Outlaw_Metal.png`, et `icone_Outlaw.png`.
2. Remplacer `ReplicatedStorage.LobbyCaisses.Outlaw` comme en v3 : SurfaceAppearance (4 textures) sur `Corps`, `Couvercle`, `Serrure`, `Anim_Barillet`, `Anim_Loquet_G`, `Anim_Loquet_D`, `Anim_Medaillon` ; les 5 `Neon_*` en Neon sans texture ; `Marqueur_*` invisibles, sans collision.
3. Attributs : `Animations` = `fiche.animations` sans les « note » (8 entrées, dans l'ordre : les 3 « attente » du barillet AVANT son entrée « secousses ») ; `Effets` = `fiche.effets` (7 éclats).
4. `src/StarterPlayerScripts/ClientLobby/Style.lua` ligne 651 : `caisse_Outlaw` = le nouvel ID de l'icône.
5. Aucun code nouveau, aucun texte de jeu nouveau.

## À vérifier en jeu
- Le barillet s'arrête net sur chaque cran (pas de recul) ; il se fige aux secousses puis part avec la `Serrure`. La plaque se balance et tourne sans entrer dans le mur.
- Chrome et laiton lisibles dans le ViewportFrame (pas noirs) ; la boucle émaillée ressort sous les cartouches.

```lua
local m = game.ReplicatedStorage.LobbyCaisses.Outlaw
print((m.Marqueur_Charniere_A.Position - m.Marqueur_Charniere_B.Position).Magnitude) -- ~2.68
print(#game.HttpService:JSONDecode(m:GetAttribute("Animations")), m:FindFirstChild("Marqueur_Eclat_7") ~= nil) -- 8  true
```
