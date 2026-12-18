# COMPTE RENDU — agent OUVERTURE v2 (mission LOBBY v5, 2026-12-18)

Contrat : `docs/lobby_v5/CONTRAT_OUVERTURE_V2.md`. Détail pas à pas : `JOURNAL.md` (même dossier).
Rien n'a été commité, poussé ni sauvé. Studio est identique au dépôt pour les 5 fichiers (empreintes plus bas).

## Défauts corrigés, et comment

1. **Arme surexposée (GAIA blanche brûlée)**. La vraie cause : les halos du lobby (Lighting : Bloom, ArenaBloom posé
   par Lumiere.lua, SunRays, ArenaRayons) restaient allumés et s'ajoutaient à ceux de l'ouverture.
   - Ils sont maintenant éteints pendant l'ouverture et rallumés à la fermeture. Seul `Enabled` change : Lumiere.lua ne
     suit pas cette propriété, donc ses valeurs et celles du serveur ne bougent pas.
   - En plus, une fois l'objet présenté, l'éclairage passe en 0,6 s à un réglage « studio » plus doux (clé, projecteur
     du haut, contre-jour, bloom).
   - En OPEN ALL, les lumières, les lueurs et les néons sont plus doux, la médaille XP est plus sombre.
   - Résultat : GAIA, RGX, Requiem, Water Gun, Wyrmfire, HOLLYQUILL et les caisses de Noël montrent leurs vraies
     matières.
2. **Cadrage final**. La caméra calcule sa distance pour que l'objet tienne en entier dans une zone réservée, au-dessus
   des textes. Cela marche pour une arme, un bundle, des pièces, de l'XP ou une caisse gagnée.
   - Sur téléphone en paysage (écran de moins de 560 px de haut), l'objet passe à gauche et les textes à droite. Avant,
     le tampon « HIVER 2026 #7 / 100 » finissait sous les boutons.
3. **Bannières par-dessus l'ouverture**. Pendant l'ouverture, le HUD (LEVEL UP), la barre du passe, le bouton de
   glissade et les manettes tactiles sont cachés, puis rendus à la fin.
   - Le serveur (Economie) retient l'annonce de niveau pendant une ouverture, 45 s au plus. Il l'envoie à l'action
     « FinOuverture », que le client envoie à la fermeture.
   - L'annonce admin attend aussi la fin de l'ouverture.
4. **Bouton ADMIN F2** : caché pendant l'ouverture (attribut OuvertureCaisse).
5. **Autres défauts vus en rejouant** :
   - la colonne de lumière (cône) restait derrière les textes ;
   - la pastille arrivait avant le « poof » de la caisse (POOF 0,38 s + son) ;
   - le pilier de lumière restait figé à l'écran après le poof ;
   - la caisse gagnée touchait la pastille ;
   - en OPEN ALL, la rangée était brûlée en blanc ;
   - au récap, le bandeau de luck clignotait entre « LUCK x2 ACTIVE » et « CHANCE x2 ACTIVE » : il réécrivait l'anglais
     à chaque image par-dessus la traduction.

Rien n'a changé dans la règle d'honnêteté, les chances, le contenu des caisses, l'échelle des raretés ou la luck.

## Fichiers du dépôt modifiés (liste exacte)

| Fichier | Empreinte Studio = dépôt |
|---|---|
| `src/StarterPlayerScripts/ClientLobby/OuvertureScene.lua` | 745c0c3c |
| `src/StarterPlayerScripts/ClientLobby/Ouverture.lua` | 2262c961 |
| `src/StarterPlayerScripts/ClientLobby/OuvertureOutils.lua` | e390300e |
| `src/StarterPlayerScripts/ClientLobby/Admin.lua` | 92db283c |
| `src/ServerScriptService/Economie.lua` | da54e59f |

Plus `docs/lobby_v5/ouverture_v2/JOURNAL.md` et ce compte rendu.

- **Economie dans Studio** : avant mon installation, elle avait 2 lignes de moins que HEAD dans recompenseKill (la
  limite KILLS_PAYES_MAX, sans effet puisqu'elle vaut math.huge). C'est la version du dépôt qui est maintenant dans
  Studio.
- **Test dans Studio seulement** : `Ouverture.lua` écoute en plus `LobbyEvt {t="ouvertureLot", liste={...}}`, qui
  rejoue un OPEN ALL sans clic. C'est purement visuel, et ignoré hors de Studio.

## Packs envoyés (images, dans C:\Users\User\Documents\RobloxImports\packs_v5\)

| Pack | Image | Contenu |
|---|---|---|
| 00 | 80232759727186 | Traductions (étape 0) : 15 dictionnaires + ChargementLangue |
| 01 | 87767270599141 | OuvertureScene, Ouverture, Admin, Economie |
| 02 | 97885044277402 | OuvertureScene |
| 03 | 124293811542934 | OuvertureScene |
| 04 | 100797521792559 | OuvertureScene + Ouverture |
| 05 | 117589630887769 | OuvertureScene |
| 06 | 73488105711832 | OuvertureScene + Ouverture |
| 07 | 71272085501268 | Ouverture |
| 08 | 128589193168352 | OuvertureOutils |

Tous ont été installés « ok » par `ServerStorage.PiloteV5_Decodeur`, qui est gardé.

## Vérifications (Play, PC 16:9 et Galaxy A06 en paysage)

- **Caisses** : Starter, Outlaw, Bounty, Vault, Noël, Noël X2.
- **Raretés** : COMMUN, PEU COMMUN, RARE, ÉPIQUE, LÉGENDAIRE, MYTHIQUE, SAISON 1 (Wyrmfire), ÉDITION LIMITÉE HOLLYQUILL
  « HIVER 2026 #7 / 100 ».
- **Cas particuliers** : doublon (DOUBLON +150 PIÈCES), lot de pièces, lot d'XP, lot de caisse réel puis L'OUVRIR, qui
  ouvre la vraie caisse de prime (750 PIÈCES).
- **OPEN ALL x5 réel** avec luck x2 et chances barrées. « PALIER n DÉBLOQUÉ » et LEVEL UP arrivent après la fermeture :
  RE.Niveau est reçu 0,056 s après « FinOuverture ».
- **Effets et écrans restaurés** : les halos du lobby sont éteints pendant l'ouverture et rallumés après ; HUD, ADMIN et
  caméra sont rendus.
- **Bandeau de luck stable** : 323 images d'affilée en « CHANCE x2 ACTIVE ».
- **Console** : aucune erreur de script. On voit seulement les messages DataStore de Studio et « Infinite yield
  PlayerModule » de ClientJeu / Glisse, qui étaient déjà là.
- **Traductions** : Play en français OK (chargement, Sheriff de départ, boutique, podium, écran 3D, ouverture). Le
  chargement en ja et th est traduit.
- **Fin** : Play arrêté, simulateur remis sur « default », TestLocale absent.

Captures : `C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v5\ouverture_v2_*`.

- **Avant** : `AVANT_gaia_fin_pc.jpg`, `AVANT_noelx2_caisse_brulee_pc.jpg`, `AVANT_openall_rangee_brulee_pc.jpg`,
  `AVANT_lot_xp_medaille_pc.jpg`, `AVANT_tel_hollyquill_fin_a06.jpg`, `AVANT_openall_recap_bandeau_luck_anglais_pc.jpg`.
- **Après, PC** : `APRES_gaia_fin_pc.jpg`, `APRES_noelx2_caisse_pc.jpg`, `APRES_hollyquill_fin_pc.jpg`,
  `APRES_lot_xp_fin_pc.jpg`, `APRES_lot_caisse_prime_pc.jpg`, `APRES_openit_caisse_prime_pc.jpg`,
  `APRES_openit_750_pieces_pc.jpg`, `APRES_palier_apres_fermeture2_pc.jpg`, `APRES_luck_x2_chances_barrees_prime_pc.jpg`,
  `APRES_openall_rangee_prime_luck_pc.jpg`, `APRES_openall_recap_bandeau_chance_pc.jpg`, `APRES1_wyrmfire_fin_pc.jpg`,
  `APRES1_rgx_crimson_fin_pc.jpg`, `APRES1_astral_noelx2_fin_pc.jpg`.
- **Après, téléphone** : `APRES_tel_gaia_fin_a06.jpg`, `APRES_tel_hollyquill_fin_a06.jpg`,
  `APRES_tel_noelx2_caisse_a06.jpg`, `APRES_tel_doublon_valkyrie_a06.jpg`, `APRES_tel_openall_rangee_a06.jpg`,
  `APRES_tel_openall_recap_a06.jpg`, `APRES_tel_watergun_fin_a06.jpg`, `APRES1_tel_requiem_fin_a06.jpg`.
- **Vidéos** : `APRES_gaia_pc.mp4`, `APRES1_gaia_pack06_pc.mp4`, `APRES1_openall5_xp_palier_luck_pc.mp4`.

**Textes nouveaux affichés : aucun** (rien à traduire).

## Ce qui reste (hors de mon périmètre)

- **LEVEL UP sous les panneaux** : le gros LEVEL UP d'ArenaHUD (DisplayOrder 1) passe sous un panneau du lobby ouvert,
  par exemple CAISSES. C'était déjà le cas avant ; c'est dans ArenaJeu, fichier de la session Requiem.
- **Traductions** : « FIN DANS 18D 22H » garde le D anglais, et les nombres décimaux s'écrivent avec un point.
- **Récap d'OPEN ALL** : un doublon affiche « +25 PIÈCES » mais pas de pastille DOUBLON. C'était déjà comme ça.
- **Téléphone** : le bundle HOLLYQUILL est lisible mais un peu petit, deux armes partageant la moitié gauche.
- **À faire par le pilote** : commit, Ctrl+S et publication.
