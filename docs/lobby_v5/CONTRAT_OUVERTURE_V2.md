# CONTRAT : agent OUVERTURE v2 (corrections de l'ouverture des caisses, mission LOBBY v5, reprise du 2026-12-18)

Tu es l'agent OUVERTURE v2 (Opus 5.5). Le 2026-12-13, un agent OUVERTURE a réécrit l'ouverture des caisses en vraie scène
3D (le user voulait « beaucoup plus stylé, plus de dopamine », l'ancienne était « trop basique »). Elle est installée dans
Studio (pack 07) et sa séquence marche (chute, 3 secousses, serrure qui prend la couleur, couvercle, OPEN ALL x5 +
récapitulatif, FERMER rend la main, aucune erreur). Mais le pilote a vu en Play des **défauts que personne n'a corrigés**
(la session a été coupée). Ta mission : **les corriger, finir l'ouverture au niveau « dont le user sera fier », et le
vérifier en Play.**

## À lire avant de commencer
- `C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_lobby_v5.md` §7 (ce que veut le user), §15 (décisions).
- `docs/lobby_v5/CONTRAT_OUVERTURE.md` (le contrat d'origine), `docs/lobby_v5/ouverture/COMPTE_RENDU.md` et `JOURNAL.md`
  (ce qui a été fait, comment tester avec la console, sons OV5_*).
- `C:\Users\User\Documents\SixShots_fichiers_prives\journal_mission_lobby_v5.md` : section « REPRISE DU 2026-12-18 » et
  le journal daté (outils du pilote : packs PNG + `ServerStorage.PiloteV5_Decodeur` pour installer un script dans Studio,
  coordonnées de `user_mouse_input`), et `docs/lobby_v5/installation/COMPTE_RENDU.md` (l'agent qui vient d'installer le
  lobby v5 avant toi).
- Captures des défauts : `SixShots_fichiers_prives/captures_lobby_v5/ouverture_v1_fin_LEGENDARY.jpg`,
  `ouverture_v1_planche_LEGENDARY.jpg`, `ouverture_v1_LEGENDARY.mp4`, `ouverture_v1_OPEN_ALL_5.mp4`.
- Outils de l'ancien pilote : `C:\Users\User\AppData\Local\Temp\claude\s\821122063646\scratchpad` (png_pack.py,
  decodeur_module.luau, luau_check.py...). Python : `C:\Users\User\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none\python.exe` (-I).

## Défauts à corriger (vus en Play, OUTLAW CRATE -> GAIA, LEGENDARY)
1. **L'arme révélée est surexposée** : GAIA n'est qu'une forme blanche brûlée (lumière / bloom / néon / couleur de rareté
   trop forts sur l'objet). L'arme doit se voir nette, avec ses vraies matières et couleurs, tout en brillant. Vérifie sur
   des armes très différentes : claires (GAIA), sombres (RGX Cyber et ses couleurs, Requiem s'il est là), métal, néons
   (Water Gun, Wyrmfire), les skins de base, et quelques-uns des 30 nouveaux skins Uncommon / Rare / Epic ajoutés le
   2026-12-16 (voir C.OBJETS dans LobbyCommun.lua), plus les lots (pièces, XP, caisse) et le couteau HOLLYQUILL.
2. **Cadrage final faux** : l'arme est coupée en haut à gauche et passe DERRIÈRE la carte du nom (LÉGENDAIRE / GAIA /
   NOUVEAU) ; la carte est posée sur le couvercle de la caisse au milieu de l'écran. À la fin, on doit voir l'arme ENTIÈRE,
   en grand, bien centrée, et le nom / la rareté / NOUVEAU (ou DOUBLON) lisibles sans rien cacher, avec les boutons en
   bas. Sur PC (16:9) et sur téléphone (simulateur Galaxy A06, paysage).
3. **La bannière LEVEL UP passe par-dessus OPEN ALL** : pendant une ouverture (simple ou multiple), aucune bannière du jeu
   (palier du passe, niveau, toast, annonce) ne doit recouvrir la scène ; elle peut attendre la fin.
4. **Le bouton rouge « ADMIN F2 » reste visible** par-dessus l'ouverture (capture) : il doit être caché pendant
   l'ouverture, comme pendant la vitrine.
5. Tout autre défaut que tu vois toi-même en rejouant chaque cas (moments vides, effets qui bavent, textes coupés,
   saccades, sons absents) : l'ouverture doit être spectaculaire et propre du début à la fin.

## Ce qui ne change pas
- La règle d'honnêteté (le jeu vise des enfants) : rien ne dit « mieux » avant la révélation, jamais de faux « presque
  gagné » ; ce qu'on voit est ce qu'on a gagné. On peut passer vite. Les chances et le tirage ne changent pas.
- Le contenu des caisses (décision du user : on n'y touche pas), l'échelle des raretés actuelle (COMMON, UNCOMMON, RARE,
  EPIC, LEGENDARY, MYTHIC + LIMITED « WINTER 2026 » + SEASON 1 : décision récente du user, garde-la).
- La luck (bandeau « LUCK xN ACTIVE », chances barrées) doit continuer de marcher.

## Vérification en Play (captures / vidéos dans `SixShots_fichiers_prives/captures_lobby_v5/`, préfixe `ouverture_v2_`)
- Chaque caisse (STARTER, OUTLAW, BOUNTY, VAULT, CHRISTMAS, CHRISTMAS X2) et chaque rareté (forcer le tirage avec les outils
  de test d'Economie / OPEN FREE du panneau admin), le HOLLYQUILL (écran spécial « WINTER 2026 #n / 100 »), un doublon, un
  lot de pièces, un lot de caisse (OPEN IT), OPEN ALL x5 avec une bannière de palier déclenchée pendant, une luck active.
- PC et téléphone. Avant / après côte à côte pour chaque défaut corrigé. Sortie de Studio sans erreur de script.

## Interdits
- **Ne committe pas, ne pousse pas** (le pilote le fait). Ne sauve pas et ne publie pas la place.
- Session « Requiem » (pas à toi) : modifs non commitées dans AnimsSkins, LobbyCommun, ArenaServer, ArenaJeu, Vitrine,
  Finishers + AnimsRequiem / FinisherRequiem / SheriffMesh_Requiem / RequiemCloche dans Studio : n'y touche pas.
- Ne touche pas au gameplay des matchs, au lobby 3D, aux traductions (si tu ajoutes un texte affiché, liste-le dans ton
  compte rendu : le pilote le fera traduire). Sons : seulement faits maison ou sous licence du Creator Store. Pas d'emoji.
- Tu es **seul sur Studio** pendant ta mission. Chaque fichier corrigé : dans Studio ET dans le dépôt, identiques.

## Livraison
- `docs/lobby_v5/ouverture_v2/JOURNAL.md` à jour après chaque étape ; à la fin `COMPTE_RENDU.md` (court) : défauts
  corrigés et comment, fichiers du dépôt modifiés (liste exacte), captures clés (chemins complets), textes nouveaux,
  problèmes restants.

## AJOUT du pilote (2026-12-18, après l'agent INSTALLATION)
- **Studio a changé d'id** : `60dfdb04-c119-4ccb-a3d0-f454c5d2d957` (même place 74278297522896). Le lobby v5 est installé
  (voir `docs/lobby_v5/installation/COMPTE_RENDU.md` : packs PNG utilisés, `RobloxImports/packs_v5/`, décodeur).
- **ÉTAPE 0, avant l'ouverture** : installe dans Studio les traductions du commit a3f5efc (les 15 dictionnaires
  `src/ReplicatedStorage/Traductions/*.lua` -> ReplicatedStorage.Traductions.<code>, et
  `src/ReplicatedFirst/ChargementLangue.client.lua` -> ReplicatedFirst.ChargementLangue), par pack comme l'agent
  INSTALLATION. Vérifie les empreintes, puis en Play (français) : boutique (FEATURED, LUCK, COLORS, VIP), podium
  (« LAST MATCH », « PLAY A MATCH TO BE HERE »), écran 3D de la boutique, choix du Sheriff de départ, écran de chargement
  (TestLocale = fr, ja, th) : plus d'anglais là où une traduction existe. Captures `traductions_*`. Note ce qui reste en
  anglais dans ton compte rendu (ne traduis pas toi-même).
- Garde `ServerStorage.PiloteV5_Decodeur` (le pilote le supprimera à la fin).
