# CONTRAT — TRADUCTIONS du lobby v4 (vague 3)

Lis d'abord `docs/lobby_v4/COMMUN.md` (règles communes) et `docs/traduction/LISEZMOI.md` (comment marche la traduction).

## Ce que tu fais

Le jeu est écrit en anglais ; `ReplicatedStorage.Traduction` remplace à l'écran chaque texte anglais connu par sa
traduction (clé = texte anglais EXACT). Le lobby v4 a ajouté des textes qui ne sont encore dans aucun dictionnaire,
et en a rendu d'autres inutiles. Tu mets à jour :

- `docs/traduction/textes_source.lua` (liste source : `{ t, ou, max, note }`) ;
- les 15 dictionnaires `src/ReplicatedStorage/Traductions/<code>.lua` (table `textes`) : fr, es, pt, de, it, pl, tr,
  ru, id, vi, th, ja, ko, zh-cn, zh-tw. (`en.lua` n'a pas de `textes` : n'y touche pas.)

**Tu ne modifies PAS ces fichiers en place.** Tu écris leurs NOUVELLES VERSIONS COMPLÈTES dans
`docs/lobby_v4/traductions/livraison/` (même nom de fichier : `textes_source.lua`, `fr.lua`, `es.lua`...), plus un
`docs/lobby_v4/traductions/COMPTE_RENDU.md` court. Le pilote compare et installe. Aucun autre fichier touché.

## 1. Textes à AJOUTER (anglais exact : vérifie CHAQUE texte dans le code par grep, recopie-le à l'octet près)

Pilote (portail, panneau admin) — `src/StarterPlayerScripts/ClientLobby/Hud.lua`, `Zones.lua`, `Admin.lua`,
`src/ServerScriptService/LobbyMonde.lua` :
- « The portal opens when a match starts. Press PLAY! »
- « Vote for the map! The portal opens when the match starts. »
- « You're in! The portal opens when the match starts. »
- « PRESS PLAY TO JOIN! », « PRESS PLAY TO START! »
- les textes de la rubrique TEST TOOLS du panneau admin (`Admin.lua` : cherche « TEST TOOLS » et prends chaque libellé
  de bouton / sous-titre de la rubrique : DUMMY, SHIELDED DUMMY, REMOVE DUMMIES, BULLET DEBUG, SLOW BULLETS, etc.).

MENUS : « PREVIEW » (FR : APERÇU).

OUVERTURE (`Caisses.lua`, `Ouverture.lua`) : « VIEW », « OPEN IT », « Added to your coins! », « Battle Pass XP! »,
« Added to your crates! », « TOP PRIZE », « TOTAL », « Battle Pass XP », « A free crate to open »,
« Tap a skin to see it up close. », « Click a skin to see it up close. »,
« Win it in the Battle Pass and Daily Rewards! ».

MONDE (`Zones.lua`, `Monde.lua`) : « CLOSED », « PRESS PLAY! », « GET READY! », « OPENS WHEN A MATCH STARTS ».

MÉNAGE (`src/ReplicatedStorage/LobbyCommun.lua`) : « Coins, XP and crates », « Chance of GAIA », « Best Mythic odds »,
« Only won, never sold. ».

**Et un balayage** : cherche dans `src/StarterPlayerScripts/ClientLobby/*.lua`, `src/ReplicatedStorage/LobbyCommun.lua`,
`src/ServerScriptService/Economie.lua`, `src/ServerScriptService/LobbyMonde.lua` les textes affichés en anglais
(`Text = "..."`, `toast(...)`, `msg = "..."`, chaînes passées à des fonctions d'affichage, `string.format` de libellés)
qui ne sont dans AUCUN dictionnaire (compare avec `fr.lua`). Ajoute ceux qui s'affichent vraiment ; liste dans le
compte rendu ceux que tu as écartés (noms de skins, ids, textes de debug) et pourquoi. Un texte construit avec des
nombres -> modèle `{1}` / `{#1}` (voir LISEZMOI) qui couvre TOUT le label.

Un module `Vitrine.lua` (vitrine des armes) est encore en cours d'écriture par un autre agent : **ne le traite pas** ;
le pilote t'enverra ses textes par message plus tard (ajoute-les alors dans ta livraison).

## 2. Textes à RETIRER (plus affichés nulle part : vérifie par grep dans `src/` avant de retirer ; s'il reste un usage,
garde la clé et dis-le)

- « ADMIN - GOD MODE ON », « ADMIN - GOD MODE OFF » (attention : peut-être encore l'état du bouton GOD MODE du panneau
  admin -> grep), « F3 DUMMY  -  SHIFT+F3 SHIELDED DUMMY  -  F4 REMOVE DUMMIES  -  F5 BOTS {1} »,
  « F6 BULLET DEBUG {1}  -  F8 SLOW BULLETS {2} ».
- Liste du ménage (`docs/lobby_v4/menage/RELEVE.md` §8) : « A great first crate », « Rare and Epic skins »,
  « Epic or better, every time », « Comes with the {1} Sheriff. Battle Pass tier {#2} » et sa variante « (Premium) »,
  « MATCHING KNIFE », « SHERIFF + MATCHING KNIFE », « Its matching knife is in the KNIFE tab. », « + MATCHING KNIFE »,
  « + {#1} knives and {#2} coins! », « Unlock {1}, {#2} knives and {#3} coins! », « Starter Crate or the Skin Shop »
  et les listes « Starter Crate, Outlaw Crate... or the Skin Shop ».
- Une clé qui sert encore (même rarement) RESTE. Dans le doute : garde.

## 3. Règles de traduction

- Jeu pour enfants, ton simple et joyeux, phrases courtes. Même vocabulaire que les clés déjà traduites de la même
  langue (PLAY, crate, coins, Battle Pass, tier...) : relis les entrées voisines avant d'écrire.
- Respecte `max` (longueur conseillée) ; boutons courts (VIEW, OPEN IT, CLOSED, PREVIEW : 1-2 mots).
- Ne traduis jamais : noms de skins (GAIA, HOLLYQUILL, RGX...), noms de caisses propres s'ils sont déjà gardés en
  anglais dans la langue (regarde comment « OUTLAW CRATE » etc. sont traités), touches (F2...), nom du jeu.
- `{1}`, `{#1}` : garde exactement les mêmes marqueurs.
- Aucune emoji. Encodage UTF-8, même style de fichier (tabulations, `["clé"] = "valeur",`), même ordre de sections :
  ajoute une section commentée « LOBBY v4 (2026-12-12) » à la fin de la table `textes`.
- Dans `textes_source.lua` : une entrée par nouveau texte avec `ou` (fichier:ligne + où on le voit), `max`, `note`.

## 4. Contrôle avant de rendre

- Chaque fichier de `livraison/` se charge : `luau` n'est peut-être pas installé ; au minimum, vérifie avec Python que
  les accolades / guillemets sont équilibrés et qu'aucune clé n'est en double dans une même table (script fourni à
  écrire par toi dans ton dossier).
- Les 15 dictionnaires ont EXACTEMENT les mêmes clés ajoutées / retirées.
- Compte rendu : nombre de clés ajoutées / retirées / gardées (et pourquoi), textes écartés du balayage, doutes.

Modèle : Sonnet 5.5, effort xhigh. Tu ne touches ni à Studio, ni à git, ni à Blender.
