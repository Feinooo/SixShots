# Journal de l'agent MONDE (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_MONDE.md`. Mes fichiers : `src/StarterPlayerScripts/ClientLobby/Monde.lua`,
`Zones.lua`, `Lumiere.lua`. Patchs : `docs/lobby_v5/monde/patchs/<Fichier>.json` (LobbyMonde, ArenaServer,
ClientLobby.client.lua, Glisse.lua). Si tu reprends : lis ce journal en entier, puis « OÙ J'EN SUIS ».

## OÙ J'EN SUIS
| Étape | État |
|---|---|
| 0. Lecture (contrat, COMMUN, DA, INTERFACES, contrats 3D, prompt, état des lieux §C) | fait |
| 1. Lecture du code (LobbyMonde, Monde, Zones, Lumiere, Glisse, ClientLobby, ArenaServer) | fait |
| 2. Ciel / lumière : ciel du lobby + rendu exact du ciel de la map en match (Lumiere.lua) | fait |
| 3. Retour au lobby immédiat (patch serveur) | fait |
| 4. Nouvelle DA des enseignes / tableaux / écrans / ronds / portails (LobbyMonde patch, Monde, Zones) | fait |
| 5. Appel des modules des pièces (Monde.lua) + neige + retrait Noël | fait |
| 6. Repli v4 / v5 (MapLobby_v5 ou MapLobby) | fait |
| 7. Adaptation aux livraisons 3D (PLAN.md, *_donnees.json) | fait |
| 8. COMPTE_RENDU.md | fait |

## Journal daté
### 2026-12-13
- Démarrage (pas de journal existant : départ à zéro). Aucun PLAN.md ni *_donnees.json v5 publié pour l'instant.
- Lu : contrat, COMMUN, DA, INTERFACES, 6 contrats 3D, prompt v5, état des lieux §C, code (LobbyMonde, Monde, Zones,
  Lumiere, ClientLobby, ArenaServer lumière/apparitions), compte rendu v4. PLAN.md v1 publié (boîte de l'intérieur §4).
- Message du pilote : il a modifié Zones.lua (flashEcran : boucle « (2026-12-13, LOBBY v5, bug du réticule) » qui
  détruit les enfants de flashGui sauf l'éclair) -> GARDER ce bloc, repartir de la version du dépôt. ArenaServer pose
  maintenant l'attribut joueur « EntreeArene » = true pendant la préparation du perso du match.
- Lumiere.lua v5 ÉCRIT : 2 jeux de valeurs (v4 = comme avant ; v5 = hiver, provisoire en attendant ciel.json), suivi
  exact de Sky (faces, étoiles, soleil) et Clouds en plus de Lighting / Atmosphere / effets ; version du lobby lue
  dans l'attribut VersionLobby (sinon devinée) ; lampes de l'installeur réutilisées ; neige dehors (NEIGE_V5 ou
  marqueurs Marqueur_Neige_*), seulement pendant Noël.
- Patch LobbyMonde.json ÉCRIT (5 blocs, vérifié : s'applique et compile) : MapLobby_v5 prioritaire (ServerStorage
  attribut LobbyVersion = 4 pour revenir), attribut VersionLobby sur workspace.Lobby, enseignes DA v5 (Montserrat +
  Builder Sans, graphite, liseré champagne, filet couleur du stand), retrait du Secteur « Noel » après C.NOEL.FIN
  (lancement + toutes les 30 s), RETOUR AU LOBBY IMMÉDIAT (boucle 0,2 s : 14 pans du PLAN, marge 8,5, y < -8,
  y > 24, ou y > 21 au bord des murs ; persos nés au lobby seulement ; jamais EnArene / EntreeArene / mort).
- Outils : luau-compile / luau-analyze copiés dans scratchpad/monde/bin ; verif.sh ; faire_patch.py (construit et
  vérifie un patch JSON + aperçu).
- Message du pilote : règle « dehors » du PLAN v2 §4 (LOBBY 3D) = distance horizontale au centre > 57, ou y < -8,
  ou y > 80. Patch LobbyMonde refait avec CETTE règle (plus mes 14 pans). Garde-fou ajouté : si le centre des
  apparitions n'est pas près de l'origine du lobby (< 20 à l'horizontale, -6 < y < 10), la boucle de retour est
  COUPÉE (warn) plutôt que de renvoyer à tort. PLAN v2 lu : enseignes v5 = bandeau graphite + cadre champagne
  MODÉLISÉS, le code n'écrit que les lettres (champagne clair 238,214,170, Montserrat capitales) -> en v5 pas de
  plaque dessinée (attribut Fond = true/false pour forcer) ; v4 : plaque + liseré dessinés. Écrans 11 x 6,2 à plat
  dans la frise ; tableaux ~9,5 x 15,2.
- Monde.lua FAIT (compile, analyseur propre) : DA v5 (Montserrat titres / Builder Sans texte, graphite satiné,
  liseré champagne, filets de couleur, plus de Fredoka ni contours noirs ; la ligne « POLICE = S.POLICE » de init
  retirée), tableaux top 100, tableau du passe, enseigne RANKED (v5 : lettres seules, bandeau modélisé), 3 écrans
  (Ecran_Noel s'éteint après l'événement si son marqueur porte Secteur = Noel), anneau des socles plus fin,
  SurfaceGui Brightness 1,2 (sous le seuil du bloom v5). PIÈCES QUI VIVENT : demarrerPieces / arreterPieces
  (LobbyFontaine, LobbyPodium, LobbyBoutique3D, LobbyNoel, LobbyDome), pcall, skip des Anim_<Piece>_* et de
  PIECES_ANIMEES. Données vues : Noël -> Anim_Etoile_Sapin reste animée par Monde (pivot avec attributs),
  Anim_Noel_Lumieres_* = LobbyNoel ; Podium a SUPPRIMÉ Anim_Coupe_Podium.
- Zones.lua FAIT (repris de la version du dépôt, bloc du pilote dans flashEcran vérifié IDENTIQUE) : couleurs DA,
  palettes des tourbillons (vert / violet + champagne / graphite / ambre), voyants, écran d'état graphite + liseré
  champagne, flèches fines sans contour, ronds v5 en dessin LÉGER (l'anneau est modélisé) / v4 complet.
- Lumiere.lua : budget neige réduit (~600 flocons max), moitié sur tactile (PreferredInput).
- Reprise après coupure (message du pilote) : les 3 fichiers relus, complets, compilent ; bloc du pilote vérifié
  identique. LobbyFontaine.lua présent (demarrer / arreter : compatible). Données du DÔME lues dans dome.py :
  Marqueur_Dome_Neige_* + réglages « effets » -> repris dans Lumiere (NEIGE_DOME, débit x 0,8, x 0,4 tactile,
  NEIGE_TEXTURE pour flocon.png) ; Lumiere_Toit_1..6 (Portee 24, Eclat 0,9 : déjà lus) ; Anim_Dome_* avec leurs
  Marqueur_Pivot_Dome_* (animés par Monde). Boutique : Anim_Boutique_Halo (module LobbyBoutique3D). Pas de ciel.json
  publié : JEUX[5] provisoire, CIEL_V5 à remplir par le pilote.
- COMPTE_RENDU.md écrit. MISSION FINIE (tout est dans le CR).
