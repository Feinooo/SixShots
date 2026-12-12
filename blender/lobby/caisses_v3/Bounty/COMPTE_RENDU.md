# Bounty v3 : compte rendu

- **Même base que la v2** : même coffre bombé violet + or, même gabarit (4,50 x 3,43 x 3,55 studs, +1 % de haut à cause de la gemme), mêmes pièces, même charnière (2,46 studs). Ouverture libre jusqu'à 180°. **8 592 triangles** (budget 9 000). Atlas 1024, Metal ≤ 0,2 (l'or est peint).
- **Plus beau** : laque violette plus profonde (dégradé indigo -> orchidée, liseré de vernis sur chaque planche, double reflet de fenêtre sur le dôme) ; or « bijou » saturé (ombres orangées, reflets blanc-or peints, filets gravés sur les sangles et ceintures) ; étoile de shérif gravée en or sur les flancs et l'arrière.
- **Bijoux** : gemme du dôme taillée en brillant, sertie de 6 griffes rondes et d'une couronne de 16 perles d'or ; rosaces d'or rayonnantes sur les flancs du couvercle (`Anim_Rosettes_C`) autour des petites gemmes ; 2 cabochons lumineux sur l'avant (`Neon_Cabochons`) ; 3 lignes néon qui suivent les arches (`Neon_Arches_C`).
- **Vie sur le socle** : `Anim_Rosettes_C` tourne lentement (attente, 36°/s, axe gauche-droite, suit le couvercle). `Anim_Etoile` (l'étoile + ses 5 boules) fait 2 tours qui ralentissent pendant les secousses, puis s'envole avec la `Serrure` (qui ne garde que le moyeu et le trou de serrure).
- **Effets** : 6 `Marqueur_Eclat_*` (gemme, étoile, rosace, cabochon, arche, coin), `Marqueur_Lueur` devant la caisse, `Marqueur_Jaillissement` au fond. `fiche.json` : `animations` + `effets` (violet 150,70,245 / or 255,200,70, ambiance : paillettes d'or et petites étoiles violettes).
- **Rendus** : vitrine, vitrine_sombre, ouverte, gros_plan, lobby, studio_hero, comparaison_v2_v3 + icône 512 (mêmes réglages que la v2, lisible à 64 px). 4 tours d'auto-critique (or devenu kaki corrigé, reflets sur les sangles, vernis des planches, filets plus lisibles). Progression vérifiée : Starter < Outlaw < Bounty < Vault < Noël.
- **Blender du user** : la v3 finie (texturée) est chargée dans `CV2_Bounty`, à la place de la v2. Scène affichée pas touchée.

## Pour le pilote (installer)
1. Envoyer `Caisse_Bounty.fbx` (un seul modèle), les 4 textures `Bounty_*.png` et `icone_Bounty.png`.
2. Remplacer `ReplicatedStorage.LobbyCaisses.Bounty` comme en v2 : SurfaceAppearance (les 4 textures) sur `Corps`, `Couvercle`, `Serrure`, `Anim_Etoile`, `Anim_Rosettes_C` ; tous les `Neon_*` en Neon couleur de la caisse (2 nouveaux : `Neon_Arches_C`, `Neon_Cabochons`) ; tous les `Marqueur_*` invisibles, sans collision.
3. Attributs du modèle : `Animations` = `fiche.animations` sans les « note » ; NOUVEAU `Effets` = `fiche.effets` sans `note_eclats` / `note_lueur`. Le champ `suit` de l'animation suffit pour que l'étoile parte avec la serrure (Ouverture.lua l. 403) ; l'attribut `Suit = "Serrure"` sur `Anim_Etoile` est une sécurité en plus.
4. `src/StarterPlayerScripts/ClientLobby/Style.lua` ligne 651 : `caisse_Bounty` = le nouvel ID de l'icône.
5. Aucun code nouveau, aucun texte nouveau. À vérifier en jeu : l'or reste chaud dans le ViewportFrame ; les fines lignes `Neon_Arches_C` se voient sans baver ; vitesse des rosaces ; l'étoile qui tourne aux secousses puis s'envole bien avec le moyeu.
