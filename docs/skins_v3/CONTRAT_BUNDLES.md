# Les bundles au lobby et dans la boutique (2027-01-02)

Demande du user, mot pour mot : « Je veux que les bundles soient visibles dans le lobby où, lorsque l'on clique sur la touche
interagir, ça nous montre le bundle. Pour les PC et console c'est une touche, pour les téléphones il faut juste cliquer dessus, et
sinon pour les PC ils peuvent aussi cliquer dessus avec leur souris. Je veux aussi qu'il soit possible de l'acheter dans la boutique
et je veux qu'il ait un prix en Robux. »

Les 3 bundles (un Sheriff + son couteau) : ANDROMEDA (MYTHIC, galaxie, 249 R$), SWITCHBACK (LEGENDARY, acier, 149 R$), BLACKTHORN
(EPIC, Bowie, 79 R$). Ils sortent aussi des caisses, une moitié à la fois.

## 1. Ce que le pilote a déjà écrit (ne pas refaire)
- `LobbyCommun.C.BUNDLES` : liste ordonnée `{ id, sheriff, couteau, rarete, nom (MAJUSCULES), robux, produit, cle = "BUNDLE_<id>", ordre }`,
  `C.BUNDLE[id]`, produits `type = "bundle"` (`bundle = id`) dans `C.PRODUITS`.
- Serveur : action `AcheterBundle` (id) qui vérifie tout et ouvre la fenêtre d'achat Roblox ; le reçu donne les deux objets puis envoie
  l'événement `achat` avec ses `lignes` (`{ t = "objet", id, doublon, garde, n }`), comme les autres achats.
- Client `Etat.lua` : `Et.bundles()` (bundles montrables à CE joueur, dans l'ordre), `Et.moities(b)` -> aSheriff, aCouteau,
  `Et.produitVisible("BUNDLE_x")` (faux s'il a les deux), `Et.prixRobux(cle)`, `Et.acheter(cle)` (passe par AcheterBundle).
- Avant la date de sortie (vendredi 8 janvier 2027, 18 h à Paris) un joueur normal ne voit RIEN : `Et.bundles()` est vide, donc pas de
  stand, pas d'onglet. Ils apparaissent dans la seconde quand la date passe (`Et.surChange`), sans se reconnecter.

## 2. Le stand (modèle 3D) : `blender/lobby/stand_bundles/`
- Place : X = -15, Z = 29 du centre du lobby, tourné vers le centre (le pendant du stand FREE CRATE, entre la fontaine et les
  classements). Au plus 12,5 studs de large, 5 de profondeur, 7,5 de haut.
- DA du lobby v5 (docs/lobby_v5/DA.md, « salon d'hiver » : blanc, graphite, champagne, LED fines), de la même famille que
  `blender/lobby/stand_amis/` : mêmes outils, mêmes matières, même façon d'exporter.
- Une estrade basse en arc, TROIS socles ronds (celui du milieu un peu plus haut et plus avancé), un fond graphite avec bandeau de titre.
- Pièces exportées (noms exacts, repère du stand : origine au sol, face avant vers -Z de Roblox) :
  `Stand_Bundles` (le corps texturé), `Neon_Led` (filets champagne fixes), `Neon_Socle_1`, `Neon_Socle_2`, `Neon_Socle_3` (l'anneau de
  chaque socle : le code le colore à la rareté), `Panneau_Titre` (plan du bandeau), `Plaque_1..3` (plan incliné devant chaque socle :
  nom, rareté, prix), et les repères `Marqueur_Arme_1..3` (centre de l'arme qui flotte), `Marqueur_Origine`.
  1 = le socle du MILIEU, 2 = à gauche vu de face, 3 = à droite vu de face.
- `fiche.json` : tailles, collisions simples (boîtes : centre, taille, rotation), budget, textures. Moins de 9 000 triangles en tout,
  une seule planche de textures 1024.
- Dans le jeu : `ReplicatedStorage.StandBundles` (Model, installé par le pilote) et le marqueur
  `workspace.Lobby.Marqueurs.Stand_Bundles` (Part invisible, au sol, face avant vers le centre).

## 3. Le client : `src/StarterPlayerScripts/ClientLobby/Bundles.lua` (nouveau) + la boutique
### Le stand
- Posé CHEZ CE JOUEUR seulement (collisions comprises) quand `Et.bundles()` n'est pas vide, retiré sinon ; rien en match (`ctx.surMode`).
- Sur chaque socle : le vrai Sheriff et le vrai couteau du bundle, en grand, qui flottent et tournent lentement (le couteau sous le
  Sheriff ou croisé avec lui : lisible de loin), à la façon des présentoirs de Monde.lua (copie décor, peinture des couleurs, pièces
  animées si c'est simple), halo et LED à la couleur de la rareté, plaque : nom, rareté, prix avec l'icône Robux, ou OWNED.
- INTERAGIR : une `ProximityPrompt` par socle (touche E au clavier, bouton X à la manette), toucher l'invite au téléphone
  (`ClickablePrompt`), ET un clic de souris ou un toucher directement sur le socle ou l'arme (ClickDetector, contour au survol). Texte de
  l'invite traduit (module `ReplicatedStorage.Traduction` : l'invite par défaut de Roblox est dans CoreGui, notre traduction ne
  l'atteint pas), lisible au téléphone.
- Jamais pendant une ouverture de caisse, un vote, un échange, une fête (mêmes gardes que `ouvrirVitrine` de Monde.lua).
### L'écran BUNDLE (panneau `bundles`, `ctx.ouvrir("bundles", { id = "Andromeda" })`)
- Les deux armes en 3D en grand, nom, rareté, « SHERIFF + KNIFE », passer d'un bundle à l'autre (flèches ou vignettes), boutons VIEW sur
  chaque arme (ouvre `Vitrine`, retour à cet écran), gros bouton d'achat avec le prix (ou OWNED), et les caisses où il sort aussi.
- HONNÊTE, avant l'achat : s'il a déjà une moitié, on lui dit qu'il en recevra une deuxième, à échanger ou à vendre. Rien de faux :
  pas de fausse promotion, pas de prix barré, pas de compte à rebours inventé, aucun avantage en combat promis.
- PC, téléphone (tout tient à l'écran, doigts : 44 px au moins), manette (sélection, B pour fermer) comme les autres panneaux.
### La boutique
- Un onglet BUNDLES dans le rail (module Boutique / BoutiquePages), caché quand `Et.bundles()` est vide, avec une belle carte par bundle
  (les deux armes en 3D, rareté, prix, acheter, détails -> l'écran BUNDLE). Et une place dans FEATURED si la bannière s'y prête.
- L'écran THANK YOU doit bien montrer les deux objets reçus.
### Textes
- Tout texte affiché est en anglais dans le code et doit exister dans les dictionnaires : livrer la liste exacte des textes NOUVEAUX
  (avec contexte) dans `docs/skins_v3/bundles/TEXTES.md` ; réutiliser d'abord les textes qui existent déjà
  (`src/ReplicatedStorage/Traductions/fr.lua`).
