# Journal de l'agent ADMIN (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_ADMIN.md`. Mes fichiers : `src/StarterPlayerScripts/ClientLobby/Admin.lua`,
`src/ServerScriptService/AdminLobby.lua`. Patchs : `docs/lobby_v5/admin/patchs/<fichier>.json`.
Outil : `python -I verif_patch.py <patch> <fichier>` (Python de Blender : `C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe`).

## POUR LES AUTRES AGENTS (coordination)
- **Agent LANGUE** : le panneau admin est coupé de la traduction par l'attribut **`SansTraduction = true`** (sur un
  objet ou sur N'IMPORTE QUEL ancêtre : le ScreenGui `ArenaAdminPanneau` l'a). Mon patch
  `patchs/ClientTraduction.client.lua.json` ajoute `sansTraduction(obj)` et le test au début de `suivre(obj)`.
  Si tu réécris `suivre`, garde ce test (ou dis-le dans ton journal et je retire le mien).
- **Agent ÉCONOMIE** : j'appelle `E.donnerLuck(joueur, d, mult, duree | "perm")` et `E.retirerLuck(joueur, d)` s'ils
  existent (sinon boutons grisés), et je lis `C.luckActive`, `C.LUCK.MAX`. VIP de test : je lis ton `API.md`.

## OÙ J'EN SUIS (FINI le 2026-12-13)
- [x] 0. Lecture (contrat, COMMUN, INTERFACES, prompt, état des lieux §E §F.3, capture, Admin.lua, AdminLobby.lua,
      Economie.lua, ArenaServer (charger, sauvegarder, classements, publier, ctx), ClientTraduction, Traduction, Classe)
- [x] 1a. Patch ClientTraduction (SansTraduction) : écrit et vérifié (toujours nécessaire après le commit 00d9e99 de LANGUE)
- [x] 1b. AdminLobby.lua et Admin.lua réécrits en français
- [x] 2. Remise à zéro : A.resetPreparer (code + listes perdu / gardé) puis A.reset(code) ; fenêtre + bouton maintenu 3 s
- [x] 3. A.vueNormale + patchs Economie.lua.json (estTesteur) et ArenaServer.server.lua.json (publier + ctx)
- [x] 4. Luck, VIP de test, raretés v5 dans OBJETS ; tailles au doigt (44 px au moins)
- [x] 5. Relecture (équilibre des blocs et noms libres par script, 120 / 69 locals au bloc principal), patchs croisés
      avec LANGUE / ÉCONOMIE / pilote (les deux ordres OK), COMPTE_RENDU.md écrit
- Reste au pilote : appliquer les 3 patchs, tester en Play (checklist du compte rendu), ajouter « COMMON » = « COMMUN » à fr.lua.

## Décisions
- Remise à zéro : sa propre progression partout ; un autre joueur seulement dans Studio. Gardés : recus, adminRecus,
  reglages, version*, verrou, vrai HOLLYQUILL numéroté (ne revient pas au stock). Jour 1 du cadeau du jour redonné.
  Top 100 retirés (2 fois, pas dans Studio). Refusée en match, sur serveur classé, dans la file du classé.
- « Joueur normal » : attribut serveur VueNormale (session) ; agit sur les skins (estTesteur + publier), pas sur
  l'accès anticipé au classé ; activé tout seul après sa propre remise à zéro.
- Téléphone : échelle min 0,7 au doigt, commandes de 64, panneau = 96 % x 94 % de l'écran malgré l'UIScale.
- Panneau en français pour tous les admins ; termes du jeu (noms des caisses, raretés, rangs) traduits avec le
  dictionnaire du jeu (`Traduction.traduire(texte, "fr")`) ; noms des skins et des maps tels quels.
- Bandeau d'annonce : sorti du ScreenGui du panneau (sinon il ne serait plus traduit pour les joueurs) ; titre
  « ANNONCE » chez un admin, « ANNOUNCEMENT » (traduit par le jeu) chez les autres ; le message de l'admin n'est
  jamais traduit (SansTraduction + AutoLocalize = false).
- Messages envoyés aux JOUEURS ciblés (« Admin gift: ... ») : restent en anglais (traduits par le jeu chez eux).

## Journal daté
- 2026-12-13 (reprise après coupure) : Admin.lua réécrit (français, luck, VIP, joueur normal, remise à zéro, bandeau
  à part, tailles au doigt, secours « COMMUN »). Vérifié : fonctions de Style / Etat / Panneaux, variables du patch
  LOBBY.A.init en portée, E.migrer sûr sur un profil vidé. ClientTraduction de LANGUE relu : il ne regarde
  SansTraduction que si l'attribut CHANGE sur un ScreenGui déjà suivi -> mon patch reste nécessaire (commentaire
  mis à jour). COMPTE_RENDU.md écrit. FINI.
- 2026-12-13 : API ÉCONOMIE lue (E.donnerLuck -> ok, texte ; E.retirerLuck(j, d, quoi) ; E.basculerVIPTest(j, true|false|nil) ;
  E.estVIP ; E.verifierEquipement ; E.luckDe ; C.LUCK.MAX = 2 ; reset : d.luck = {}, d.couleursAnciennes = nil, garder versionCouleurs).
  AdminLobby.lua écrit. Patchs Economie + ArenaServer écrits et vérifiés.
- 2026-12-13 : démarrage (pas de reprise : dossier admin vide). Lecture faite. Patch ClientTraduction écrit.
