# Contrat : le PANNEAU ADMIN — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby/CONTRAT_UI.md`, `src/ServerScriptService/Economie.lua` EN
ENTIER (données joueur `d`, `E.donner`, `E.donnerXp`, `E.donnerPaliers`, `E.ouvrir`, `E.reserverExemplaire`,
`E.connexion`, l'action `A.Test` des essais Studio, `E.publier`, sauvegarde, `E.init` et son `ctx`),
`src/ReplicatedStorage/LobbyCommun.lua` (catalogue), dans `src/ServerScriptService/ArenaServer.server.lua` : `CONFIG`
(ADMIN, MODE_TESTEUR), `estAdmin`, `preparerAdmin`, la remote `AdminTest` (pause des bots, choix de la map),
`demarrerMatch`, `finirMatch`, la boucle principale des manches (Attente -> Vote -> Match -> Fin), et
`src/ServerScriptService/Classe.lua` (RP du classé). Côté client : `ClientLobby.client.lua`, `Style.lua`, `Etat.lua`,
`Panneaux.lua` (fenêtres), `Ouverture.lua` (comment l'ouverture d'une caisse est jouée à partir d'un résultat).

## Ce que veut le user (mot pour mot)
> « Je veux aussi que tu me fasses un panneau admin, genre give de gold, buy n'importe quelle boîte, donner n'importe
> quoi à n'importe qui, etc. Je te laisse gérer. »

## Tes fichiers
- `src/ServerScriptService/AdminLobby.lua` (ModuleScript serveur) : `M.init(ctx)` ; le pilote le branche dans
  `ArenaServer.server.lua` juste après `LOBBY.E.init(ctxLobby)`, avec ce `ctx` :
  `{ E = Economie, C = LobbyCommun, CONFIG, estAdmin, donnees, publier, sauvegarderAsync, dossierRemotes, classe,
     serveur = { ... } }`. `serveur` = les crochets vers la boucle des manches que TU demandes (ex. `pauseBots(bool)`,
  `choisirCarte(id)`, `lancerMaintenant()`, `finirMatch()`, `etat()`) : décris-les exactement dans ton compte rendu
  (nom, ce qu'ils doivent faire), le pilote les écrit dans `ArenaServer`.
- `src/StarterPlayerScripts/ClientLobby/Admin.lua` (module client, `M.init(ctx)` ; le pilote l'ajoute à l'ORDRE).
- Notes : `docs/lobby_v3/admin/COMPTE_RENDU.md`.

## Sécurité (le plus important)
- Une RemoteFunction à toi (`ArenaRemotes.Admin`, créée par ton module serveur). **Chaque** appel vérifie
  `ctx.estAdmin(joueur)` CÔTÉ SERVEUR ; sinon refus sans rien faire. Types et bornes vérifiés (montants entiers,
  plafonds raisonnables, ids qui existent dans le catalogue, joueur cible présent). Anti-rafale. Rien ne passe par un
  attribut ou une valeur que le client peut écrire.
- `estAdmin` = Studio, ou UserId dans `CONFIG.ADMIN.IDS`. Le MODE_TESTEUR NE rend PAS admin.
- Chaque action admin est écrite dans la sortie (`print("[ADMIN] ...")`) et dans un petit historique visible dans le
  panneau (qui, quoi, à qui, quand).
- **HOLLYQUILL** (100 exemplaires numérotés, `limite`) : le donner par le panneau consomme un VRAI exemplaire
  (`E.reserverExemplaire`, numéro écrit, annonce) et échoue proprement s'il n'en reste plus : la limite de 100 reste
  vraie. **WYRMFIRE** (seulement au palier 50 premium du passe) : le donner demande une confirmation en deux temps
  dans le panneau (« Only from Battle Pass tier 50. Give anyway? »). Le pilote expliquera ça au user.
- Données : on ne casse jamais une sauvegarde (même format `d`, mêmes fonctions d'écriture que `Economie`).

## Ce que le panneau permet (« je te laisse gérer » : sois complet mais clair)
- Ouvrir / fermer : un petit bouton ADMIN visible seulement des admins (attribut `Admin` du joueur) + une touche
  (F7 ; ne prends pas F2, F3, F4, F5, F6, F8 déjà utilisées). Marche au doigt. Ouvert au lobby ET en match (pour les
  outils de manche), sans gêner le jeu.
- **Cible** : liste des joueurs du serveur (avatar, nom, pièces, palier) + « Me » + « Everyone ». Option bonus :
  un joueur HORS LIGNE par son UserId -> boîte aux lettres (DataStore à part, ex. « AdminCadeaux », clé = UserId,
  `UpdateAsync`) appliquée à sa prochaine connexion (le pilote branchera `M.joueurCharge(joueur)` quand ses données
  sont chargées : dis-le).
- **Donner** : pièces (+ / -), XP, palier (régler 1..50), passe premium (on/off), n'importe quelle caisse (n), n'importe
  quel objet du catalogue (skins de Sheriff, couteaux, camos, bundle), retirer un objet, remettre à zéro les
  récompenses du passe, simuler le jour suivant / choisir le jour des récompenses du jour, RP du classé.
- **Ouvrir n'importe quelle caisse gratuitement** (pour soi) : l'ouverture complète se joue (même animation que la
  vraie : regarde comment `Ouverture.lua` joue un résultat).
- **Manche** : lancer le match maintenant, finir le match, choisir la map du prochain vote, pause des bots, et ce que
  tu trouves utile (ex. message à tout le serveur dans le fil). Rien qui modifie les armes ou le gameplay.
- **Infos** : nombre d'exemplaires HOLLYQUILL restants, état de Noël, MODE_TESTEUR, état de la manche.
- DA d'Arène (Fredoka One, cartoon, couleurs vives) mais lisible et dense : c'est un outil. Textes en anglais. Ces
  textes sont réservés aux admins : pas besoin de les traduire (dis-le dans ton compte rendu).
