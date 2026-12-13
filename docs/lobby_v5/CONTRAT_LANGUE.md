# Contrat : agent LANGUE (le jeu dans la langue du joueur dès l'entrée) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, le prompt §10, l'état des lieux **§B** (tout : comment la langue est choisie,
quand elle s'applique, les 7 raisons pour lesquelles un joueur peut voir de l'anglais, la traduction automatique de
Roblox), `docs/traduction/LISEZMOI.md`, `docs/traduction/risques.md`. Fichiers : `src/StarterPlayerScripts/ClientTraduction.client.lua`,
`src/ReplicatedStorage/Traduction.lua`, `src/ReplicatedStorage/Traductions/*.lua` (lecture), `ArenaMenu.client.lua`
(réglages REG, `fusionner`, `ReglagesActifs`, menu des langues), `ArenaServer.server.lua` (RE.Reglages,
`ReglagesSauves`), `ClientLobby.client.lua`, `ClientLobby/*.lua` (construction des menus).

Tes fichiers : des patchs (`docs/lobby_v5/langue/patchs/`) ; un nouveau script à toi si utile (ex. un LocalScript dans
`ReplicatedFirst` : dis-le, le pilote le créera).

## Ce que veut le user
> « Je veux qu'à l'entrée du jeu, le jeu soit traduit dans la langue de la personne en question : s'il est anglais, en
> anglais ; s'il est espagnol, en espagnol, etc. (fais ça seulement avec les langues que tu avais déjà mises dans le
> jeu). »
Prompt §10 : **dès l'entrée**, tout est dans la langue du compte (anglais + les 15 : fr, es, pt, de, it, pl, tr, ru, id,
vi, th, ja, ko, zh-cn, zh-tw), sinon en anglais. **Aucun passage par l'anglais au début.** Un joueur qui a choisi
lui-même une langue dans les réglages la garde.

## Ce que tu fais
- Vérifie chaque cause de l'état des lieux §B.3 et corrige ce qui dépend du jeu :
  - la langue résolue **avant** que le premier texte s'affiche (dictionnaire prêt tôt, pas d'image d'anglais) ;
  - **AUTO n'est pas écrasé** par une valeur sauvée que le joueur n'a jamais choisie (aujourd'hui tout REG est sauvé à
    chaque réglage modifié : distingue « choisi par le joueur » de « auto », sans casser les réglages existants : un
    joueur qui a vraiment choisi une langue la garde) ; pas de bascule visible AUTO -> langue sauvée à l'arrivée ;
  - codes de langue (es-mx, pt-br, zh-hant...), langue hors liste -> anglais ;
  - textes construits avant que ClientTraduction ne démarre, textes hors de portée, dictionnaire absent / lent (ne pas
    rester « faux » pour toute la session si les Traductions arrivent après 10 s) ;
  - traduction automatique de Roblox qui se mélange au système maison (AutoLocalize) : décide (et explique) comment
    l'éviter côté jeu ;
  - ce qui ne dépend pas du jeu (publication de la place, réglage du Creator Dashboard) : écris-le clairement pour le
    compte rendu du pilote au user.
- **Un moyen de tester dans Studio** plusieurs langues sans changer la langue de Studio (ex. attribut de test lu
  seulement dans Studio, `RunService:IsStudio()`, qui remplace LocaleId), et la liste exacte des étapes de test (au
  moins espagnol, japonais, une langue hors liste, un joueur qui a choisi le français à la main).
- Ne casse rien : le panneau admin sera exclu de la traduction par un autre agent (attribut sur son ScreenGui, que
  ClientTraduction respectera : coordonne en lisant `docs/lobby_v5/admin/` s'il existe, sinon propose l'attribut
  `SansTraduction = true` sur un ScreenGui = tout son contenu ignoré).

## Livrables
`docs/lobby_v5/langue/` : `patchs/*.json` (blocs courts, relus contre le dépôt), nouveau script éventuel,
`COMPTE_RENDU.md` (causes trouvées, corrections, ce que le user doit faire, étapes de test en Play avec extraits Luau).
