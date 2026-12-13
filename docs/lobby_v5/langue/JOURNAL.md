# Journal de l'agent LANGUE (LOBBY v5)

## OU J'EN SUIS
- [x] 0. Lecture : contrat, COMMUN, prompt §10, etat des lieux §B, docs/traduction/*, ClientTraduction, Traduction.lua, ArenaMenu (REG, fusionner, publierReglages, choix), ArenaServer (Reglages, ReglagesSauves), docs Roblox (AutoLocalize, LocaleId).
- [x] 1. Audit statique des 16 dictionnaires : 692 cles chacun = les 692 uniques de textes_source.lua (rien de manquant, rien en trop, aucune valeur vide).
- [x] 2. Versions finales ecrites et patchs generes par diff (patchs/Traduction.lua.json, ClientTraduction.client.lua.json, ArenaMenu.client.lua.json, LISEZMOI.md.json) ; nouveau script ChargementLangue.client.lua (ReplicatedFirst, facultatif) ; tests_langue.lua.
- [x] 3. Verification : chaque patch applique a blanc sur le depot = mes versions (octet pour octet) ; ClientTraduction : patch ADMIN puis le mien, ou l'inverse = meme resultat ; equilibre des blocs Luau verifie par script ; 41 locales verifiees (copie Python de depuisLocale).
- [x] 4. COMPTE_RENDU.md ecrit. FINI. Reste au pilote : appliquer les patchs (Studio + depot), creer ReplicatedFirst.ChargementLangue, tester en Play (tests_langue.lua), publier.

## Decisions
- Source UNIQUE de la langue du compte : `Traduction.localeDuCompte(joueur)` = (Studio seulement : attribut TestLocale sur le joueur ou sur ReplicatedStorage) > Player.LocaleId > LocalizationService.RobloxLocaleId > "en-us". Meme fonction pour ClientTraduction, le menu (AUTO (...)) ; l'ecran de chargement en a une copie (il demarre avant ReplicatedStorage).
- AUTO jamais ecrase par une valeur par defaut : ArenaMenu publie un NOUVEL attribut `LangueReglage` seulement quand les reglages sauves sont connus (ReglagesSauves est une chaine, meme vide). ClientTraduction ne lit plus ReglagesActifs (sauf repli si rien n'est publie apres 4 s).
- « Choisi par le joueur » = REG.langue ~= "auto" (le seul ecrivain est le selecteur < > des reglages). Format des sauvegardes inchange.
- Dictionnaire en retard : Traduction.lua ne bloque plus 10 s a la lecture et ne garde plus « absent » pour la session (reessai toutes les 0,5 s) ; veille dans ClientTraduction.
- AutoLocalize = false sur TOUT texte suivi et sur chaque ScreenGui (un joueur qui a « Traductions automatiques » dans son compte recoit sinon la traduction machine de Roblox, melangee a la notre).
- Panneau admin : je garde le test `sansTraduction` du patch ADMIN (2 premieres lignes de `suivre` intactes, ordre d'application libre) et j'ajoute seulement le cas « attribut pose apres coup sur un ScreenGui ».
- Ecran de chargement (ReplicatedFirst) facultatif : couvre jusqu'a `LangueOk` (pose par ClientTraduction) ou 10 s max.
- Non fait (hors perimetre, note dans le compte rendu) : message `Kick` du classe (serveur, rare), ArenaJeu `largeurTexte` (mesure sur l'anglais, voir docs/traduction/risques.md).

## Journal date
### 2026-12-13
- Demarrage, lecture, audit des dictionnaires, ecriture des versions finales, patchs, verification, compte rendu. Python de Blender utilise pour les verifications (pip refuse) ; scripts dans le scratchpad (genpatch.py, verif.py, balance.py, locales.py).
