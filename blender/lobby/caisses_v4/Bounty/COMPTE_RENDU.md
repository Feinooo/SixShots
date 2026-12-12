# Bounty v4 : compte rendu

- **Même modèle que la v3** : même silhouette, même gabarit (4,50 x 3,43 x 3,55 studs), mêmes pièces, même charnière (2,46 studs), mêmes marqueurs (mêmes places). Ouverture libre jusqu'à 180°. **8 822 triangles** (budget 9 000). Atlas 1024, Metal ≤ 0,2.
- **Or « bijou » refait** : or plus propre et plus chaud, sans traînées ; vraie ligne de reflet nette sur les arches, sangles et ceintures ; ombres orangées ; arches et sangles plus rondes (plus de points dans les courbes, plus de facettes visibles).
- **Gemme du dôme** : en Neon, Roblox effaçait toutes ses facettes. Maintenant la couronne taillée est PEINTE dans le `Couvercle` (violet profond, facettes visibles, petit reflet) et `Neon_Gemme_C` n'est plus que le CŒUR (une étoile à 8 branches qui prend la couleur de la rareté). Sertissure refaite (coupelle et bague tournées, perles rondes).
- **Détails nets** : étoiles de shérif des flancs et de l'arrière repeintes (facettes 2 tons, anneau net, 5 boules) avec plus de place dans la texture ; étoile-serrure plus contrastée ; moyeu tourné avec une gorge ; trou de serrure plus net ; pieds tournés.
- **Vie sur le socle** : `Anim_Rosettes_C` plus calme (24°/s au lieu de 36). NOUVEAU : `Anim_Etoile` se balance doucement en attente (± 6°, 4,5 s, axe avant), puis fait ses 2 tours aux secousses comme en v3 et s'envole avec la `Serrure`.
- **Ambiance** (`fiche.effets.ambiance`) : l'ancien texte contenait « éclair », ce qui déclenchait les éclairs électriques à l'ouverture ; remplacé par « flash blanc » + « pluie de pièces d'or » + paillettes.
- **Rendus** (`rendus/`) : vitrine, vitrine_sombre, ouverte, gros_plan, lobby, studio_hero, `comparaison_v3_v4.png` + `icone_Bounty.png` (512, mêmes réglages que la v3, lisible à 64 px). 3 tours d'auto-critique (filet de l'étoile qui crénelait enlevé, couronne de gemme trop pâle assombrie, gorge du moyeu élargie, filet « corde » de l'anneau enlevé). Comparée aux v4 Starter et Outlaw : même échelle et même lumière, progression lisible.
- **Blender du user** : la v4 finie (texturée) est chargée dans la scène `CV4_Bounty`. Scène affichée pas touchée, `CV2_*` pas touchées.

## Pour le pilote (installer)
1. Envoyer `Caisse_Bounty.fbx`, les 4 textures `Bounty_Couleur.png`, `Bounty_Normale.png`, `Bounty_Rugosite.png`, `Bounty_Metal.png`, et `icone_Bounty.png`.
2. Remplacer `ReplicatedStorage.LobbyCaisses.Bounty` comme en v3 : SurfaceAppearance (4 textures) sur `Corps`, `Couvercle`, `Serrure`, `Anim_Etoile`, `Anim_Rosettes_C` ; tous les `Neon_*` en Neon ; `Marqueur_*` invisibles, sans collision.
3. Attributs : `Animations` = `fiche.animations` sans les « note » (3 entrées : 2 pour `Anim_Etoile`) ; `Effets` = `fiche.effets` sans `note_*` (nouvelle ambiance).
4. `src/StarterPlayerScripts/ClientLobby/Style.lua` ligne 652 : `caisse_Bounty` = le nouvel ID de l'icône.
5. Aucun code nouveau, aucun texte de jeu nouveau, aucun patch.

## À vérifier en jeu
- L'or reste chaud dans le ViewportFrame ; facettes de la couronne visibles, cœur de la gemme coloré (rareté).
- L'étoile se balance en attente, s'arrête aux secousses, fait ses 2 tours puis part avec le moyeu ; pas d'éclairs électriques à l'ouverture.

```lua
local m = game.ReplicatedStorage.LobbyCaisses.Bounty
print((m.Marqueur_Charniere_A.Position - m.Marqueur_Charniere_B.Position).Magnitude) -- ~2.46
print(m.Neon_Gemme_C.Material, #game.HttpService:JSONDecode(m:GetAttribute("Animations"))) -- Neon  3
```
