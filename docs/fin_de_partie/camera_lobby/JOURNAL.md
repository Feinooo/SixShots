# JOURNAL — caméra du lobby

## Étape 1 (lecture) — fait
- Contrat commun lu. Clip analysé (planches ffmpeg dans le scratchpad) : après la fermeture du menu CAISSES, caméra au
  zoom max (20), tournée contre un mur / vers le bas : elle traverse le mur (face interne crème puis dos marron des
  meshes), sort DEHORS et on voit le DESSOUS du bâtiment (dalle de terrazzo vue d'en bas), le ciel, les montagnes peintes
  et l'aurore, puis (à 0:28) le retour d'un coup dans le lobby.
- Cause trouvée (mesures Studio, lecture seule) : tous les meshes VISIBLES de MapLobby_v5 ont CanCollide = false et
  CanQuery = false ; les seules collisions (dossier Collisions, 163 pièces) sont INVISIBLES (Transparency = 1). Le « Popper »
  par défaut de Roblox (caméra) ne compte comme obstacle qu'une pièce avec Transparency < 0,25 ET CanCollide = true :
  aucune pièce du lobby ne l'est -> la caméra traverse murs, sol et dôme.
- Zoom max = 20 (StarterPlayer.CameraMaxZoomDistance posé par ArenaServer l.347). Caméra du lobby = caméra Custom de
  Roblox (ArenaMenu la remet en Custom). Scriptable : Vitrine (VitrineOuverte), Ouverture/OuvertureScene (OuvertureCaisse),
  ArenaJeu en match (EnArene).

## Étape 2 (mesures du lobby, Studio en lecture seule) — fait
- Lobby = `ServerStorage.MapLobby_v5` cloné par LobbyMonde en `workspace.Lobby` (pivot = CONFIG.PARC = (0, 400, -3000),
  rotation identité ; attribut VersionLobby = 5). Dossiers Visuel / Collisions (163 BaseParts invisibles, CanCollide et
  CanQuery vrais, groupe Default) / Marqueurs. StreamingEnabled mais tout le lobby tient dans le rayon de streaming.
- Enceinte (repère lobby, origine = centre du sol, 0 deg = nord = -Z) : mur intérieur à 43,0 (flancs du portail) ... 56,1
  (niches Boutique et Inventaire), typiquement 48 ; murs de 0 à 20 de haut ; anneau « Col_Dome_Mur_* » de 19,5 à 58 et
  « Col_Dome_Couvercle » (y 55-58) : coque FERMÉE. Sol : dessus à y = 0 (dalle), rond central à 1,0, fontaine 0,74,
  estrade du podium 2,9. Visuel : bandeau vitré y 20-26 (montre volontairement le ciel), dessous de la couronne 25,55,
  coupole au-dessus (lanternes suspendues à partir de y = 30,7).
- Fermeture vérifiée : 5 997 rayons aléatoires depuis l'intérieur (y 1,5-40) + 64 763 rayons depuis l'épaisseur des
  murs : 0 fuite (les cales « Wedge » et cylindres sont approchés par des boîtes dans mon banc d'essai).
- Autres scripts qui touchent la caméra (lecture seule) : Vitrine (Scriptable, VitrineOuverte), Ouverture / OuvertureScene
  (Scriptable, OuvertureCaisse), ArenaMenu (remet Custom + FOV 70 au lobby), ArenaJeu (Scriptable en match), Glisse (FOV
  seulement). Tous les autres modules ClientLobby ne font que LIRE la caméra (vérifié par grep : aucun CameraType /
  CameraSubject / CameraMaxZoom hors ceux-là).

## Étape 3 (choix de la solution) — fait
Options écartées :
- Rendre les pièces visibles « CanCollide + Transparency < 0,25 » : impossible (le décor est visible ET non solide
  exprès ; ça toucherait à tout le lobby v5 et aux collisions des joueurs).
- Pièces invisibles réservées à la caméra : le Popper de Roblox ignore les pièces invisibles (Transparency >= 0,25) ;
  il faudrait des pièces visibles... donc rien de plus simple.
- Spherecast / Blockcast : les tirs de forme ignorent les pièces qu'ils chevauchent au départ (doc Roblox) : un perso
  collé au mur laisserait passer la caméra.
- Baisser le zoom max : ne résout rien (on peut tourner contre un mur à n'importe quel zoom) et change le jeu.
Choix : un « Popper maison » après la caméra de Roblox (module client CameraLobby, étape de rendu Camera + 4), à 3
couches (5 rayons sur la liste blanche workspace.Lobby.Collisions / enveloppe de secours sans pièces / filet « position
saine »), actif seulement au lobby. Détail dans le haut du module et dans COMPTE_RENDU.md.

## Étape 4 (module + bancs d'essai hors Play) — fait
Banc d'essai = vraies 163 pièces de Collisions lues dans Studio, tirs de rayons simulés (OBB), « oracle » indépendant
(polygone d'enceinte mesuré au degré, y entre 1 et 24,5, pas dans une pièce, trajet foyer -> caméra sans collision).
- Balayage 1 (DECALAGE 0,5) : 5 310 configs ; 1 écart (caméra à 0,3 d'un mur sur une vue très plongeante rasante) ->
  décalage des rayons passé à 0,7.
- Balayage 2 (DECALAGE 0,7) : 59 positions (36 le long des murs à 2 studs, 30 au hasard) x 18 caps x 5 hauteurs x zoom
  20 et 12 : 10 620 configs, 0 écart, 0 déclenchement du filet.
- Filet seul (couches 1 et 2 aveuglées) : au début 49 / 306 « sauvetages » laissaient la caméra dans l'épaisseur d'un mur
  composé -> ajout du test exact « pas dans une pièce de collision » (bloc / cylindre / sphère, marge 0,1) ; après :
  382 configs, 0 caméra dans une pièce, 0 dehors.
- Fluidité (orbite 90 deg/s) : au début jusqu'à 90 studs/s au retour -> SORTIE 5 et plafond 45 studs/s (0,75 stud par
  image). Le rapprochement reste INSTANTANÉ (sinon on verrait l'envers du mur) : jusqu'à ~14 studs en une image quand
  le rayon passe l'arête d'un mur (comme le Popper de Roblox).
- TEST_CAMERA_LOBBY.lua validé hors Play sur le faux monde : 47 positions x 126 configs = 5 922 configs + 630 (foyer
  haut) : 0 défaut, retour max 45 studs/s, RESULTAT : PASS. La table d'enceinte du script est vérifiée par somme de
  contrôle (360 valeurs, 43,0 à 56,1).
- Fichier compilé avec `loadstring` dans Studio (cœur + colle) : OK.
- NON testé : rien n'a pu tourner en Play (règle du contrat : Studio en lecture seule, pas de Play). Les appels réels
  `workspace:Raycast` / `GetPartBoundsInRadius` et l'ordre des étapes de rendu sont à vérifier par le pilote avec
  TEST_CAMERA_LOBBY.lua (parties A-D) et à l'oeil.

## Étape 5 (livraison) — fait
Livrés : CameraLobby.lua, PATCH.md (1 ligne dans ClientLobby.client.lua), TEST_CAMERA_LOBBY.lua, COMPTE_RENDU.md. Aucun
texte affiché : pas de TEXTES.md.
