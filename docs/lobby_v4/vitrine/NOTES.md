# VITRINE D'ARMES — notes détaillées (agent VITRINE, LOBBY v4, 2026-12-12)

## 1. Architecture et pourquoi
- **Le code du match est appelé, jamais copié.** ArenaJeu s'inscrit à la fin de son chargement dans un petit module
  partagé, `ReplicatedStorage.ServiceVitrine` (`service.jeu = { S, GESTES, CFG, REG, animsSkins, modeles, jouerGeste,
  construireVue, detruireVue, equiper, desequiper, inspecter, tirer, couteau, jouerSon, jouerSonKill, gesteBloque }`),
  Finishers.client.lua aussi (`service.finishers = { lancer, arreter, actif, nombre }`). Tout est rangé dans un
  `task.spawn` : aucun `local` de plus au niveau d'ArenaJeu (limite des 200 registres).
- **Un drapeau, `S.vitrine = { camCF }`**, rend la vue FPS d'ArenaJeu active hors de l'arène : construireVue, la boucle
  de rendu (bras, arme, gestes, sons, effets des skins, kick du kill), `tirer()` et `couteau()` tournent comme en match,
  mais SANS réseau ni test de touché, la caméra est posée sur `camCF`, le perso du lobby n'est ni caché ni déplacé.
  En match, `S.vitrine` vaut toujours nil : les 17 blocs ne changent rien.
- **Deux modes dans Vitrine.lua** :
  - « plateau » : la copie du modèle du match (`ArenaModeles.Sheriff_<id>` / `Knife_<id>`), ancrée, dans le workspace
    (pas de ViewportFrame : PBR, néons et particules justes), déplacée par `workspace:BulkMoveTo` à chaque image ;
    caméra Scriptable à 32 degrés, l'arme un peu à droite (les boutons sont à gauche), tourne seule après 2,5 s.
    RGX : son écran compteur est construit par AnimsSkins (`construireCompteur` / `syncCompteur`), avec ses kills à vie.
  - « fps » : un bouton d'aperçu bascule (fondu noir de 0,08 s) dans la vue FPS d'ArenaJeu, oeil à 4,55 studs (comme en
    match), face à un mannequin. Quand plus rien ne se joue (geste, inspection, recharge, coup, finisher), retour au
    plateau 0,9 s après, en fondu.
- **Scène privée** à (-4200, 2600, -4200), locale au client, rangée dans `workspace.ArenaCartes` (les finishers y
  cherchent le sol par rayons « Include ») ; détruite à la fermeture.
- **Mannequin** : copie locale de `ReplicatedStorage.MannequinVitrine` (patch ArenaServer) ou, à défaut, de l'avatar du
  joueur dépouillé (habits, accessoires, scripts) et recoloré. Vivant : la balle visuelle le touche (giclée). Au kill,
  comme `lancerFinisher` du serveur : tout ancré, CanQuery / CanCollide / CanTouch = false, groupe ArenaFantome.
- **Finisher** : même choix que le serveur (attribut `Finisher` du modèle, sinon Wing_Left = Gaia, Reservoir_Verre_G =
  Eau, sinon RGX ; couteau : `Profil == "Hollyquill"` -> CouteauHollyquill, sinon Couteau ; couleur = AccentRGX),
  tueur = joueur local, `posTueur` = oeil - 1,55 (le HumanoidRootPart, comme le serveur). Version spéciale 5+ : le
  seuil est lu dans le module (`SERIE_SPECIAL` de FinisherEau / FinisherHollyquill / FinisherWyrmfire).
- **Sécurité** : à l'ouverture, les champs de `S` touchés (liste `CLES_ETAT`) sont sauvés, puis rendus à la fermeture.
  Fermeture immédiate (sans rouvrir de menu) si : `EnArene`, `Pret`, mort, réapparition, autre panneau du lobby qui
  s'ouvre, mode match (`ctx.surMode`), et `appliquerMode` d'ArenaJeu (patch : `S.fermerVitrine` d'abord). Une erreur au
  milieu de l'ouverture referme tout proprement. Refusée hors lobby, en file (`Pret`), pour un lot, si le modèle manque.
- **Pendant la vitrine** : barre du lobby cachée (`ctx.gui.Enabled`), contrôles du perso coupés, `UIOuverte` = true
  (la glissade et les menus se tiennent), `VitrineOuverte` = true (ArenaMenu laisse la caméra). Tout est rendu après.

## 2. Patchs, bloc par bloc
`ArenaJeu.client.lua.json` (dans l'ordre) : 1 construireVue accepte `S.vitrine` ; 2-3 tirer : porte + pas de
testerTir / RE.Tir en vitrine ; 4-5 couteau : porte + pas de coupTest / RE.Couteau ; 6 recharge -> `S.debutRecharge` ;
7 RE.Touche -> `S.reactionTouche` ; 8 coupe du finisher du couteau -> `S.coupeFinisher(modele, recu)` (le remote
l'appelle 0,30 s après, comme avant) ; 9 appliquerMode ferme la vitrine d'abord ; 10 boucle de rendu active en
vitrine ; 11 pas de HumanoidRootPart en vitrine (pas de déplacement) ; 12 souris libre ; 13 « au sol » ; 14 pas de
rotation à la souris ; 15 caméra = `S.vitrine.camCF` (+ secousse, kick du kill, caméra du geste, comme en match) ;
16 le perso du lobby n'est pas caché ; 17 inscription dans ServiceVitrine.
`Finishers.client.lua.json` : 1 bloc (lancerFinisher nommé + inscription). `ArenaMenu.client.lua.json` : 1 bloc.
`ClientLobby.client.lua.json` : 1 bloc. `ArenaServer.server.lua.json` : 1 bloc (mannequin).

## 3. Interface
- En haut à gauche : BACK, pastille de rareté + SHERIFF / KNIFE, nom, « où l'avoir ». En haut à droite : SHERIFF / KNIFE
  pour le bundle HOLLYQUILL. À gauche : PREVIEW (grille 2 colonnes : DRAW, INSPECT, SHOOT + RELOAD ou STRIKE, IDLE
  seulement s'il existe dans GESTES, FINISHER et FINISHER 5+ en or) puis KILL STREAK 1 à 5 (Sheriff). En bas : pastilles
  RGX (cadenas si pas à lui), aide « glisser ». En bas à droite : état + EQUIP / EQUIPPED / GET IT / LOCKED.
- Échelle : PC = min(X/1280, Y/720) dans [0,6 ; 1,25] ; tactile = min(X/960, Y/540) dans [0,6 ; 1,3], boutons de 60 px
  (44 px mini à 800 x 400). Petit écran : pastilles RGX en haut à droite. Échap / bouton B = BACK.
- Inventaire : clic sur une carte = vitrine (sans module Vitrine : simple choix, comme avant). BACK rouvre l'inventaire
  sur l'arme regardée en dernier. La carte RGX montre le RGX équipé, sinon celui choisi, sinon un possédé.

## 4. Plan de test en Play (ce qu'on doit voir ET entendre)
Ouvrir : inventaire -> clic sur la carte (ou l'extrait Luau). Pour CHAQUE arme : l'arme arrive en pivotant, grande,
canon à droite, fond / halo / nom en filigrane à la couleur de sa rareté ; glisser la tourne, molette zoome ; seule,
elle tourne après 2,5 s. Puis chaque bouton :
- **DRAW** : la sortie du match avec son son (Sheriff de base : sortieSheriff ; RGX : LEDs + son RGX ; Hollyquill :
  sortieSheriffHolly ; Wyrmfire : le dragon se dresse ; couteau : lancer / rattraper ; couteau Hollyquill : le sien).
- **INSPECT** : inspection du skin (Sheriff : RGX / Eau / Holly / Wyrm / normale ; couteau : inspectionCouteau(Holly)).
- **SHOOT** (clics rapides = cadence du match) : tir, son, traînée, douille ; au 7e clic, recharge automatique.
- **RELOAD** : recharge complète 6 balles (2 s), sons de recharge (RGX : les siens).
- **STRIKE** (couteau) : coups 1, 2, 1... avec les swishs (Hollyquill : les siens).
- **IDLE / IDLE 2** : seulement Hollyquill (Ebroue, Barillet), Wyrmfire (Fume, Croc), couteau Classic (Roule),
  couteau Hollyquill (le sien). Les 5 de base, Gaia, RGX, Water Gun n'en ont pas en match (noms absents de GESTES).
- **FINISHER** : le mannequin apparaît (0,45 s), tir, giclée, son du kill 1, finisher du skin vu de face : 5 de base =
  Ragdoll ; Gaia = Gaia ; RGX = RGX (flux vers nous, couleur de la variante) ; Water Gun = Eau ; Wyrmfire =
  INCINÉRATION ; Hollyquill = le sien ; couteau Classic = Couteau + coupe horizontale 0,30 s après ; couteau
  Hollyquill = coupe givrée.
- **FINISHER 5+** (Water Gun = GEYSER, Wyrmfire = WYRM'S MAW, Hollyquill Sheriff, couteau Hollyquill = boîte à
  surprise) : la version spéciale, avec le son du 5e kill.
- **KILL STREAK 1..5** : son de série de ce rang (le 5e = le plus fort), animation de kill du skin (Basique, Eau,
  Holly, Wyrm, RGX : flash puis « overdrive » de l'écran au 5e), finisher de ce rang.
- Pastilles RGX : on passe d'une couleur à l'autre (fond, LEDs, flux du finisher changent) ; EQUIP sur une possédée.
- Changer d'arme ou cliquer un autre aperçu pendant un finisher : il s'arrête net, rien ne reste.
- **Sécurité** : pendant un finisher, lancer une partie (panneau admin F2) -> la vitrine se ferme, l'arène est normale
  (vue FPS, 6 balles, souris bloquée, aucun reste de scène). Mourir / réapparaître au lobby : la vitrine se ferme.
- **Mobile** (Device Simulator, 800 x 400 paysage) : tout lisible, glisser tourne, pincer zoome, boutons >= 44 px.

## 5. Extraits Luau (barre de commande, côté Client, en Play)
```lua
-- services inscrits ? (true true true)
local s = require(game.ReplicatedStorage.ServiceVitrine) print(s.jeu ~= nil, s.finishers ~= nil, s.vitrine ~= nil)
-- une arme, un aperçu
local V = require(game.ReplicatedStorage.ServiceVitrine).vitrine
V.ouvrir("WaterGun", { arme = "sheriff" }) task.wait(1.5) V.jouer("finisher5")
-- les 14 Sheriff, série de 5 (capture)
local V = require(game.ReplicatedStorage.ServiceVitrine).vitrine
for _, id in ipairs({ "Service", "Frontier", "Marshal", "Ironclad", "Tactical", "Gaia", "RGX_Green", "RGX_Crimson",
	"RGX_Cobalt", "RGX_Gold", "RGX_Violet", "WaterGun", "Wyrmfire", "Hollyquill" }) do
	V.ouvrir(id, { arme = "sheriff" }) task.wait(1.2) V.jouer("kill5") task.wait(6)
end
V.fermer()
-- les 2 couteaux
V.ouvrir("Service", { arme = "couteau" }) task.wait(1) V.jouer("finisher")
V.ouvrir("Hollyquill", { arme = "couteau" }) task.wait(1) V.jouer("finisher5")
-- après fermeture : rien ne reste (nil, Enum.CameraType.Custom, nil)
print(workspace:FindFirstChild("VitrineArmes", true), workspace.CurrentCamera.CameraType, game.Players.LocalPlayer:GetAttribute("VitrineOuverte"))
```

## 6. Choix faits sans pouvoir demander
- Clic sur une carte = vitrine directement (demande du user) ; EQUIP se fait aussi dans la vitrine.
- Le kill part 0,02 s après le tir (la balle visuelle touche le mannequin à l'image suivante : giclée), le finisher
  est immédiat ensuite. En match rien ne change.
- Pas de réticule / HUD de combat dans la vue FPS de la vitrine (comme les aperçus de Valorant) ; tous les sons y sont.
- Petite traîne possible : un son déjà lancé (1-2 s) peut finir après la fermeture.
- Limite connue : les attentes « Tour » / « Barillet » du Sheriff de base et « Lancer » du couteau sont appelées par le
  match mais n'existent pas dans GESTES : aucun bouton IDLE pour elles (rien à montrer).
