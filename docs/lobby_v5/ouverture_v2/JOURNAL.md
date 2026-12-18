# JOURNAL — agent OUVERTURE v2 (mission LOBBY v5, reprise du 2026-12-18)

Contrat : `docs/lobby_v5/CONTRAT_OUVERTURE_V2.md`. Si je suis coupé : relire ce journal, « OÙ J'EN SUIS » dit l'étape suivante.
Studio : id 60dfdb04-c119-4ccb-a3d0-f454c5d2d957 (place 74278297522896). Scratchpad : C:\Users\User\AppData\Local\Temp\claude\s\799915764391\scratchpad
Python : C:\Users\User\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none\python.exe (-I).
Packs : C:\Users\User\Documents\RobloxImports\packs_v5\pack_ouv2_*.png ; installés par require(ServerStorage.PiloteV5_Decodeur)(id, cibles, true).

## OÙ J'EN SUIS

| Étape | État |
|---|---|
| 0. Traductions a3f5efc dans Studio (15 dicos + ChargementLangue) | FAIT (pack 80232759727186, 16/16 empreintes = dépôt) |
| 0b. Vérif Play traductions (boutique, podium, écran 3D, Sheriff de départ, chargement fr/ja/th) | FAIT (captures traductions_*) |
| 1. Lecture du code de l'ouverture + reproduction | FAIT (captures ouverture_v2_AVANT_gaia_*) |
| 2. Défaut 1 : objet surexposé | FAIT (packs 01-03 + 07 : la vraie cause = halos du lobby en plus de ceux de l'ouverture) |
| 3. Défaut 2 : cadrage final | FAIT PC + téléphone (packs 01-02, 04, 06 : téléphone = objet à gauche, textes à droite) |
| 4. Défaut 3 : bannières par-dessus | FAIT (pack 01 ; LEVEL UP / PALIER après la fermeture, vérifié PC) |
| 5. Défaut 4 : bouton ADMIN F2 | FAIT (pack 01, vérifié en Play) |
| 6. Autres défauts vus en rejouant | FAIT (pilier figé, manettes tactiles, bandeau luck qui clignotait, cône, poof) |
| 7. Vérif Play complète PC + téléphone | FAIT (console sans erreur de script ; Studio = dépôt pour les 5 fichiers) |
| 8. COMPTE_RENDU.md | FAIT |

## Journal daté

### 2026-12-18
- Démarrage. Lu : contrat v2, contrat v1, COMPTE_RENDU / JOURNAL de l'agent OUVERTURE, journal du pilote (REPRISE),
  COMPTE_RENDU / JOURNAL de l'INSTALLATION, prompt §7/§15, captures ouverture_v1_*.
- git : HEAD = 570be35 (installation du lobby commitée par le pilote). Modifs non commitées = session Requiem (pas à moi).
- Studio == dépôt pour Traductions/en.lua ; les 15 autres dictionnaires et ChargementLangue diffèrent (Studio = avant
  a3f5efc). Écart Studio/ancien dépôt de ChargementLangue = correction portugaise (CARREGANDO) + 1 ligne vide finale :
  la correction est dans a3f5efc -> on peut installer la version du dépôt sans rien perdre.
- ÉTAPE 0 : pack C:\Users\User\Documents\RobloxImports\packs_v5\pack_ouv2_00_traductions.png = image 80232759727186
  (op 2fdd4678-2c2a-4095-9120-7db7446db0ea). Installé en Edit par PiloteV5_Decodeur : 15 dictionnaires + ChargementLangue,
  empreintes Studio APRÈS = dépôt (de 853225b7 ... ChargementLangue a1eb595b). en.lua déjà identique.
- Play 1 (ReplicatedStorage.TestLocale = "fr" posé en Edit, À RETIRER à la fin) : chargement FR, choix du Sheriff de
  départ (cartes, COMMUN, ÉQUIPER SERVICE), boutique À LA UNE / CHANCE / VIP / COULEURS, podium (CHAMPIONS / JOUE UN
  MATCH POUR ÊTRE ICI), écran 3D de la boutique (NOUVEAU ! RGX Cobalt / Prends d'abord RGX Cyber / Passe Premium),
  tableaux du lobby : tout en français. Chargement ja et th (clone du LocalScript dans PlayerGui + TestLocale du
  joueur) : traduits. « DERNIER MATCH » : clé présente dans fr/ja (podium de match pas déclenché : finMatch appelé
  depuis l'outil ne publie pas, module séparé). Restent en anglais/format anglais : « FIN DANS 18D 22H » (D au lieu
  de J), nombres « 38.6% » / « 1.5X » (point décimal). Captures traductions_*.jpg.

- Reproduction (ouverture jouée par `LobbyEvt:FireClient(p, {t="ouverture", res={caisse="Outlaw", id="Gaia", rarete="LEGENDARY", doublon=false}})`
  depuis le Server ; ATTENTION : délier ma caméra de test `VueForcee` avant, elle écrasait la caméra de l'ouverture) :
  captures ouverture_v2_AVANT_gaia_saut_pc.jpg / ouverture_v2_AVANT_gaia_fin_pc.jpg. Mesures à l'image finale : caméra
  (0, 8.84, 11.6) rel. ORIGINE, arme centre (0, 7.32, 0.39) taille 5.3 x 3.81 ; lumières : contre 2.70 (R16, 5 studs
  derrière), douche 2.6, clé 2.2, lueur de la caisse 2.44 (R12, sous l'arme), bloom caméra I 0.75 T 0.95.
- Causes : (1) lumières + bloom caméra (seuil 0.95) brûlent les matières claires (GAIA = blanc + SurfaceAppearance) ;
  (2) caméra « presente » cadrée sur l'arme avec la caisse ouverte (couvercle) juste dessous -> le bloc de textes
  (fixé à 0.585) tombe sur le couvercle ; (4) ScreenGui ArenaAdminBouton jamais caché pendant l'ouverture ;
  (3) LEVEL UP = ArenaJeu (fichier Requiem, interdit) sur RE.Niveau envoyé par Economie.donnerXp dès l'ouverture.
- Essais EN DIRECT (RenderStep « Essai » qui force les valeurs) : sans bloom caméra et lumières douces, GAIA montre
  ses vraies matières (blanc, veines rouges, crosse noire). Réglage retenu en présentation : clé 0.5 visée sur l'objet,
  douche 0.25, contre-jour 0.7 derrière-haut de l'objet, bloom caméra 0.05 (+ flash bref), caisse qui disparaît en
  étincelles 0.55 s après le saut (lueur coupée). Cadrage : objet tenu dans la zone 0.10..0.565 de la hauteur et
  +-0.33 de la largeur, caméra inclinée pour que l'objet soit au centre de cette zone ; textes à 0.595.
- Plan défaut 3 : serveur (Economie, pas Requiem) retient RE.Niveau pendant une ouverture (A.Ouvrir/A.OuvrirLot ->
  retenue ; nouvelle action FinOuverture envoyée par le client à la fermeture ; sécurité 45 s) + ArenaHUD / BarrePasse
  / Glisse cachés pendant l'ouverture ; annonce admin différée (Ouverture.differer). Défaut 4 : Admin.lua cache le
  bouton quand OuvertureCaisse = true.
- Fichiers modifiés (dépôt) : src/StarterPlayerScripts/ClientLobby/OuvertureScene.lua, Ouverture.lua, Admin.lua,
  src/ServerScriptService/Economie.lua. Studio AVANT = HEAD pour les 3 clients ; Economie de Studio différait de HEAD
  (2 lignes de recompenseKill : commentaire + ligne `if f.kills > C.ECO.KILLS_PAYES_MAX then return 0 end` absente ;
  sans effet puisque KILLS_PAYES_MAX = math.huge dans le dépôt) -> c'est la version du dépôt (+ mes ajouts) installée.
- PACK 01 = image 87767270599141 (pack_ouv2_01_ouverture.png) : OuvertureScene b178382a, Ouverture 6d91c653,
  Admin 92db283c, Economie da54e59f -> installés ok.
- Play 2 (PC) : GAIA fin = arme entière en haut, matières lisibles, caisse partie, textes nets, ADMIN F2 caché
  (ouverture_v2_APRES1_gaia_fin_pc.jpg + vidéo ouverture_v2_APRES_gaia_pc.mp4) ; RGX Cyber (sombre) lisible ;
  HOLLYQUILL bundle + tampon HIVER 2026 #7 / 100 ; lot pièces ; lot caisse (Coffre légendaire). Défauts vus : colonne du
  cône du projecteur derrière les textes ; caisse vide encore là quand la pastille de rareté arrive ; caisse gagnée
  trop grande (touche la pastille).
- PACK 02 = image 97885044277402 (pack_ouv2_02_scene.png) : OuvertureScene 2a548c1f (cône coupé au « poof », POOF
  0.38 s, marge du cadrage pour une caisse gagnée) -> installé ok.
- Play 3 (PC) : OPEN ALL x5 réel (menu CAISSES, luck x2 active, lot XP forcé) -> rangée BRÛLÉE pendant les sauts
  (ouverture_v2_AVANT_openall_rangee_brulee_pc.jpg), récap propre (ouverture_v2_APRES1_openall_recap_luck_pc.jpg),
  HUD + ADMIN cachés pendant ; LEVEL UP retenu : RE.Niveau reçu 0,056 s APRÈS la fermeture (mesuré par attributs),
  bandeau PALIER n DÉBLOQUÉ après la fermeture (ouverture_v2_APRES_palier_apres_fermeture_pc.jpg). Constat hors
  périmètre : le gros LEVEL UP d'ArenaHUD (DisplayOrder 1) passe SOUS un panneau du lobby ouvert (ArenaJeu = Requiem).
  Vidéo : ouverture_v2_APRES1_openall5_xp_palier_luck_pc.mp4.
- PACK 03 = image 124293811542934 : OuvertureScene 88303cf2 (OPEN ALL : clé 1.2, projecteur 0.9, lueurs x0.5, bloom
  0.15/1.05 ; néons assombris (COMMON gris clair brûlait en blanc) ; médaille XP plus sombre et plus petite).
- Play 4 (Galaxy A06 paysage, 800x360) : objet petit, textes trop bas : tampon LIMITED sous les boutons ; manettes
  tactiles (TouchGui) visibles par-dessus (captures ouverture_v2_AVANT_tel_*_a06.jpg). NB clics en simulation :
  coordonnées en pixels de l'appareil = coordonnées GUI x (800/705, 360/338) ; sinon cliquer par instance_path.
- PACK 04 = image 100797521792559 : OuvertureScene 71719c52 + Ouverture 97540ae0 : petit écran en paysage (< 560 px
  de haut) = objet à GAUCHE (zone 0.13..0.80), textes à DROITE ; TouchGui caché pendant l'ouverture.
- PACK 05 = image 117589630887769 : OuvertureScene 04300c77 (pilier de lumière qui restait FIGÉ après le « poof » :
  il s'efface maintenant même caisse partie). PACK 06 = image 73488105711832 : OuvertureScene 745c0c3c (téléphone :
  la caméra glisse de côté au lieu de tourner -> horizon droit) + Ouverture 6eb0a7df (événement de TEST « ouvertureLot »,
  Studio seulement : `LobbyEvt:FireClient(p, {t="ouvertureLot", liste={res1..res5}})` rejoue un OPEN ALL sans clic).
- Play 5/6 (Galaxy A06) : GAIA, HOLLYQUILL (tampon + « Seulement 100 » lisibles à droite), Requiem (sombre), doublon
  Valkyrie (DOUBLON +150 PIÈCES), OPEN ALL 5 (rangée non brûlée, récap), Water Gun : OK, manettes tactiles cachées.
  Captures ouverture_v2_APRES*_tel_*_a06.jpg.
- Play 7 (PC, pack 06) : GAIA, Wyrmfire (SAISON 1), RGX Crimson, Astral (caisse Noël X2), OPEN ALL x5 Starter (rangée
  plus brûlée, récap) : propres. MAIS la caisse de Noël X2 pendant la tension = haut tout blanc
  (ouverture_v2_AVANT_noelx2_caisse_brulee_pc.jpg). Essais en direct : point de lumière /3, néons /2, projecteur 1.0, seuil
  du bloom de l'ouverture 1.12 : AUCUN effet. Lighting contient Bloom (I 1, seuil 2) + ArenaBloom (0.47 / 1.27, posé par
  Lumiere.lua pour le lobby v5) + SunRays + ArenaRayons, toujours allumés pendant l'ouverture : en les éteignant, la caisse
  redevient nette (ouverture_v2_ESSAI_noelx2_sans_halos_lobby_pc.jpg). = vraie cause du blanc brûlé.
- PACK 07 = image 71272085501268 : Ouverture 2262c961 : Scn.prendre éteint (Enabled = false) les BloomEffect / SunRaysEffect
  de Lighting qui étaient allumés, Scn.rendre les rallume. Lumiere.lua ne suit pas « Enabled » (vérifié) : ses valeurs et
  celles du serveur restent intactes. Vérifié : éteints pendant, rallumés après (Bloom/ArenaBloom/SunRays/ArenaRayons = true).
- Play 8 (PC, pack 07) : Noël X2 net, GAIA (veines rouges visibles), HOLLYQUILL (tampon HIVER 2026 #7 / 100), lot +750 XP
  (médaille nette), « PALIER 4 DÉBLOQUÉ » APRÈS la fermeture, lot CAISSE DE PRIME réel -> L'OUVRIR -> caisse de prime ->
  750 PIÈCES (vraie chaîne), OPEN ALL x5 Prime avec luck x2 (chances barrées). Défaut vu : au récap, le bandeau disait
  « LUCK x2 ACTIVE » (anglais) alors que la rangée disait « CHANCE x2 ACTIVE » : B.maj comparait à .Text (traduit) et
  réécrivait l'anglais à chaque image -> clignotement des deux langues.
- PACK 08 = image 128589193168352 : OuvertureOutils e390300e (Studio était = HEAD 2a78cce4 avant) : B.maj compare au dernier
  texte écrit. Vérifié : 323 images d'affilée pendant un OPEN ALL x5 = « CHANCE x2 ACTIVE » à chaque fois.
- Fin : console sans erreur de script (seulement DataStore Studio + « Infinite yield PlayerModule » de ClientJeu / Glisse,
  déjà là). Play arrêté, simulateur = default, TestLocale absent, PiloteV5_Decodeur gardé, place NON sauvée.
  Empreintes Studio = dépôt : OuvertureOutils e390300e, OuvertureScene 745c0c3c, Ouverture 2262c961, Admin 92db283c,
  Economie da54e59f.
- Play 9 (Galaxy A06, packs 07 + 08) : caisse Noël X2 nette, GAIA, HOLLYQUILL côte à côte : OK, aucune erreur de script.
  Captures ouverture_v2_APRES_tel_noelx2_caisse_a06.jpg / APRES_tel_gaia_fin_a06.jpg / APRES_tel_hollyquill_fin_a06.jpg.
  Simulateur remis sur default. COMPTE_RENDU.md écrit. MISSION FINIE (rien commité, place non sauvée).
