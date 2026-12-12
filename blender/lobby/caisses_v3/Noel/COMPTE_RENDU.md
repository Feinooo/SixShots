# CHRISTMAS CRATE v3 (Noel) : compte rendu

- **Même base que la v2.** Même silhouette, même gabarit (4,88 x 4,67 x 3,94 studs), mêmes pièces, même charnière (A-B = 3,2, ouverture libre jusqu'à 180°).
- **Matières.** La laque rouge est plus vive, avec un dégradé et un reflet de vitrine peint. L'or fait plus « bijou » : bandes franches, dégradé orangé vers jaune sur les faces droites, filet de reflet. Les ombres cuites sont colorées (plus de gris), la neige est plus blanche et pailletée, la glace plus vive.
- **Détails précieux.** 8 émeraudes taillées, serties d'or, au cœur des flocons des panneaux. 12 perles d'or sur les pilastres. Une rangée de perles sur la marche dorée. Le houx et les grelots ont été replacés.
- **Lumière.** 2 néons en plus : `Neon_Socle` (liseré autour du socle) et `Neon_Coeur_C` (cœur du flocon, il tourne avec lui). `Neon_Fente` et `Neon_Interieur` sont gardés. Marqueurs ajoutés : `Marqueur_Eclat_1_C, 2_C, 3, 4, 5_C, 6`, `Marqueur_Lueur` et `Marqueur_Jaillissement`.
- **Vie.**
  - Le flocon (`Anim_Flocon_C` + `Neon_Coeur_C`, même pivot) tourne de 360° en 8 s. Le champ `"vitesse": 45` est fourni, le code actuel le lit déjà.
  - Les 2 grelots sont devenus des pièces à part (`Anim_Grelot_G_C` / `Anim_Grelot_D_C`). Ils dodelinent de ±12° en 2,4 s, décalés d'une demi-période.
  - Pendant les secousses : flocon 720° en 1,2 s, grelots ±26° en 0,28 s.
  - Vérifié : les grelots sont libres jusqu'à ±30° et le flocon ne touche rien.
- **Chiffres.** 10 642 triangles de pièces + 192 de marqueurs = 10 834 sur 11 000. Atlas 1024 à environ 69 px/stud, Metal 0,28 au plus.
- **Auto-critique (4 tours).** Corrigé : laque qui virait au mauve, gemmes néon plates (remplacées par des émeraudes peintes), grelots qui touchaient le houx, baies mal texturées. Les baies venaient d'une reprise de cuisson ; le script vérifie maintenant la géométrie avant de reprendre une cuisson. Sur la comparaison, la v3 est plus riche que la v2. À côté des 4 autres v3, Noël reste la plus précieuse.
- **À brancher par le pilote.**
  1. Ajouter le type `"oscillation"` dans `lireAnimations`. Aujourd'hui, seul `"rotation"` passe : Caisses.lua l.288, Monde.lua l.286, Ouverture.lua l.346. Calcul : `angle = a.angle * math.sin(2*math.pi*(t / a.duree + (a.phase or 0)))`, rotation autour de `axe_roblox` au pivot. Sans ce code, les grelots restent fixes, sans erreur.
  2. Pour les secousses et l'ouverture, lire `duree`.
  3. Optionnel : en attente, mettre les néons de Noël en `effets.couleur_neons_attente` (255,205,96) plutôt que `c.couleur:Lerp(BLANC,0.25)` (Caisses.lua l.367). Un néon rose se perd sur la laque rouge.
- **Textes nouveaux.** Aucun.
- **À vérifier en jeu.**
  - Dans le ViewportFrame : la laque ne doit pas être trop sombre, la neige doit rester blanche.
  - Le flocon et son cœur tournent ensemble.
  - Les grelots se balancent.
  - Les néons s'allument à l'ouverture.
