# STARTER CRATE v3 : compte rendu, 2026-12-12

- **Même base que la v2** : même silhouette et même gabarit (4,49 x 3,44 x 3,71 studs, hauteur +1,5 % à cause du médaillon), mêmes pièces, même charnière (A-B = 2,5, réimport FBX vérifié), ouverture libre jusqu'à 180°.
- **Plus beau, plus de dopamine** : planches vernies en volume (dégradé vert sapin -> vert pomme, reflet sous chaque arête), bois miel plus chaud, acier clair avec reflet d'horizon, occlusion douce teintée, aucune saleté. Détail précieux : un **médaillon trèfle à 4 feuilles** sur le couvercle (lunette d'acier rivetée, fond émail ivoire, trèfle vert verni, cabochon lumineux au centre), qui se lit encore en icône 64 px. Le cadenas a un écusson d'émail vert et un trou de serrure lumineux. Un grand trèfle est peint sous le couvercle (visible à l'ouverture). Toujours sans or ni gemme : la moins riche des 5, la progression reste lisible.
- **Néons** (5) : `Neon_Fente` et `Neon_Interieur` (comme en v2), `Neon_Filet_C` (liseré autour des planches du dessus), `Neon_Cabochon_C` (cœur du trèfle), `Neon_Serrure` (trou de serrure).
- **Animations** (2 pièces `Anim_*`) : `Anim_Trefle_C` tourne en attente (360°, 8 s, vitesse 45, suit le Couvercle) ; `Anim_Anse` s'ouvre au saut du cadenas (-100° autour de sa jambe gauche, « ouverture », suit la Serrure).
- **Marqueurs nouveaux** : `Marqueur_Eclat_1_C`, `_2_C`, `_3_C`, `_5_C` (suivent le couvercle) et `Marqueur_Eclat_4` (coin bas), `Marqueur_Lueur` (devant la face), `Marqueur_Jaillissement` (fond), `Marqueur_Pivot_Trefle_C`, `Marqueur_Pivot_Anse`.
- **Budget** : 8 768 triangles (budget 9 000). Atlas 1024 `Starter_Couleur/_Normale (OpenGL)/_Rugosite/_Metal.png`, Metal <= 0,22, 39 px/stud.
- **Effets** (`fiche.json`, bloc `effets`) : vert signature (72,214,104), crème (255,204,110) ; paillettes vertes et crème en attente, gerbe de petits trèfles et de confettis crème à l'ouverture.
- **Auto-critique (5 tours)** : trèfle qui se lisait comme une fleur (feuilles refaites en vrais cœurs, médaillon agrandi, fond ivoire) ; acier gris-lavande (métal baissé à 0,15, couleur peinte) ; dessus délavé (reflet et lumière baissés) ; pochoir sous le couvercle crénelé (plus de pixels, bord adouci). Comparée aux vitrines v3 des 4 autres : même studio, même échelle, Starter reste la plus simple, Noël la plus précieuse.
- **Dans le Blender du user** : la v3 texturée est dans la scène `CV2_Starter` (objets `CV2_Starter_V3_*`, textures lues dans ce dossier).
- **Aucun nouveau texte affiché.**

**À brancher par le pilote** : attribut `Suit = "Serrure"` sur `Neon_Serrure` ; les 5 pièces texturées (Corps, Couvercle, Serrure, Anim_Trefle_C, Anim_Anse) reçoivent la même SurfaceAppearance ; les marqueurs `_C` doivent suivre le couvercle.
**À vérifier en jeu** : le `Neon_Filet_C` (fin, 0,065 stud) dans la vitrine du lobby ; l'anse qui s'ouvre pendant que le cadenas s'envole ; l'aspect dans le ViewportFrame (rien de noir).
