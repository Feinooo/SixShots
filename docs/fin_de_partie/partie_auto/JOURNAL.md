# Journal — chantier partie_auto

## 2026-12-18
- Démarrage. Lu CONTRAT_COMMUN.md. Écrit CONTRAT.md (copie de la demande).
- Lu : ArenaServer (CONFIG, bots, faireApparaitre, surMort, états 5900-6392, admin), LobbyMonde, Classe, ChatBots,
  LobbyPodiumServeur (en-tête), Economie (retenue niveau, finMatch exige Pret), ClientLobby.client, Hud, Panneaux,
  Zones (portail, écran du portail), Ouverture (urgence = ce qui n'est pas vu se rejoue), ChoixDepart, ArenaMenu (vote).
- Diff Requiem dans ArenaServer : seulement SKINS (+1 ligne Requiem ~255) et construireArmeMesh (~886). Mes ancres évitent ces
  endroits.
- Studio (lecture seule) : marqueurs du lobby v5 relevés (spawns autour du centre r 7,6-11,5 ; ronds Passe/Boutique/
  Inventaire/Caisses ; portail PLAY au nord z -41 ; fontaine (-33,8 ; 27,2) ; vitrines x -50 ; boutique x 46-54 ; podium
  (37,5 ; 30,3) ; socles des caisses ; sapin (-37,7 ; -23,6)).
- get_best_practices : Player.Presence == Connected avant de lancer (fait). Pas de skill Roblox qui couvre ce chantier.
- ÉCRIT INTERFACE_FIN.md (pour l'agent cinématique) : où est la fin, infos passées, garanties pendant la scène.
- Décisions principales (détail dans COMPTE_RENDU) :
  * nouveau module serveur `PartieAuto` (bots du lobby + partie auto + appel de la cinématique), module client
    `ClientLobby/PartieAuto` (compte à rebours, occupé, bandeaux) ; patchs courts dans ArenaServer, Hud, Zones, ArenaMenu,
    ClientLobby.client, ChatBots, AdminLobby (aucun dans les fichiers Requiem sauf ArenaServer, hors de ses morceaux).
  * lobby 45 s avec vote ; PLAY = « PLAY NOW » (tout le monde prêt -> 5 s) ; occupé (ouverture de caisse, confirmation
    d'achat, choix du Sheriff de départ) = rejoint juste après (45 s max) ; arrivé pendant un match = JOIN MATCH / portail.
- Étape en cours : écriture des modules.
- Relu le texte d'origine du user (prompt_agent_kills_lobby_fin_de_partie.md §3) : « n'apparaissent pas sur le podium des
  vrais joueurs (sauf choix clair et justifié) » -> le podium du lobby filtre maintenant les bots (PA.sansBots) : sinon on
  verrait le même bot deux fois (statue sur le podium + le même qui se promène).
- Choix revus en écrivant : file du classé = pas de cas spécial (un joueur en file joue les matchs normaux en attendant,
  comme avant) ; occupé = PAS de limite de 45 s : il suit dès qu'il a fini (s'il reste >= 20 s de match), sinon il reste au
  lobby et part au match suivant ; tout le monde occupé au départ = départ retenu 20 s au plus ; tout le monde absent
  (rien touché depuis 90 s) = départ retenu jusqu'à ce que quelqu'un revienne (pas de match de bots seuls).
- Studio (lecture seule, Edit) : simulation de la grille des points d'arrêt des bots sur MapLobby_v5 (mêmes tests que le
  module, en géométrie) : 245 points libres dans la couronne 13-46 studs, zones interdites bien placées (fontaine, vitrines,
  portails, boutique, podium, ronds). Les murs / stands sont bien exclus.
- ÉCRIT PartieAuto.lua (serveur) et ClientLobby_PartieAuto.lua (client).
- Glisse.lua (glissade du lobby) : ses rayons ignorent les persos et workspace.ArenaBots mais pas les bots du lobby -> une
  glissade dans un bot ferait « bonk » alors qu'on le traverse en marchant : petit patch (G1) ajouté.
- Étape en cours : PATCH.md.
- 20:13 ÉCRIT PATCH.md (A1..A14 ArenaServer, H1..H4 Hud, Z1 Zones, M1..M2 ArenaMenu, C1 ClientLobby.client, G1 Glisse,
  B1..B3 ChatBots/ClientChatBots facultatifs). VÉRIFIÉ par script : les 26 ancres appliquées à une copie de la copie de
  travail actuelle (ArenaServer a bougé de ~+12 lignes depuis mes relevés : d'autres patchs intégrés) -> 26/26 trouvées
  exactement 1 fois ; fichiers patchés : blocs et parenthèses équilibrés (vérif awk) ; portée des variables vérifiée
  (Hud : joueur, mmss, remJouer ; Zones : etat/titre/ligne/chrono ; ChatBots : noterBotsLobby défini avant l'usage).
- Modules : identifiants non définis cherchés (aucun) ; blocs équilibrés. Compilation dans Studio PAS faite : Studio en
  Play (le pilote teste) -> règle du contrat, je n'y touche pas.
- Ajouts de dernière minute : statut « charge » aussi si le joueur n'a pas encore de perso ; marcher compte comme activité
  (MoveDirection / vitesse : tenir une seule touche n'envoie qu'un « Actif ») ; texte pour l'occupé qu'on attend
  (« The match starts when you're done! »).
- Lu le module de l'agent cinematique (CinematiqueFinServeur.lua) : il lit exactement les champs d'INTERFACE_FIN
  (personnages, joueur, bot, modeleBase, userId, meilleureSerie, egalite, nomCarte/idCarte) -> aligné.
- ÉCRIT TEXTES.md (8 textes), COMPTE_RENDU.md ; INTERFACE_FIN.md mis à jour (champ cle, décalage des lignes).
- FINI.
