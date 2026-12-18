# Contrat — chantier « partie_auto » (mission FIN DE PARTIE)

Copie de la demande du pilote (2026-12-18). Règles communes : `docs/fin_de_partie/CONTRAT_COMMUN.md`
(Studio en lecture seule, pas de src/, pas de git).

Dossier : `docs/fin_de_partie/partie_auto/` (CONTRAT.md, JOURNAL.md, COMPTE_RENDU.md, PATCH.md, nouveaux modules .lua, TEXTES.md,
INTERFACE_FIN.md).

## Demandes du user (mot pour mot, corrigé)
« J'aimerais aussi que, quand on est au lobby, il y ait aussi les bots qui spawn avec moi dans le lobby. Puis je veux aussi que
la game se lance toute seule, avec le choix de la map. »

## §3 BOTS AU LOBBY
Au lobby, les bots apparaissent avec le joueur, s'y promènent naturellement (pas figés, pas tous au même endroit, pas coincés,
évitent fontaine et vitrines), avec leur apparence et leur skin de base habituels. Ce sont les MÊMES bots qui partent dans la
partie avec le joueur et qui reviennent au lobby à la fin. Ils ne gênent pas le joueur (ne bloquent pas portails, caisses,
boutique, ronds au sol), lobby fluide PC + mobile. Ce sont des bots : pas dans les classements, pas de titre VIP, pas sur le
podium des vrais joueurs. Le classé reste SANS bots. Bots jamais de skin de caisse / Hollyquill / Wyrmfire / couleur.
CONFIG.BOT (réglages des bots en match) ne change pas.

## §4 PARTIE AUTOMATIQUE
Aujourd'hui il faut appuyer sur JOUER puis il y a un vote. Le user veut que la partie se lance toute seule : au lobby, un compte
à rebours bien visible, le vote de la map pendant ce temps (maps au vote avec leurs images), puis tout le monde part
automatiquement sur la map gagnante, joueurs et bots. À la fin de la partie (puis de la cinématique de fin, faite par un autre
agent), retour au lobby et ça recommence. Décider et écrire les choix (justifiés) :
- durée au lobby avant le départ (assez pour ouvrir une caisse / aller à la boutique, pas assez pour s'ennuyer) ;
- joueur dans un menu (inventaire, caisse en cours d'ouverture, boutique, vitrine) au moment du départ : ne perd rien, aucun
  achat ni ouverture cassé (ex. on attend la fin de l'ouverture pour lui / il rejoint juste après) ;
- joueur qui arrive pendant une partie en cours (aujourd'hui « JOIN MATCH »/portail : garder la possibilité de rejoindre si
  logique) ;
- ce que deviennent le bouton JOUER/ANNULER, le portail JOUER et l'anti-AFK du lobby (plus rien d'inutile ou de contradictoire) ;
- joueur seul avec bots, et plusieurs vrais joueurs.
Le départ attend que les joueurs soient vraiment chargés (Player.Presence == Connected, voir get_best_practices). Le classé
garde son fonctionnement (sans bots, fermé jusqu'à sa date). La sélection admin des maps (panneau admin F2) et MODE_TESTEUR
gardent leur rôle. Parties de 4 min, mêmes règles de victoire.

## Interface avec la cinématique de fin (autre agent, docs/fin_de_partie/cinematique/)
À la fin du match, AVANT de vider la map et de renvoyer au lobby, le déroulé appelle un module serveur `CinematiqueFinServeur`
(ModuleScript dans ServerScriptService) : `local duree = CinematiqueFinServeur.jouer(infos)` où
`infos = { carte = <Model de la map en place>, nomCarte = <string>, classement = { {joueur=<Player ou nil>, bot=<Model du bot
ou nil>, nom=<string>, userId=<number ou nil>, kills=, morts=, meilleureSerie=, place=} ... trié }, personnages = <table nom ->
Model du perso> }` ; il renvoie la durée (s) de la scène (0 si rien à jouer) et le déroulé attend cette durée (ou un signal
« passée » si tous les vrais joueurs l'ont passée : `CinematiqueFinServeur.attendreFin(duree)`), PUIS nettoie et renvoie au
lobby. Repérer dans ArenaServer où se fait la fin (definirEtat("Fin"...), CONFIG.DUREE_FIN, écran de fin actuel) et décrire
dans COMPTE_RENDU les données disponibles (scores, séries, qui est bot) ; les écrire aussi tôt que possible dans
`partie_auto/INTERFACE_FIN.md`. Les persos ne doivent pas être détruits/renvoyés avant la fin de la cinématique.

## Code à lire
src/ServerScriptService/ArenaServer.server.lua (états Attente/Vote/Match/Fin vers 5900-6390, bots, faireApparaitre, Pret,
anti-AFK), LobbyMonde.lua, Classe.lua, AdminLobby.lua, ChatBots, côté client ArenaMenu.client.lua (menu, JOUER, vote),
ClientLobby/* (Hud, Zones, Monde, portail), ArenaJeu. Contexte : docs/PASSATION_GEMINI.md,
SixShots_fichiers_prives/journal_mission_lobby_v5.md.

## Livrables
PATCH.md (ancres exactes contre la copie de travail actuelle — elle contient du Requiem non commité, éviter ses morceaux) +
modules, COMPTE_RENDU.md (choix, installation, plan de test en Play : 3 cycles de suite, joueur dans un menu / ouverture de
caisse au départ, joueur qui arrive en cours de partie, 2 vrais joueurs) et TEXTES.md. Message final = résumé court.
