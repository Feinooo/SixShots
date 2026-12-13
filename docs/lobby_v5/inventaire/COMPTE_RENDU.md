# Compte rendu de l'agent INVENTAIRE (LOBBY v5) — 2026-12-13

**Fichiers** : `src/StarterPlayerScripts/ClientLobby/Inventaire.lua`, `Vitrine.lua`. **Patchs : aucun.** Choix : JOURNAL.md.

## Ce qui change
- Inventaire : un clic sur une carte CHOISIT l'arme (en grand à gauche : nom, rareté, couleurs, EQUIP / EQUIPPED / où
  l'avoir). Le bouton PREVIEW (« APERÇU ») est le SEUL chemin vers la vitrine ; BACK revient sur l'arme regardée.
- Couleurs (génériques, plus de « RGX_ » en dur) : une famille base + couleurs = une carte ; sous l'arme, des pastilles
  cliquables (aperçu sur l'arme même sans rien avoir). Pas à lui : pilule « R$ 10 » + BUY (fenêtre d'achat Roblox) s'il
  a la base, sinon « GET <BASE> FIRST » (mène là où on l'obtient). À lui avec la base : EQUIP. Pareil dans la vitrine,
  donc partout où on l'ouvre (caisses, passe, boutique, lobby).
- Mode testeur : le vrai parcours (BUY / GET BASE FIRST) reste visible + un EQUIP à côté. Pastilles pleines = vraiment
  à lui, cadenas sinon. Couleur gardée d'avant la v5 (`Lobby.ca`, règle ÉCONOMIE) : équipable sans la base.
- Gardé : onglets, grille, OWNED x / y, HOLLYQUILL (EQUIP BOTH, WINTER 2026 #n / 100), couteau Classic, animations.
- La règle des couleurs est à UN endroit (`Inventaire` : M.couleur, M.famille, M.acheterCouleur, M.couleurPastille,
  M.baseDe, M.commentObtenir) ; la BOUTIQUE peut s'en servir via `ctx.modules.Inventaire`.

## Textes nouveaux (anglais exact, à mettre dans les 15 langues)
`GET {1} FIRST` (bouton, {1} = nom du skin en majuscules) · `Buy this color for R$ {#1}` · `You need {1} first: {2}` ·
`You need {1} first` · `A color of {1}`. Affichés par mes fichiers mais absents de fr.lua (pas à moi) : `COMMON`,
`WINTER 2026  #{1} / {2}` (ex-CHRISTMAS), `Get {1} first` (message serveur d'ÉCONOMIE), `Classic` (nom du couteau).

## À savoir
- Corrigé après test du pilote : un clic sur une pastille fermait l'inventaire (pastille détruite pendant son propre
  clic -> le clic traversait jusqu'au voile) ; les pastilles sont maintenant mises à jour sur place (inventaire + vitrine).
- Après un achat dans la vitrine, l'écran THANK YOU de la boutique s'affiche en sortant de la vitrine ; le bouton
  de la vitrine passe seul à EQUIP. Vérifié hors Studio (blocs, noms inconnus, LF, locales).

## À vérifier en Play (PC + téléphone 800 x 400)
1. Inventaire > SHERIFF : clic sur une carte = elle s'affiche à gauche (petit rebond), pas de vitrine. Tap sur l'arme =
   elle tourne seulement. PREVIEW = vitrine ; BACK = retour sur la même arme.
2. Carte RGX : 5 pastilles sous l'arme ; cliquer = la couleur sur l'arme + la carte suit, sans changer de place.
3. Joueur normal (interrupteur ADMIN) SANS RGX Cyber : couleur = « R$ 10 » + GET RGX CYBER FIRST -> caisses ; AVEC :
   BUY  R$ 10 -> fenêtre Roblox (« ... » 1,5 s) ; couleur reçue -> EQUIP. Même chose dans la vitrine.
4. Mode testeur : BUY / GET... + EQUIP côte à côte (vitrine : 2 boutons en bas à droite) ; EQUIP marche.
5. HOLLYQUILL (EQUIP BOTH), couteau Classic, onglet CRATES, OWNED x / y, textes en français (AUTO).
Luau (Play, côté Client, barre de commande) :
`require(game.ReplicatedStorage.ServiceVitrine).vitrine.ouvrir("RGX_Crimson", { arme = "sheriff", retour = "inventaire" })`
`print(game.Players.LocalPlayer.PlayerGui.LobbyVitrine.Racine.Action.Equip.Text)` (BUY / GET... / EQUIP)
`for _, b in game.Players.LocalPlayer.PlayerGui:FindFirstChild("CouleursSkin", true):GetChildren() do print(b.Name) end`
