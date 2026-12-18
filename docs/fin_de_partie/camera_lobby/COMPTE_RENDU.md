# COMPTE RENDU — caméra du lobby (2026-12-18)

Demande du user : « quand je dézoome ma caméra, je peux voir en dehors du lobby ». Où qu'on soit dans le lobby, quel que
soit le zoom ou l'angle : la caméra reste à l'intérieur, jamais le dehors, le dessous ni l'envers du décor.

**Statut : module livré et validé HORS PLAY (banc d'essai sur les 163 vraies collisions, 0 défaut). Rien n'a tourné en Play
(règle du contrat) : le pilote doit lancer `TEST_CAMERA_LOBBY.lua` et regarder les positions ci-dessous.**

## 1. Cause (trouvée dans le clip + mesures Studio)
- Clip (13-22 s) : après la fermeture du menu des caisses, caméra au zoom max (20), tournée contre un mur et vers le bas :
  elle traverse le mur, sort, et montre le dessous du bâtiment, le ciel, les montagnes peintes.
- Tous les meshes VISIBLES de `MapLobby_v5` ont `CanCollide = false` et `CanQuery = false`. Les seules collisions
  (`workspace.Lobby.Collisions`, 163 pièces : murs, sol, anneau du dôme, couvercle) sont INVISIBLES (`Transparency = 1`).
  Le « Popper » de la caméra de Roblox ne tient pour obstacle qu'une pièce `Transparency < 0,25` ET `CanCollide` : il ne voit
  donc rien, et la caméra traverse murs, sol et dôme. (Le lobby flotte à y = 400 : dehors = vide et ciel.)
- Le zoom max est 20 (`ArenaServer` l.347). Le lobby v5 est une coque fermée (vérifié : 0 fuite sur ~70 000 rayons).

## 2. Livré (dossier `docs/fin_de_partie/camera_lobby/`)
| Fichier | Rôle |
|---|---|
| `CameraLobby.lua` | le module (ModuleScript `CameraLobby`, enfant de `StarterPlayerScripts.ClientLobby`) |
| `PATCH.md` | 1 ligne à changer dans `ClientLobby.client.lua` (ajouter `"CameraLobby"` à la liste `ORDRE`) |
| `TEST_CAMERA_LOBBY.lua` | script de test du pilote (execute_luau, Client, en Play) : parties A-D, résultat PASS / FAIL |
| `JOURNAL.md`, `CONTRAT.md` | suivi / copie de la demande |
Pas de `TEXTES.md` : le module n'affiche aucun texte (seulement des `warn` console en cas d'anomalie).

## 3. Ordre d'installation
1. Copier `CameraLobby.lua` vers `src/StarterPlayerScripts/ClientLobby/CameraLobby.lua` (ModuleScript sous le LocalScript
   `ClientLobby` dans Studio).
2. Appliquer `PATCH.md` à `src/StarterPlayerScripts/ClientLobby.client.lua` (une seule ligne, l.79).
3. Play, aller au lobby, exécuter `TEST_CAMERA_LOBBY.lua` en datamodel Client (voir §5), puis regarder à l'oeil (§6).

## 4. Comment ça marche (et pourquoi ce choix)
Un « Popper maison » : étape de rendu `SixShotsCameraLobby` à `RenderPriority.Camera + 4` (APRÈS la caméra de Roblox, la
vitrine (Camera + 3) et `ArenaMenuCamera` (Camera + 2)). La caméra de Roblox calcule tout comme avant (zoom, souris, tactile) ;
le module raccourcit seulement le trajet foyer (tête) -> caméra, SANS changer l'orientation (la caméra de Roblox relit son
propre CFrame, donc le sens de la vue reste celui du joueur). Trois couches :
1. **Occlusion** : 5 rayons (un central + 4 décalés de 0,7) du foyer vers la caméra, filtre « liste blanche » =
   `workspace.Lobby.Collisions` seulement (ni perso, ni autres joueurs, ni décor), marge 0,8 devant la surface.
2. **Enveloppe de secours** (calcul pur) : y entre 1,2 et 24,0 (la couronne du dôme est à 25,55), rayon < 56,5 (murs les plus
   profonds : niches Boutique / Inventaire à 56,1).
3. **Filet « position saine »** : la position finale doit (a) ne laisser s'échapper AUCUN de 14 rayons de 400 studs (donc
   enfermée : ni dehors, ni sous le sol, ni dans l'épaisseur d'un mur) et (b) n'être dans aucune pièce de collision
   (test exact bloc / cylindre à 0,1). Sinon retour vers la tête jusqu'au dernier point sain. Ne s'arme que si
   `Collisions` a ≥ 120 pièces chargées (aucun faux positif pendant le streaming) et si le foyer est lui-même sain.
- Confort : rapprochement INSTANTANÉ (sinon on verrait l'envers du mur ; c'est le comportement du Popper de Roblox),
  retour DOUX (~0,3 s, 45 studs/s au plus). Sans obstacle le module ne change rien du tout.
- Quand il agit : `ReplicatedStorage.LobbyMonde` vrai, joueur pas `EnArene`, caméra `Custom` qui suit le Humanoid du perso,
  `VitrineOuverte` et `OuvertureCaisse` faux, lobby v5 posé (attribut `VersionLobby` >= 5, repère contrôlé sur `Col_pierre`).
  Hors de ces cas il ne touche à rien : vue FPS des matchs, vitrine, ouverture des caisses (caméras Scriptable) intactes.
- Mobile : même caméra Roblox (pouce / pincement), 19 rayons + 1 requête de volume par image, aucune allocation notable.
- Écartés : rendre les pièces visibles solides (toucherait au décor v5 et aux collisions des joueurs) ; Spherecast / Blockcast
  (les tirs de forme ignorent les pièces qu'ils chevauchent au départ : un perso collé au mur laisserait passer la caméra) ;
  baisser le zoom max (n'empêche pas de tourner contre un mur, et change le jeu).
- Le bandeau vitré (y 20-26) montre le ciel VOLONTAIREMENT (v5) : depuis l'intérieur on le voit aussi avec la caméra normale ;
  ce n'est pas le « dehors » du clip. Aucun décor du lobby n'est ajouté, retiré ni déplacé.

## 5. Test automatique (Play, Client)
Joueur au lobby, vitrine et caisses fermées : coller `TEST_CAMERA_LOBBY.lua` dans `execute_luau` (datamodel Client).
- **A** : 47 positions x 18 caps x 7 hauteurs de vue (-80 à +80), zoom 20 = 5 922 configs, vrais rayons : caméra dans
  l'enceinte (< mur - 0,2), y entre 1,0 et 24,5, hors de toute pièce, trajet foyer -> caméra sans collision. Attendu : 0 défaut,
  « filet déclenché 0 » (si > 0 : info, pas échec ; le filet a rattrapé quelque chose, noter la position).
- **B** : foyer haut (saut, y + 11,7), 5 positions x 18 caps x 7 hauteurs. Attendu 0 défaut.
- **C** : orbite continue 90 deg/s près des murs : retour max <= 45 studs/s.
- **D** (de bout en bout, vraie caméra) : téléporte le perso sur 12 cas, impose zoom 20 + une direction de vue, mesure
  `workspace.CurrentCamera`. Les 4 premiers cas sont d'abord joués module COUPÉ (`ReplicatedStorage:SetAttribute("CameraLobbyOff", true)`)
  pour reproduire le bug d'origine (« DEHORS / invalide ... bug d'origine reproduit »), puis module actif (attendu « ok »).
  Le script restaure le zoom, l'attribut et la position du perso. Pour couper la partie D : `E2E = false` en tête de script.
- Résultat attendu : dernière ligne `RESULTAT : PASS`. Hors Play (faux monde, mêmes 163 pièces) le script donne déjà PASS.
- Compteurs utiles : attributs du joueur `CamLobbyFiletN` (nombre de fois où le filet 3 a agi) et `CamLobbyFiletPos` (dernière
  position, repère lobby) ; `warn("[CAMERA LOBBY] filet de secours ...")` (3 fois max).

## 6. Positions à regarder à l'oeil (repère lobby : x, z ; monde = (x, 400 + y, -3000 + z))
Téléportation depuis la ligne de commande Client :
`local p = workspace.Lobby:GetPivot() * CFrame.new(X, 4, Z); game.Players.LocalPlayer.Character.HumanoidRootPart.CFrame = p`
(pour « PODIUM dessus » mettre y = 7). Zoom au max (molette / pincement). Pour CHAQUE position : tourner à 360° à trois
hauteurs (vue plongeante, horizon, vue vers le haut), puis marcher vers le mur en regardant vers le centre et tourner
encore. Attendu : jamais le ciel peint / les montagnes / l'aurore, jamais le dessous (dalle vue d'en bas), jamais le dos
marron des meshes ni un trou noir ; le mur est vu de l'intérieur. Quand la caméra se rapproche trop (perso collé au mur),
elle vient près de la tête et le perso devient transparent (comportement normal de Roblox) : pas de saut en dehors.

| # | Position | (x, z) | À regarder |
|---|---|---|---|
| 1 | Pan Jouer / portail PLAY (flanc O) | -4, -48 | le fond du couloir du portail, les flancs étroits (mur à 43) |
| 2 | Flanc E du portail | 4, -48 | idem |
| 3 | Devant le portail PLAY | 0, -38 | caméra vers le portail puis vers le centre |
| 4 | Dans le couloir du portail | 0, -46 ; 3, -46 ; -3, -46 | mur du fond, plafond du couloir (vue haute) |
| 5 | Alcôve RANKED (Classe) | 31, -33 | le renfoncement (mur à 53), les deux angles (bearing 41-45) |
| 6 | Pan Passe | 45, -13 | mur est |
| 7 | Niche BOUTIQUE (coin) + devant la boutique | 47, 0 ; 45, 9 ; 44, 10 | niche profonde (mur à 55-56), vitrage `Col_Boutique` |
| 8 | Angle boutique / podium | 43, 17 | coin rentrant (mur à 55,5 puis 48,6) |
| 9 | Podium : pied, dessus, devant | 35, 33 ; 37, 30 (y = 7) ; 35, 27 | sous la barre du podium (collision y 17-20) : vue vers le haut |
| 10 | Angle sud-est | 36, 35 | coin du pan Podium |
| 11 | Leaderboards sud (T_Classe, T_Kills, T_Serie, T_Victoires, T_SuiteVictoires) | 24, 40 ; 9, 46 ; -2, 46 ; -9, 46 ; -24, 40 | le mur sud (48), plus la vue plongeante : jamais le dehors derrière les écrans |
| 12 | Coins entre les leaderboards | 17, 44 ; 8, 46 ; -8, 46 ; -17, 44 | angles à 48,4 |
| 13 | Fontaine | -33, 27 ; -36, 28 | vasque (sol 0,74), mur sud-ouest, vue vers le bas |
| 14 | Coin sud-ouest | -30, 37 ; -41, 24 | angle 219 / 240 |
| 15 | Niche INVENTAIRE | -43, 21 ; -47, 5 ; -46, 9 | niche (mur à 55,3-56,1), vitrage `Col_verre` |
| 16 | CAISSES ouest (le lieu du clip) | -46, -16 ; -49, -8 ; -48, -2 | mur ouest (54) : reproduire le clip : fermer le menu des caisses, zoom max, tourner contre le mur, vue vers le bas |
| 17 | Arbre de Noël / stands caisses | -31, -24 (à 7 de l'arbre `Col_Noel_Sapin`, cylindre r 4,5 puis cône r 9,4) ; -27, -42 | vue vers le haut (le cône bloque), vue vers le mur nord-ouest |
| 18 | Entre-pans | 13, -41 ; 22, -42 ; 40, -27 ; 48, -2 ; 42, 27 ; -17, -41 | murs rentrants / saillants |
| 19 | Centre (estrade) | 0, 0 | tourner à 360°, vue vers le haut (plafond limité à y 24 : sous la couronne), vue vers le bas (sol) |
| 20 | Sous le dôme, mur sud | 0, 40 ; -20, -5 | coupole : jamais l'extérieur |
| 21 | Saut (apex) | n'importe où | sauter en regardant vers le haut puis vers le bas : la caméra ne perce ni le plafond ni le sol |
| 22 | Glissade / slide au lobby | tout le lobby | la caméra reste dedans pendant la glissade (le FOV bouge, la position non) |

Tests de non-régression (rien ne doit changer) :
- Entrer en match : la vue FPS est exactement la même ; `joueur:GetAttribute("CamLobbyFiletN")` reste nil, aucun `warn`.
- Retour au lobby après un match : la caméra du lobby est de nouveau tenue à l'intérieur (état remis à zéro).
- Vitrine ouverte / ouverture de caisse / podium : les caméras Scriptable fonctionnent comme avant (le module se met en retrait
  tant que `VitrineOuverte` / `OuvertureCaisse` sont vrais et que la caméra n'est pas `Custom`) ; après fermeture, retour à la
  caméra normale tenue à l'intérieur (c'est justement le cas du clip).
- Mobile : Device Simulator en mode tactile, pincement pour le zoom, glisser pour tourner, mêmes positions.
- Comparaison avant / après : `ReplicatedStorage:SetAttribute("CameraLobbyOff", true)` coupe le module, la caméra de Roblox seule
  retraverse les murs (bug d'origine) ; remettre à `nil` pour réactiver.

## 7. Résultats des essais hors Play
- 10 620 configs (59 positions dont 36 à 2 studs des murs, 18 caps, 5 hauteurs, zoom 20 et 12) : 0 défaut, 0 filet.
- 5 922 + 630 configs du script de test : 0 défaut, PASS ; retour max 45 studs/s ; rapprochement instantané max ~14 studs en une
  image (arête de mur franchie pendant une orbite rapide).
- Filet seul (couches 1 et 2 aveuglées volontairement) : 382 configs, 0 caméra dans une pièce, 0 dehors.
- Distance foyer-caméra au zoom 20 (positions surtout à 2 studs des murs) : médiane 7 studs, 22 % des configs au zoom complet ;
  25 % des configs collées (< 2 studs) : ce sont les vues FACE au mur depuis un perso qui le touche, inévitable.
- Les murs « Wedge » et cylindres du banc d'essai sont approchés par des boîtes : seule la vérification en Play (vrais rayons
  et `GetPartBoundsInRadius`) tranche, d'où `TEST_CAMERA_LOBBY.lua`.

## 8. Risques et points à surveiller
1. **Pas testé en Play** : ordre des étapes de rendu (Camera + 4 doit passer après la caméra de Roblox) et rayons réels ; si la
   caméra tremble ou clignote en Play, régler la priorité (`Camera.Value + 4` dans `M.init`) et me le dire.
2. Retours de caméra : instantanés vers le perso, quelques studs d'un coup quand la vue passe l'arête d'un mur. C'est voulu (même
   principe que le Popper de Roblox) ; l'adoucir exposerait l'envers du mur pendant 1-2 images.
3. Constantes liées au lobby v5 (`Y_MAX 24`, `RAYON_MAX 56,5`, volume `y -6..30`) : si le lobby change de forme, les couches 1 et 3
   (calculées sur les vraies collisions) s'adaptent seules ; la 2 est à recaler. Le module refuse de tourner si `VersionLobby < 5`
   ou si le sol n'est pas au repère attendu (un `warn` le dit).
4. Le perso très collé à un mur : la caméra est quasiment en vue FPS (perso transparent) ; normal.
5. Streaming : le filet attend 120 pièces de `Collisions` ; avant, seules les couches 1 et 2 agissent (pas de pop parasite).
6. Coût : 19 rayons + 1 requête de volume par image au lobby seulement (rien en match).
7. La partie D de `TEST_CAMERA_LOBBY.lua` téléporte le perso devant plusieurs zones (alcôve RANKED, boutique, podium...) : si une
   zone affiche un panneau ou une invite, c'est sans conséquence ; le script remet le perso où il était à la fin. En cas de
   gêne : `E2E = false`.

## 9. Retour arrière
Retirer `"CameraLobby"` de `ORDRE` dans `ClientLobby.client.lua`, ou `ACTIF = false` dans le bloc `R` du module.
