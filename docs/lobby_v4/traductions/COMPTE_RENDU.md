# Compte rendu TRADUCTIONS - lobby v4 (2026-12-12)

## En bref
- **59 clés ajoutées** (38 lobby + 21 vitrine), **22 retirées**, **637 gardées** : **696 clés** par dictionnaire (avant : 659).
- Livré dans `docs/lobby_v4/traductions/livraison/` : `fr.lua` `es.lua` `pt.lua` `de.lua` `it.lua` `pl.lua` `tr.lua` `ru.lua` `id.lua` `vi.lua` `th.lua` `ja.lua` `ko.lua` `zh-cn.lua` `zh-tw.lua` + `textes_source.lua` (versions complètes, mêmes noms que les originaux).
- Pour installer (le pilote) : copier les 15 `<code>.lua` dans `src/ReplicatedStorage/Traductions/` et `textes_source.lua` dans `docs/traduction/`. Rien d'autre n'a changé (les lignes gardées sont identiques, vérifié par script). `en.lua` et les `bots = {...}` ne sont pas touchés.
- Aucun fichier d'origine modifié. Pas de Studio, pas de git, pas de Blender.

## Ajoutées (38 lobby + 21 vitrine), section « LOBBY v4 (2026-12-12) » à la fin de chaque fichier
- Portail PLAY fermé (8) : les 3 messages rapides (Hud/Zones), `PRESS PLAY TO JOIN!`, `CLOSED`, `PRESS PLAY!`, `GET READY!`, `OPENS WHEN A MATCH STARTS`.
- Menus (1) : `PREVIEW` (Boutique, Passe, Inventaire, et le titre de la Vitrine).
- Caisses / ouverture (12) : `VIEW`, `OPEN IT`, `Added to your coins!`, `Battle Pass XP!`, `Added to your crates!`, `TOP PRIZE`, `TOTAL`, `Battle Pass XP`, `A free crate to open`, `Tap a skin...`, `Click a skin...`, `Win it in the Battle Pass and Daily Rewards!`.
- Ménage (4) : les 3 accroches (`Coins, XP and crates`, `Chance of GAIA`, `Best Mythic odds`) + `Only won, never sold.` (panneau admin).
- TEST TOOLS du panneau admin (13) : titre, `DEBUG {1}  -  SLOW {2}`, 2 boutons, 2 boutons à ON/OFF, 5 lignes d'état, la longue note.
- Vitrine (21), voir plus bas.
- Chaque nouveau texte a son entrée dans `textes_source.lua` (`ou`, `max`, `note`).

## Vitrine (21 clés ajoutées, aucune retirée) - Vitrine.lua + Inventaire.lua balayés à l'identique
- Boutons d'aperçu : `PULL OUT` (FR : SORTIR), `INSPECT`, `SHOOT`, `RELOAD`, `STRIKE`, `IDLE`, `IDLE 2`, `FINISHER`, `FINISHER 5+`. Titre : `KILL STREAK`.
- Divers : `BACK`, `GET IT`, `PREVIEWS UNAVAILABLE`, `DRAG TO ROTATE  -  PINCH TO ZOOM`, `DRAG TO ROTATE  -  SCROLL TO ZOOM`, et les secours `Battle Pass` et `Crates` (Inventaire.lua:368/376 et Vitrine.lua:176/177).
- 4 messages d'erreur que la vitrine écrit en MAJUSCULES (`string.upper`) : `ERROR`, `NOT OWNED`, `SLOW DOWN`, `CONNECTION PROBLEM` (rares ; les versions en minuscules existaient déjà mais ne s'appliquent pas aux majuscules).
- Déjà traduits (rien à ajouter) : SHERIFF, KNIFE, EQUIP, EQUIPPED, LOCKED, OWNED, TESTER MODE, HOW TO GET:, PREVIEW (ajouté plus haut), Everyone has it, Christmas Crate, Starter Pack (Shop), Error. Dans Inventaire.lua : `OWNED` + « 5 / 14 » (nombres seuls : rien à traduire), `YOU HAVE {#1}` et `EQUIPPED: {1}` déjà couverts.
- **Collisions vérifiées** (clé existante avec un autre sens) : seul `DRAW` posait problème (= match nul) ; la vitrine écrit maintenant `PULL OUT`, la clé `DRAW` n'est pas touchée. Aucune autre : `STRIKE`, `IDLE`, `FINISHER`, `BACK`, `GET IT`, `INSPECT`, `SHOOT`, `RELOAD` n'existaient pas en MAJUSCULES (les touches « Shoot », « Reload », « Inspect » des réglages sont d'autres clés, même sens, dont j'ai repris les mots). `LOCKED`, `OWNED`, `EQUIP(PED)` ont bien le même sens que dans l'inventaire. Le générateur refuse d'ailleurs d'ajouter une clé qui existe déjà.
- Boutons d'aperçu : 150 px, `TextScaled` (le texte rétrécit tout seul) ; traductions courtes (1 à 2 mots). `FINISHER` est gardé tel quel (terme du jeu) dans les langues à alphabet latin.

## Retirées (22), chacune vérifiée par grep dans `src/` : plus aucune ligne de code ne les écrit
- 4 de l'ancien texte admin jaune (GOD MODE ON/OFF, F3-F5, F6-F8).
- 3 anciennes accroches (`A great first crate`, `Rare and Epic skins`, `Epic or better, every time`).
- 12 « couteau assorti / palier du passe / couteaux du passe » : `MATCHING KNIFE`, `SHERIFF + MATCHING KNIFE`, `+ MATCHING KNIFE`, `Its matching knife is in the KNIFE tab.`, 2 « Comes with the {1} Sheriff. Battle Pass tier {#2}... », `+ {#1} knives and {#2} coins!`, `Unlock {1}, {#2} knives and {#3} coins!`, et les 4 « Starter Crate ... or the Skin Shop » du contrat.
- **3 en plus de la liste du contrat** (choix à moi, même raison que les 4 « or the Skin Shop ») : `Starter Crate, Outlaw Crate`, `Starter Crate, Outlaw Crate, Bounty Crate`, `Starter Crate, Outlaw Crate, Bounty Crate, Legend Vault`. La STARTER ne contient plus aucun skin, donc elle n'apparaît plus dans « où l'avoir ». (Les listes sans Starter, « Outlaw Crate, Bounty Crate, Legend Vault » etc., restent.)
- Le modèle général `Comes with the {1} Sheriff. {2}` reste (il traduit toujours).

## Gardées malgré le doute
`ON` `OFF` `ACTIVE` `PAUSED` (encore dans Admin.lua), `DUMMY` `Dummy` `Shielded Dummy` (noms des mannequins), `Starter Crate`, `Starter Pack (Shop)` + `GO TO SHOP`, `KNIFE SKIN`, `SHERIFF + KNIFE BUNDLE`, `Chance of a Mythic`, `Only 100 HOLLYQUILL in the whole game`. J'ai seulement mis à jour le champ `ou` de quelques entrées de `textes_source.lua` (elles pointaient vers l'ancien texte admin d'ArenaJeu). Autres clés peut-être mortes (non retirées) : `cles_suspectes.txt`.

## À savoir
- **`PRESS PLAY TO START!`** (dans le contrat) : introuvable dans le code (le MONDE a mis `PRESS PLAY!` / `PRESS PLAY TO JOIN!` à la place). Je n'ai pas ajouté ce texte ; les deux vrais textes sont traduits.
- **Panneau admin (F2)** : seule la rubrique TEST TOOLS est traduite (demande du contrat). Les ~190 autres libellés du panneau restent en anglais exprès (réservé à l'admin). `Only won, never sold.` ne se traduit que seul dans son label ; collé à d'autres morceaux (caisse X2), il reste en anglais.
- **Textes longs** : certaines traductions (allemand, russe, thaï...) dépassent un peu l'anglais ; le jeu rétrécit le texte tout seul, je n'ai pas dépassé le `max` de chaque entrée. `VIEW` est dans des pastilles minuscules (44 à 52 px) : `ANSEHEN` (de) et `ОСМОТР` (ru) se rétréciront un peu. `PREVIEW` en espagnol (`VISTA PREVIA`, 12 car.) peut se rétrécir un peu dans le bouton de l'Inventaire (136 px).
- **PLAY** : traduit par le même mot que le bouton (JOUER, JUGAR, JOGAR, SPIELEN...), pour que le message colle au bouton.
- **Vitrine.lua** : traité (voir la section Vitrine). Pour un autre ajout : créer `outils/donnees_<nom>.py` (même forme que `donnees_v4.py` / `donnees_vitrine.py`) et relancer `python -I outils/generer.py` puis `python -I outils/verifier.py` : les 16 fichiers livrés sont refaits d'un coup.
- **LISEZMOI.md** de `docs/traduction/` : le nombre de clés (655) devient **696** (à faire par le pilote).
- Risque connu, sans gravité : quelques vieux endroits relisent un `.Text` pour le comparer (Classe.lua:307, 409, 602 ; Monde.lua:1200 à 1490). Seulement un peu de perf, pas un bug.

## Contrôles faits (outils/verifier.py, sortie 0)
- 16 fichiers : UTF-8 sans BOM, fins de ligne LF, accolades et guillemets équilibrés (pas de Luau sur la machine : j'ai écrit mon propre lecteur Lua), aucune clé en double.
- Les 15 dictionnaires ont exactement les mêmes clés (696) ; ajoutées / retirées identiques partout ; `textes_source.lua` = mêmes 696 clés.
- Les `{1}` `{#2}` de chaque traduction = ceux de la clé anglaise ; chaque nouveau texte est bien reconnu par le moteur (modèle fidèle à `Traduction.lua`) dans chaque langue ; aucune traduction ne dépasse son `max`.
- Balayage du code (ClientLobby/*, LobbyCommun, Economie, LobbyMonde, Arena*...) : tout autre texte affiché est déjà couvert (75 textes assemblés par le code testés aussi).

## Doutes
- Les traductions des 15 langues sont de ma main (pas de relecture par un locuteur natif) : surtout th, vi, tr, pl, ru.
- `Chance of GAIA` / `Best Mythic odds` : tournures libres, à vérifier si un joueur se plaint.
- Outils laissés dans `docs/lobby_v4/traductions/outils/` (generer.py, verifier.py, donnees_v4.py, + petits scripts de balayage).
