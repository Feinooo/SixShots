# ADMIN (LOBBY v5) - compte rendu

**Fichiers réécrits** : `src/StarterPlayerScripts/ClientLobby/Admin.lua` (panneau, tout en français), `src/ServerScriptService/AdminLobby.lua` (réponses en français, remise à zéro, luck, VIP de test, vue « joueur normal »). Chaque appel est revérifié côté serveur (admin seulement, 8 appels/s au plus).
**Patchs à appliquer** (vérifiés sur le dépôt actuel, ordre libre avec ceux de LANGUE et ÉCONOMIE) :
- `ClientTraduction.client.lua.json` (1 bloc) : `suivre()` ignore tout objet dont un ancêtre a `SansTraduction = true`. Encore nécessaire : le code de LANGUE ne gère que l'attribut posé APRÈS coup sur des textes déjà suivis ; le panneau le pose avant d'entrer dans PlayerGui et se construit plus tard.
- `Economie.lua.json` (1 bloc) : `E.estTesteur` renvoie faux si l'attribut serveur `VueNormale` est posé.
- `ArenaServer.server.lua.json` (2 blocs, aucun `local` ajouté) : `publier` utilise `LOBBY.E.estTesteur` ; le ctx du panneau reçoit `ordonnes`, `classementsEcrits`, `classe`.

**Français** : 2 ScreenGui `SansTraduction` + AutoLocalize coupé partout. Noms des caisses, raretés et rangs pris dans `fr.lua` (secours dans le panneau pour « COMMON », absent de `fr.lua` : à ajouter = « COMMUN »). Skins et maps restent tels quels. Bandeau d'annonce dans son propre ScreenGui : « ANNONCE » chez un admin, « ANNOUNCEMENT » traduit par le jeu chez les joueurs, message jamais traduit. Aucun nouveau texte anglais pour les joueurs (« Admin gift: ... » inchangé).

**Remise à zéro** (onglet JOUEUR, en bas) : seulement TA progression (un autre joueur : seulement dans Studio), au lobby, ni en match, ni sur un serveur classé, ni dans la file du classé. Le serveur prépare un code (valable 2 min), la fenêtre liste ce qui est perdu ou gardé avec tes chiffres, puis il faut maintenir le bouton 3 s.
- Remis à zéro : pièces, palier/XP, récompenses réclamées, passe premium, skins (Service seulement), couteau Classic, caisses, luck, stats et kills à vie par arme, classé (1 000 RP, 0 duel), cadeaux du jour (le jour 1 est redonné tout de suite), offres uniques, lignes des 9 top 100 (retirées 2 fois, pas dans Studio), tout champ inconnu.
- Gardé : reçus Robux (`recus`) et cadeaux hors ligne déjà livrés (`adminRecus`), réglages, drapeaux `version*`, verrou de session, un vrai HOLLYQUILL numéroté (registre global : il reste à lui, l'exemplaire ne revient pas dans le stock), game pass (liés au compte, pas à la sauvegarde).
- Écriture par le chemin normal (`E.migrer`, `E.connexion`, `publier`, `E.ecrireDonnees`) : le profil Studio n'est jamais vide, donc pas de recopie depuis le vrai. Après sa propre remise à zéro, « joueur normal » s'active et les menus du lobby ouverts se ferment.

**Outils de test** : LUCK (x1,5 / x2, 30 s, 3 h, 1 jour, 3 jours ou permanente, RETIRER ; grisés tant qu'`E.donnerLuck` manque) ; VIP DE TEST (OUI / NON / VRAI GAME PASS, via `E.basculerVIPTest`, rien n'est sauvegardé) ; VOIR COMME UN JOUEUR NORMAL (toi seulement, jusqu'à la déconnexion : touche les skins, pas l'accès anticipé au classé) ; OBJETS : échelle des raretés v5 en français, marque « POSSÉDÉ ».
**Téléphone** : au doigt, échelle jamais sous 0,7 et commandes de 64 (au moins 44 px), panneau et fenêtres à la taille de l'écran.

**Checklist en Play** (Studio)
1. F2 : tout le panneau en français, avec le jeu en FR puis en EN (et ES : aucun mot traduit dans le panneau).
2. MESSAGE À TOUT LE MONDE : « ANNONCE » chez l'admin, traduit chez un 2e joueur, message tel quel.
3. Remise à zéro : relâcher avant 3 s = rien ; 3 s = statut vert, DAILY REWARDS jour 1, pastille « VUE JOUEUR NORMAL ». Puis dans la barre de commande du serveur :
```lua
local p = game.Players:GetPlayers()[1]
for _, a in ipairs({ "Pieces", "Niveau", "Xp", "KillsTotal", "Victoires", "KillStreakPersistant", "Skins", "KillsArmes", "Lobby" }) do print(a, p:GetAttribute(a)) end
local ok, d = pcall(function() return game:GetService("DataStoreService"):GetDataStore("SixShots_Joueurs_v2_STUDIO"):GetAsync("J_" .. p.UserId) end)
if ok and d then print(d.pieces, d.niveau, d.kills, d.passe.premium, game.HttpService:JSONEncode(d.skins), game.HttpService:JSONEncode(d.caisses), game.HttpService:JSONEncode(d.luck), d.classe.rp) end
```
   Attendu : 0 pièce (+ le cadeau du jour 1), niveau 1, 0 kill, premium false, skins = Service (+ HOLLYQUILL numéroté), caisses vides (+ jour 1), luck vide, 1000 RP.
4. Joueur normal : ACTIVER, l'inventaire ne montre que ce que tu possèdes ; COUPER, tout revient (MODE_TESTEUR).
5. Luck x2 30 S : les chances des caisses changent, la fin arrive après 30 s ; PERMANENTE puis RETIRER. VIP : OUI / NON / VRAI (plaque au lobby).
6. Device Simulator (téléphone 800x400) : tout se clique, rien ne dépasse.
**Rappel** : MODE_TESTEUR à remettre à false à la sortie.
