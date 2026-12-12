# Contrat : la BARRE DU PASSE pendant le match — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby/CONTRAT_UI.md` (format de l'état du joueur, attribut
« Lobby »), le passe dans `src/ReplicatedStorage/LobbyCommun.lua` (`C.PASSE`, `C.PASSE.GRATUIT`, `C.PASSE.PREMIUM`,
coût des paliers, `C.OBJET`, `C.CAISSE`, `C.RARETE`), `src/ServerScriptService/Economie.lua` (`E.donnerXp`,
`E.recompenseKill`, `E.finMatch`, `E.publier` : quand l'XP monte et quand l'attribut est republié),
`src/StarterPlayerScripts/ClientLobby/Passe.lua` et `Style.lua` (comment le menu du passe montre une récompense :
images, noms, couleurs), et le HUD du combat dans `src/StarterPlayerScripts/ArenaJeu.client.lua` (où sont la vie, les
munitions, le viseur, la série de kills, le fil des kills, les boutons tactiles : il faut une place libre).

## Ce que veut le user
> « En game, mets une interface en bas au milieu, de la progression dans le passe de combat et la prochaine récompense
> du prochain palier. »
Référence de MISE EN PAGE (pas de style, ne copie rien) :
`C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\match_arene_barre_niveau_zoom.png` et
`match_arene_barre_niveau_plein_ecran.png` : à gauche « NIVEAU 57 », à droite « 1,250 / 1,750 d'EXP », une barre
qui se remplit, et au bout l'image de la prochaine récompense avec son nom dessous.

## Ton fichier
`src/StarterPlayerScripts/BarrePasse.client.lua` (nouveau LocalScript autonome ; il peut `require` les modules
partagés en lecture : `ReplicatedStorage.LobbyCommun`, et s'il le faut `ClientLobby.Style` — vérifie qu'il ne crée
rien de lourd à son chargement). Notes : `docs/lobby_v3/barre_passe/COMPTE_RENDU.md`.

## Ce qu'elle fait
- Visible SEULEMENT pendant un match où le joueur joue (`joueur:GetAttribute("EnArene")` vrai et
  `ReplicatedStorage:GetAttribute("Etat") == "Match"`), cachée au lobby, pendant le vote, à l'écran de fin, et quand
  le menu pause ou le tableau des scores est ouvert si elle gêne. Rien d'autre ne change dans le HUD du combat.
- Montre : « TIER 12 » (palier actuel), « 350 / 975 XP », la barre qui se remplit (animation douce quand l'XP monte,
  petit « +15 XP » qui sort de la barre), et la récompense du PROCHAIN palier : son image + son nom (+ couleur de
  rareté si c'est un objet ; « x2 » si plusieurs). Choisis et EXPLIQUE quelle récompense montrer (gratuite ou
  premium) : idée par défaut = celle de la piste premium si le joueur a le passe premium, sinon la gratuite (et un
  petit cadenas doré PREMIUM si la premium de ce palier est plus belle ?). Palier 50 atteint : logique (ex.
  « MAX TIER » et le bonus d'après 50 : `C.ECO.XP_BONUS` / `C.ECO.BONUS_PIECES`, regarde comment le menu du passe
  l'affiche).
- **Passage de palier** : bien visible (la barre se remplit jusqu'au bout, flash, « TIER 13! », la récompense
  débloquée saute, son court doux) mais il ne cache rien d'important et ne dure pas (< 2 s). Son : réutilise un son
  du lobby (`ClientLobby/Style.lua` -> `S.SONS`) au volume des effets.
- Taille et place : en bas au milieu, petite et lisible, DA d'Arène (Fredoka One, contour sombre, couleurs vives),
  au-dessus de rien d'important ; ne cache JAMAIS la vie, les munitions, le viseur, les ennemis ; au téléphone, ne
  gêne pas les boutons tactiles et le joystick (`UserInputService.PreferredInput` pour savoir s'il est au doigt).
  Respecte la zone sûre (`ScreenGui.ScreenInsets`). Teste les tailles d'écran 800x400, 1366x768, 1920x1080 par le
  calcul (UIScale).
- Mise à jour : quand l'attribut « Lobby » change (JSON : `p` pièces, `niv` palier, `xp`, `xpMax`, `prem` premium ;
  voir `Etat.lua` qui le décode). Robuste si l'attribut manque ou est vide (alors elle reste cachée).
- Textes en anglais simple, aucun emoji. Liste-les pour les 15 langues.
