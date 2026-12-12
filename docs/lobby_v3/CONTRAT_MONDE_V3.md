# Contrat : le MONDE vivant du lobby v3 (code client) — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby_v3/CONTRAT_LOBBY_V3.md` (le monde 3D que fait l'agent LOBBY 3D
EN MÊME TEMPS que toi, et surtout ses marqueurs §3), puis `docs/lobby/CONTRAT_UI.md`, `docs/lobby_v2/UI_A.md`,
`docs/lobby_v2/UI_C.md`.

## Tes fichiers (toi seul les écris)
- `src/StarterPlayerScripts/ClientLobby/Monde.lua` (existe : caisses sur socles, présentoir, Wyrmfire, tableaux,
  écrans, enseigne RANKED).
- `src/StarterPlayerScripts/ClientLobby/Zones.lua` (existe : invites « E » façon Arène, anneaux, portails).
- Tu peux créer `src/StarterPlayerScripts/ClientLobby/Lumiere.lua` (voir §6) ; dis-le au pilote (il l'ajoutera à
  l'ORDRE de chargement de `ClientLobby.client.lua`).
- Dossier de notes : `docs/lobby_v3/monde/` (ton COMPTE_RENDU.md).

## Ce que veut le user (mot pour mot)
> « Je veux que le leaderboard, lorsque l'on passe à côté, il n'y ait pas de bouton pour voir : juste le bouton dans la
> barre en bas suffit. Pareil pour l'inventaire, la boutique, etc. Mais par contre pour la boutique, l'inventaire, le
> passe de combat et les caisses, lorsque l'on passe sur un rond au sol devant le stand, on puisse rentrer dans
> l'interface. [...] Et lorsque je veux rentrer dans la game lorsqu'elle est lancée, je veux pouvoir la rejoindre en
> passant le portail ou en cliquant sur le bouton jouer, alors redesigne le portail pour qu'il soit stylé. [...]
> Les boxes : [...] plus d'effet de dopamine. » + le toit ouvrant (« un peu la lumière mais pas trop »).

## 1. Plus AUCUNE invite « E »
- Le serveur ne posera plus de ProximityPrompt dans le lobby (le pilote retire ce code de `LobbyMonde.lua`). Retire de
  `Zones.lua` tout le dessin des invites, et ne dépends plus des invites. Aucun bouton flottant nulle part.

## 2. Les 4 RONDS AU SOL (Boutique -> « boutique », Inventaire -> « inventaire », Passe -> « passe », Caisses -> « caisses »)
- Marqueurs `Rond_<Zone>` (lobby v3). **Secours** tant que le lobby v3 n'est pas installé : un rond calculé depuis
  `Marqueur_Zone_<Zone>` (posé au sol à cet endroit). Plus d'anneau pour les autres zones.
- **Visuel** : il doit se voir de loin et donner envie de marcher dessus : anneau lumineux à la couleur de la zone qui
  respire, motif qui tourne lentement, l'icône du menu (`S.iconeMenu` / images des icônes du menu de `Style`) et son
  nom en gros au sol ou juste au-dessus (SurfaceGui / BillboardGui SANS bouton, `Active = false`), petites
  particules qui montent. Quand on est dessus : il s'allume plus fort (retour immédiat).
- **Comportement** : marcher dessus (pieds dedans, hauteur tolérante) ouvre le menu (`ctx.ouvrir(nom)`) avec un petit
  son (`S.son("Ouvrir")` ou mieux). **Une seule fois par passage** : tant qu'on reste dessus, rien ne se rouvre (même
  si on ferme le menu) ; on ressort (avec une petite marge pour ne pas clignoter au bord) puis on revient = il se
  rouvre. Si ce menu est déjà ouvert : rien. Si un autre menu est ouvert : il bascule sur celui-ci. Pas d'ouverture
  si le joueur n'est pas dans le lobby (`ctx.dansLobby()`) ni s'il est inscrit à la prochaine partie et que le vote
  est affiché (`ctx.enAttente()` et `ReplicatedStorage.Etat == "Vote"`). Marche pareil au clavier et au doigt.
- Pendant une glissade dans le lobby (un autre agent la code), traverser un rond en glissant l'ouvre aussi : c'est
  normal, aucune exception à faire.

## 3. Le PORTAIL PLAY stylé + rejoindre une partie lancée
- Sur `Portail_Jouer_Vortex` (secours : la face avant de `Portail_Jouer`) : un **vortex animé** (anneaux / spirale qui
  tourne, lumière, particules aspirées vers le centre, éclat), dans nos couleurs (orange 255,121,38 / jaune / blanc ;
  il vire au VERT vif 140,230,50 quand un match est en cours et qu'on peut le rejoindre tout de suite).
- Sur `Portail_Jouer_Ecran` (secours : au-dessus de `Enseigne_Jouer`) : l'**état, clair pour un enfant**, lu dans
  `ReplicatedStorage` (attributs `Etat` = Attente / Vote / Match / Fin, `Fin` = heure de fin serveur, `Carte` = nom
  de la map) et `joueur:GetAttribute("Pret")` : par ex. « MATCH LIVE ON SANDBAR - 2:31 - JUMP IN! », « MAP VOTE - 0:12 »,
  « NEXT MATCH SOON », « PLAY ». Écrit dans la DA (Fredoka One, contour sombre).
- **Entrer dans le portail** (`Portail_Jouer`) = appeler `ctx.modules.Hud.entrerPortail()` (le pilote l'écrit dans
  `Hud.lua` : il fait rejoindre la partie en cours tout de suite, ou s'inscrit à la prochaine, et gère tous les cas).
  Toi : le moment visuel et sonore de l'entrée (aspiration, flash plein écran court, `S.son("Portail")`), une seule
  fois par entrée. Le portail RANKED (`Portail_Classe`, vortex `Portail_Classe_Vortex`) : même famille de style,
  violet + or ; fermé tant que le classé est fermé (`S.classeOuverte()`) : vortex éteint derrière la grille ; entrer =
  ouvrir le menu « classe » comme aujourd'hui.

## 4. La vitrine de l'INVENTAIRE (plus d'armes au mur)
- `Presentoir_Arme` (Sheriff ÉQUIPÉ, en grand, qui flotte et tourne, comme aujourd'hui), `Presentoir_Couteau`
  (couteau ÉQUIPÉ, qui flotte et tourne), `Presentoir_Collection` (carrousel : les skins de Sheriff POSSÉDÉS défilent un
  par un toutes les ~3 s avec un petit « pop » et un éclat ; s'il n'en a qu'un, il montre les camos qu'on peut gagner,
  grisés). Lumière douce, petit halo, brillance. Mise à jour quand il équipe autre chose (`Et.surChange`). Regarde
  comment `Monde.lua` copie déjà les armes (`modeleArme`, `copieArme`). Secours sans les nouveaux marqueurs : juste
  `Presentoir_Arme` comme aujourd'hui.

## 5. Les CAISSES sur leurs socles : vivantes, plus de dopamine
- Les modèles `ReplicatedStorage.LobbyCaisses.<id>` (5 caisses v3 en cours chez 5 autres agents) ont : l'attribut
  `Animations` (JSON, déjà lu par `Monde.lua`) et un NOUVEL attribut `Effets` (JSON) :
  `{ "couleur_signature": [r,g,b], "couleur_secondaire": [r,g,b], "eclats": ["Marqueur_Eclat_1", ...],
     "lueur": "Marqueur_Lueur", "jaillissement": "Marqueur_Jaillissement", "ambiance": "texte" }`
  et des pièces marqueurs `Marqueur_Eclat_*`, `Marqueur_Lueur`. Types d'animation possibles : `rotation`,
  `oscillation` (va-et-vient de `angle` degrés), `translation` (`deplacement` [x,y,z], va-et-vient), avec `duree`.
  Ils peuvent manquer (caisses v2 encore installées) : tout doit marcher sans.
- Ce que tu ajoutes : la caisse flotte doucement au-dessus de son socle et tourne lentement (déjà en partie), un
  **reflet qui balaie** la caisse de temps en temps, des **étincelles** aux points d'éclat, une **lueur** de sa
  couleur, un anneau lumineux sur le socle, et pour la CHRISTMAS CRATE (la plus précieuse) une neige douce + paillettes
  d'or. Quand le joueur s'approche (< 14 studs), la caisse s'anime un peu plus (petit saut, éclat). Doux, pas
  épileptique, pas de lag.

## 6. Le TOIT : la lumière (« un peu la lumière, mais pas trop »)
- Sous `Puits_Lumiere` : un **puits de lumière** discret et beau (rayon doux qui descend sur la place, poussières qui
  brillent), pas un projecteur aveuglant. Aux `Lumiere_Toit_*` : lumières douces (PointLight / SurfaceLight) pour que
  rien ne soit sombre sous le toit.
- La lumière du serveur change à chaque map (`appliquerLumiere` dans `ArenaServer.server.lua` : heure, ambiance,
  effets) et le lobby la subit. Propose une **lumière propre au lobby côté client** (module `Lumiere.lua`) : quand le
  joueur est dans le lobby, une ambiance claire et joyeuse avec le soleil qui passe par l'ouverture ; quand il entre en
  match (`EnArene` = true), la lumière de la MAP doit revenir EXACTEMENT (sauvegarde de toutes les valeurs que tu
  changes, y compris si le serveur les change pendant que tu es dans le lobby : retiens les valeurs que le serveur
  envoie et ne les écrase que chez toi). Constante `LUMIERE_LOBBY = true` en haut pour la couper d'un coup. Le combat
  ne doit JAMAIS garder la lumière du lobby.

## 7. Le reste
- Tableaux des classements, écrans, enseigne RANKED, panneau du passe : gardés, sans aucun bouton (ils l'étaient déjà).
- Plus rien pour SETTINGS ni DAILY REWARDS dans le monde (leurs marqueurs disparaissent avec le lobby v3).
- Perfs : téléphone d'entrée de gamme. Effets qui s'arrêtent quand on est en match ou loin, peu de particules, pas de
  boucle lourde à chaque image (regroupe dans les boucles existantes `chaqueImage` / `chaqueSeconde`).

## 8. Livraison
- Code relu (pas de Studio pour toi : le pilote teste). Note pour chaque fonctionnalité comment la tester en Play.
- `docs/lobby_v3/monde/COMPTE_RENDU.md` : fichiers, ce que le pilote doit brancher (ORDRE, `Hud.entrerPortail`),
  textes nouveaux, réglages en haut de fichier, points à vérifier en jeu.
