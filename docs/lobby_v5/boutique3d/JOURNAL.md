# Journal : agent BOUTIQUE 3D (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_BOUTIQUE3D.md`. Fichiers : `blender/lobby/v5_boutique/`, `docs/lobby_v5/boutique3d/`,
scène Blender `LV5_Boutique` (préfixe `LV5_Boutique_`), `src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua`.

## OÙ J'EN SUIS
- [x] 1. Lecture du contrat + COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt, état des lieux
- [x] 2. Lecture du code v4 (niche boutique, Zones, LobbyMonde, Monde, LobbyCommun, Etat)
- [x] 3. Conception (plan, emprise, hiérarchie) -> notée ci-dessous
- [x] 4. Script boutique.py (construction relançable direct + headless) : 10 MeshParts, 14 908 tri (après biseaux)
- [x] 5. Construction en direct dans LV5_Boutique (6 étapes) + .blend sauvé (libraries.write)
- [x] 6. Rendus headless + auto-critique (3 tours : face, trois_quarts, vedette, de_loin)
- [x] 7. Export FBX + boutique_donnees.json (14 884 tri, 10 MeshParts)  ; .blend resauvé depuis le direct (scène reconstruite en 3 appels < 1,4 s)
- [x] 8. Module LobbyBoutique3D.lua + patch Monde.json (outils.ouvrir)
- [x] 9. COMPTE_RENDU.md

## Journal daté
- 2026-12-13 : démarrage (pas de journal existant : départ à zéro).
- 2026-12-13 : PLAN.md du LOBBY 3D pas encore écrit -> je pars du pan v4 (cap 104, apothème 48, centre u = -1,341
  du pied du pan ; pan large de 24,8) ; tout est paramétré en haut de boutique.py (CAP, APOTHEME, U_DECALAGE).
- CONCEPTION (décidée, sans question) :
  - portail graphite 22 x 18 (angles hauts arrondis), liseré champagne + filet de lumière or (repère BOUTIQUE) autour de
    l'ouverture (18,8 x 13) ; enseigne = plaque graphite détachée auréolée d'or, texte « SHOP » écrit par le CODE
    (SurfaceGui, traduit : « BOUTIQUE » en français) sur le marqueur Enseigne_Boutique (on garde le nom v4) ;
  - niche voûtée (profondeur 7), fond en lattes de chêne, plafond ivoire + disque de lumière chaude, gorges lumineuses ;
  - écran 10 x 5,625 au fond (Marqueur_Boutique_Ecran) : le code fait défiler les vraies offres ;
  - vedette au centre : socle rond à anneau lumineux, l'objet flotte et tourne dans un anneau champagne
    (Anim_Boutique_Halo) ; présentoirs latéraux : meuble bas + piles de pièces d'or modélisées, 2 étagères de verre
    (G1/G2 = caisses, D1/D2 = revolvers, posés par le code) ;
  - garde-corps de verre sur socle de chêne : on ne rentre pas ; UNE collision = colonne du sol à z 20 devant tout.
  - Le mur du lobby doit avoir un trou pour la niche : u ±9,7, z 0..13,3, profondeur 7,2 (dans le JSON).
  - Enseigne_Boutique : le serveur (LobbyMonde) y dessinerait l'ancienne enseigne -> patch d'une ligne
    (DESSINE_PAR_CLIENT) + le module cache localement un SurfaceGui qui ne serait pas le sien.
- 2026-12-13 (matin) : rendus 1er tour : vedette trop petite, meuble ivoire fade, disque du plafond qui éblouit ->
  présentoirs plus profonds (2 au lieu de 1,5), meuble bas GRAPHITE (l'or des pièces ressort), plafond = couronne de
  lumière + cœur graphite (écho de l'anneau), socle plus bas (2,9), vedette 3,4, anneau r 2,45, écran remonté (9,4).
- 2026-12-13 : PLAN.md v2 du LOBBY 3D paru -> je m'y plie : emprise u -12,5..9,8 (repère du PLAN), w -7..6, z 0..15 ;
  ENSEIGNE « SHOP » = LOBBY 3D (z 15,4..18,4) : je retire ma plaque, son halo et le marqueur Enseigne_Boutique (plus
  de patch LobbyMonde) ; portail 22 x 15 (avant 18) ; niche profonde 6,8 (+ fond 0,2 = w -7,0) ; clé JSON « niche »
  au format du PLAN (u0 -11,04, u1 8,36, z 0..13,3, prof 7,0) ; lumière Sol vers Rond_Boutique (w 10,5).
- COLLISIONS refaites (règle du lobby fermé, PLAN §4) : 2 montants + linteau jusqu'à z 16 (1 stud au-dessus du visuel,
  hors d'atteinte : colonne permise), garde-corps (dessus 3,25), vitre invisible au-dessus du garde-corps jusqu'au
  linteau (dessus fermé) : on n'entre pas dans la niche.
- Attribut des marqueurs : « Stand » = Boutique (et pas « Piece » : Monde lit « Piece » sur un Marqueur_Pivot_* comme
  nom de pièce) ; le pivot du halo a Piece = Anim_Boutique_Halo.
- Rendus 2e/3e tours (avec l'enseigne et le rythme des murs du PLAN en provisoire) : bons ; de loin, le cadre or et
  l'écran se lisent depuis une apparition. Export final fait (12:01).
- 2026-12-13 (midi, reprise après coupure) : scène LV5_Boutique reconstruite en direct (3 appels courts, scène affichée
  jamais changée) + .blend resauvé ; module LobbyBoutique3D.lua écrit (écran des vraies offres, vedette, étagères,
  anneau en toupie, colonne de lumière, 5 émetteurs, reflet sur le verre, arrêt en match, reconstruction si les
  marqueurs arrivent tard) ; patch Monde.json (outils.ouvrir) ; COMPTE_RENDU.md écrit. FIN.
