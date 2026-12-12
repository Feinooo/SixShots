# LEGEND VAULT v3 : compte rendu (2026-12-12)

- **Même base que la v2.** Même silhouette, mêmes pièces, même charnière (A -> B, ouverture libre jusqu'à 180°). Taille 4,54 x 3,39 x 3,54 studs (v2 : 4,54 x 3,35 x 3,54). **8 666 triangles** (budget 9 000). Le FBX a été vérifié par réimport (28 objets).
- **Matières.** Laque orange en dégradé solaire, avec des ombres cuites colorées (jamais grises). Or peint façon bijou : reflet du ciel, horizon ambré, point d'éclat. Colonnes en laque rouge satinée avec un filet d'or, panneaux encadrés d'or, porte en émail indigo à rayons, socle à moulure, velours plus riche. Metal <= 0,3. La peinture ne dépend pas de la direction de la lumière : la caisse peut tourner sur son socle.
- **Détails nouveaux.**
  - Couronne-soleil d'or à 8 rayons (`Anim_Couronne_C`) autour de la gemme du couvercle.
  - 4 cabochons lumineux sur les colonnes (`Neon_Cabochons`).
  - Écusson émaillé à gemme sur le devant du couvercle (`Neon_Ecusson_C`).
- **Installer (pilote).**
  1. Remplacer le modèle par `Caisse_Vault.fbx`. Une SurfaceAppearance (les 4 textures) va sur Corps, Couvercle, Serrure, Anim_Cadran et **Anim_Couronne_C** (nouvelle pièce). Les 8 `Neon_*` restent sans texture.
  2. L'attribut `Animations` = la liste `animations` de `fiche.json`.
     - La couronne (rotation « attente », 30°/s, suit le couvercle) marche avec le code actuel.
     - `Anim_Cadran` a 2 entrées. L'oscillation en attente est un nouveau type, à coder. Le code doit cumuler les 2 entrées de la même pièce, sinon la dernière écrase la première.
  3. Effets (`effets`) : étincelles sur `Marqueur_Eclat_1_C` à `_6`, PointLight chaude sur `Marqueur_Lueur`, jaillissement depuis `Marqueur_Jaillissement`, paillettes d'or et braises en ambiance.
- **Rendus.**
  - Le sol blanc du studio ne se reflète plus dans la caisse : Roblox ne reflète que le ciel.
  - `comparaison_v2_v3.png` re-rend la v2 dans le même studio : la comparaison est équitable.
  - `vitrine_sombre.png` et `ouverte.png` montrent en 2D les étincelles et le jaillissement à coder.
- **Textes affichés nouveaux.** Aucun.
- **À vérifier en jeu.** La couronne tourne sans rien toucher, aussi pendant l'ouverture. L'or ne sort pas noir dans le ViewportFrame. Les néons des cabochons et de l'écusson prennent la couleur de la rareté. L'icône a été testée à 64 px.
