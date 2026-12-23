# Diagnostic : pourquoi des armes blanches ou sans texture (2026-12-23)

Lecture du code (disque du 2026-12-23) et de la documentation Roblox, plus les mesures en Play du pilote (§4). Je n'ai rien lancé dans
Studio moi-même. « À MESURER » = je ne sais pas, un script de `mesures/` répond.

## 1. En bref

1. **`PreloadAsync` ne fait rien pour nos armes.** Une `SurfaceAppearance` (SA) n'arrive que quand le moteur doit la dessiner. Toutes nos
   armes en portent : aucune n'est donc chargée d'avance, sauf la couleur équipée (`CouleursSkins.chauffer`).
2. **Le blanc vient de nos modèles.** Reckoning, Requiem, Wyrmfire, Dawnlotus et Water Gun ont été installés avec des pièces **blanches**, et
   (sauf Water Gun) des SA **opaques** : tant que la texture n'est pas là, on voit du blanc. Le serveur garde ce blanc (`CouleursFixes`).
   Les 72 couleurs, elles, ont une teinte d'attente.
3. **L'écran de chargement ne charge aucune arme** : 6 images d'interface, 1,5 s au plus. Sa barre suit des étapes fixes.
4. **Environ 50 paquets de textures sont refusés par Roblox en ce moment** (§4). Ça peut expliquer du retard ou une arme qui reste dans sa
   teinte ; du blanc seulement si un skin de base est dans la liste (mesure 01).
5. « 1 600 textures » est un malentendu : c'est le nombre d'**objets** SA. Il y a environ **122 textures d'armes différentes**.

## 2. Combien de textures

| Groupe | Armes | Cartes par arme | Partage |
|---|---|---|---|
| Sheriffs à modèle propre | 43 | couleur, métal, rugosité, normale (Water Gun : pas de normale ; Requiem et Wyrmfire : + émissif) | aucun entre skins |
| RGX et ses 4 couleurs | 5 | 4 | un seul modèle (`SheriffMesh`), une seule texture |
| Couteaux (base, Hollyquill) | 2 | 4 | tous les skins « revolver seul » ont le couteau de base |
| 72 couleurs à 10 Robux | 72 | **1 carte couleur à elles** (+ une carte métal pour quelques-unes) | normale, rugosité et presque toujours métal : ceux du skin de base |
| Lames des couleurs Hollyquill | 4 | 1 | idem |

- Total : 44 + 2 + 72 + 4 = **122 jeux de cartes**, soit à peu près 270 images. Cartes de 1024 px ; 2048 px pour RGX, Requiem, Wyrmfire,
  Dawnlotus, Reckoning, Mosquito, Hollyquill et son couteau (tailles des PNG du dépôt). 1024 px est déjà le maximum conseillé par Roblox pour un objet de 8 studs ;
  nos armes en font 2,3 ([fiche des textures](https://create.roblox.com/docs/art/modeling/texture-specifications)).
- **Mais le moteur ne télécharge pas ces images** : il fabrique et livre UN paquet par SA (`TexturePackContent`), toutes cartes comprises
  ([SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)). Une couleur a donc son paquet entier,
  même si 3 cartes sur 4 sont celles de la base.
- 1 615 SA dans la place, parce que chaque **pièce** (10 à 40 par arme) a la sienne. 3 934 côté client en Play : les copies d'`ArenaModeles`
  et des vitrines du lobby. **À MESURER (01, en premier)** : les 30 SA d'une arme partagent-elles un paquet, ou en ont-elles 30 ? Pour les
  couleurs, une seule SA est clonée partout (`CouleursSkins.habiller`), donc un seul paquet.

## 3. Ce que `PreloadAsync` fait vraiment

- Texte officiel ([ContentProvider, « Limitations »](https://create.roblox.com/docs/reference/engine/classes/ContentProvider)) : « SurfaceAppearance and
  MaterialVariant are not supported by PreloadAsync() because these objects rely on processed texture pack assets rather than directly loading
  individual textures. Calling it on a SurfaceAppearance instance will not do anything, but the associated textures will still be streamed in
  during runtime. »
- Images simples (`ImageLabel`, `Decal`, `TextureID`) : téléchargées et rangées dans le **cache disque** ; pas visibles, « the Engine may reduce
  memory consumption by unloading the textures after preloading them ». Donc disque oui, mémoire pas garantie.
- Maillages et sons : préchargés, avec une réponse par élément.
- `RequestQueueSize` : lisible, mais Roblox déconseille d'en faire une barre (elle monte et descend). `GetAssetFetchStatus(id)` : lisible ;
  « Failure » = « Subsequent attempts are likely to fail », « TimedOut » = un nouvel essai peut marcher
  ([AssetFetchStatus](https://create.roblox.com/docs/reference/engine/enums/AssetFetchStatus)).
- Sur le forum : même constat en [2023](https://devforum.roblox.com/t/preloadasync-does-not-preload-surfaceappearance-objects/2418435) ; un
  développeur mesure en 2026 qu'un [échec reste en cache toute la session](https://devforum.roblox.com/t/healthy-avatar-assets-fail-to-load-at-scale-fetch-failures-cached-permanently-64-track-overflow-sanitized-id-animation-errors/4837616)
  (pas confirmé par Roblox).
- Mémoire : le moteur commence par une version basse puis monte selon la mémoire, la distance et la place à l'écran, et il évacue seul
  ([guide](https://create.roblox.com/docs/performance-optimization/improve)). Relevé le 23 décembre en faisant défiler les 72 couleurs :
  150 Mo de textures avant, 147 après. La mémoire n'est donc sans doute pas le vrai danger ; le volume téléchargé, peut-être (mesure 05).

## 4. Les refus « No asset content representation found » (mesures du pilote)

**Qui affiche une nouvelle arme toutes les 8 à 10 s ? Les étagères de la boutique 3D du lobby.**
`ClientLobby/LobbyBoutique3D.lua:47` (`PERIODE_ARMES = 9`), choix à la ligne 793, pose dans `majObjets` (801). Les étagères D1 et D2
montrent les couleurs à vendre et avancent d'une case toutes les 9 s : une couleur jamais vue à chaque fois. L'arme de D2 passe en D1 et y
est refabriquée, donc redemandée. En 400 s : 400 / 9 = 44 nouvelles couleurs, plus celles de l'écran de la boutique (`DUREE_DIAPO = 5,5` s
par offre, une offre « couleur » par tour, ligne 387). Ça colle avec tes 50 identifiants. Le carrousel de `Monde.lua:129` (3 s) ne montre que
les skins possédés : ce n'est pas lui.

**Qui sont ces paquets ?** Créés le 23 vers 02:23-02:31. Le journal de la nuit note, à ce moment, la conversion de 53 textures de `SkinsSA`
de Opaque à Overlay ; une SA modifiée = un paquet neuf. Je pense donc que ce sont les couleurs converties. **Pas prouvé** : la mesure 01
donne le nom du skin de chaque identifiant.

**Peuvent-ils expliquer des armes blanches ou en retard ?**
- En retard : oui. Tant que le paquet n'est pas livré, la SA montre sa couleur d'attente ; 3 à 9 refus = autant de demandes perdues.
- Blanches : pas pour les 72 couleurs (Overlay + teinte `corps`, `CouleursSkins.lua:317`). Oui pour un skin de base dont le paquet serait refusé.
- Peut-être sans effet : la session d'avant a vu les armes s'afficher malgré ces messages. Le message dit que Roblox ne trouve pas la
  version demandée et n'a pas le droit de se rabattre sur la version de base ; il peut exister une autre demande qui réussit. Je n'ai
  trouvé aucune page officielle ni de forum avec ce texte exact. **À MESURER (06)** : elle relie chaque refus au délai vu à l'écran.
- Toujours refusés 5 h après : « Roblox finit de les préparer » devient peu probable. À vérifier aussi dans le vrai client, pas que dans Studio.

**Conséquence importante** : ne pas fabriquer d'autres paquets (ne pas convertir les skins de base en Overlay) tant qu'on ne sait pas si les
paquets neufs marchent. Ceux des skins de base sont anciens et bons.

## 5. Endroit par endroit

| Où | Fichier:ligne | Ce qui se passe aujourd'hui |
|---|---|---|
| Écran de chargement | `ReplicatedFirst/ChargementLangue.client.lua:1070-1087` | 6 images d'interface, 1,5 s ; `DUREE_MAX = 11`. Aucune arme. |
| Modèles de base | `ArenaServer.server.lua:771-783` (`CouleursFixes`) | garde la couleur du modèle : blanche pour les skins chers. Cause du blanc, partout ci-dessous. |
| Installateurs | `blender/reckoning/INSTALLATION_STUDIO.lua:40-49`, `requiem:64-73`, `wyrmfire:42`, `dawnlotus:40` | SA `Opaque` + pièce blanche ; `watergun_installer.lua:42` : pièce blanche. |
| Choix du Sheriff de départ | `ChoixDepart.lua:463` | 5 armes montrées juste après l'écran de chargement, jamais préparées : **la première chose que voit un débutant**. |
| Inventaire, héros | `Inventaire.lua:1205` → `Style.lua:915` | `ClearAllChildren()` puis tout est refait : l'ancienne arme disparaît avant que la nouvelle ait sa texture. |
| Inventaire, cartes ; caisses, passe, HUD, boutique | `Style.lua:915` (tous les appels) | les vues visibles chargent toutes ensemble, sans ordre. |
| Vitrine | `Vitrine.lua:455` (`chargerPlateau`) | vide le plateau, puis clone la nouvelle arme. |
| Ouverture de caisse | `OuvertureScene.lua:350` (`copierArme`) | l'objet gagné est cloné au moment de le montrer, alors que le serveur l'a dit plusieurs secondes avant. |
| Boutique 3D | `LobbyBoutique3D.lua:801` | voir §4. |
| En match, vue FPS | `ArenaJeu.client.lua:4389` (`construireVue`) | clone de l'arme ; seule une **couleur** équipée est préparée (`CouleursSkins.lua:392`), pas un skin de base. |
| En match, carte d'arme du HUD | `ArenaJeu.client.lua:2200` | idem. |
| Armes des autres et des bots | `ArenaServer.server.lua:1004` (`cloneArme`), 5247, 5460 | arrivent quand on les voit. Bots : skins de base tirés au sort (15 possibles). |
| Finishers | `Finishers.client.lua:749` ; `FinisherMosquito.lua:68`, `FinisherReckoning`, `FinisherDawnlotus` | l'hologramme retire les SA (pas de blanc) ; maillages et images d'un finisher cher chargés à la **première** utilisation. |

**Pièces unies** (néon, verre, laiton, eau peinte) : pas de SA, leur couleur est là tout de suite. **ViewportFrame** : pas de reflets, donc
une pièce de matière « Metal » y perd exprès sa SA et montre sa couleur (`Style.lua:932-940`) : si cette couleur est blanche, l'aperçu reste
blanc POUR TOUJOURS, même texture arrivée. La teinte d'attente corrige aussi ce cas.

## 6. Ce que le serveur envoie déjà

Rien à ajouter. `Economie.publier` (ligne 691) pose l'attribut « Lobby » : arme et couteau équipés (`eqS`, `eqK`), tout ce qu'il possède
(`inv`), choix de départ à faire (`st = false`). `ArenaServer:3464` pose « Skin » sur **chaque** joueur, visible de tous dès son entrée.
