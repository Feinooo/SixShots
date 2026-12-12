# Contrat : l'INTERFACE hors combat dans la DA d'Arène, « juste milieu » (mission LOBBY v2, 2026-12-12)

Le jeu « SixShot Revolvers » (FPS revolver + couteau sur Roblox, joué surtout par des ENFANTS, PC + téléphone tenu à
l'horizontale) a un lobby où l'on marche et des menus (v1 du 2026-12-11 : `docs/lobby/CONTRAT_UI.md`, modules dans
`src/StarterPlayerScripts/ClientLobby/`). Le user veut **toute l'interface hors combat dans la DA d'« Arène des
revolvers »** (le jeu Roblox qui nous inspire) et surtout **pas trop de choses partout sur l'écran** quand il ouvre un
menu : **un juste milieu**. Trois agents (UI-A, UI-B, UI-C) refont l'interface en même temps, chacun ses fichiers.
Le pilote (Opus) intègre, installe dans Studio, teste en Play et vous renvoie les problèmes avec des captures.

## 1. Lis d'abord
- Les images d'Arène : `C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\lobby_arene_27.3s.png`,
  `28.3s`, `29.6s` (leur lobby + HUD). Et leur HUD de match (même style de textes/panneaux) : extrais 2-3 images des
  clips `C:\Medal\Clips\Roblox\MedalTVRoblox20261204030747680.mp4` et `...20261207031240994.mp4` avec le ffmpeg de
  Medal (`C:\Users\User\AppData\Local\Medal\recorder-*\ffmpeg7.exe -ss 30 -i <clip> -frames:v 1 <png>`), dans ton
  dossier de travail du scratchpad (PAS dans le dépôt : le dépôt est public, jamais d'image d'Arène dedans).
- `docs/lobby/CONTRAT_UI.md` (contrat v1 : données `Et.etat` / `Et.global`, actions, événements, règles Roblox des
  objets aléatoires payants, règles Luau) — tout reste valable sauf ce que ce contrat change.
- Le code actuel : `src/StarterPlayerScripts/ClientLobby.client.lua` et `ClientLobby/*.lua`,
  `src/ReplicatedStorage/LobbyCommun.lua` (catalogue ; le pilote le modifie en même temps, voir §5).
- `docs/traduction/LISEZMOI.md` : le jeu est traduit par un système maison (clé = texte anglais affiché EXACT, `{1}`
  pour une variable). Tout nouveau texte affiché devra être traduit : **liste tes nouveaux textes anglais** dans ton
  compte rendu (le pilote les fait traduire). Écris des textes courts et stables (évite de coller des nombres dans les
  phrases : « OPENS IN » + un compteur à part est mieux que « OPENS IN 9 DAYS » collé).

## 2. La DA d'Arène, notre version (TOUT le hors-combat)
Ce qu'on voit chez eux : **beaucoup d'air au milieu de l'écran** ; un **gros bouton vert « Jouer » en bas au centre** ;
sous lui **une seule rangée d'icônes 3D colorées avec un petit nom dessous** ; la **monnaie en haut au centre** ; le
**vote de la map en haut au centre** (3 grandes vignettes) ; de **petits panneaux sombres et arrondis** sur les côtés ;
des **textes blancs, gras et arrondis, avec un contour sombre**. On reprend ce style, jamais leurs images/icônes/noms.
- **Une seule police** : Fredoka One (`Enum.Font.FredokaOne`) pour TOUS les textes hors combat (titres, boutons,
  chiffres, petites lignes). Texte blanc par défaut + contour sombre (`UIStroke`, couleur 22,24,38, épaisseur ~2 pour
  les gros textes, ~1,5 pour les petits).
- **Couleurs** (S.THEME, défini par UI-A) :
  - panneau : bleu-gris très sombre (≈ 26,30,44) à ~10 % de transparence, coins arrondis 14-18 px, PAS de gros cadre
    noir (au plus un liseré clair très léger) ;
  - carte dans un panneau : ≈ 40,46,66, coins 12 ;
  - **vert action** (JOUER, ACHETER, RÉCLAMER, ÉQUIPER) : dégradé vert vif (≈ 140,230,50 -> 70,185,30), contour vert
    foncé (≈ 32,96,20), texte blanc à contour vert foncé ;
  - bleu secondaire (≈ 60,140,255), or premium (≈ 255,196,40), rouge fermer / danger (≈ 255,70,80), pièce (≈ 255,200,40) ;
  - **raretés : exactement `C.RARETES`** partout (même couleur pour une rareté dans tous les menus).
- **Boutons** : gros, arrondis, avec un léger dégradé haut->bas et une petite ombre dessous (effet « bouton 3D »
  d'Arène), qui s'enfoncent un peu au clic. Au doigt : >= 44 px de haut (`S.tactile()`).
- **Icônes** : 3D colorées (rendus Blender, `S.img(nom)`), cohérentes entre elles ; secours propre si l'image manque.

## 3. Le « juste milieu » (règles pour CHAQUE écran)
- **Une chose principale par écran**, lisible tout de suite (ce qu'un enfant de 8 ans comprend en 2 secondes : « ici
  je choisis mon arme », « ici j'ouvre une caisse »).
- **De l'espace** : marges généreuses, peu de cadres dans des cadres, pas plus de ~5 onglets, pas de texte long.
- **Le détail seulement quand on le demande** : on montre l'essentiel (image, nom, prix, un bouton) ; le reste (liste
  complète, explications, statistiques) s'ouvre au clic (sélection d'une carte -> panneau de détail ; bouton « ? » ;
  « ODDS »). **Exception obligatoire** : les chances (%) d'une caisse doivent être visibles AVANT tout bouton d'achat de
  cette caisse (règle Roblox) : visibles dans la même vue que le bouton d'achat (liste compacte par rareté, avec chaque
  objet et son %).
- **Pas un écran vide** non plus : chaque écran a un « héros » (gros aperçu 3D, grosse caisse, gros chiffre).
- Panneaux : environ 72 % x 78 % de l'écran (UIScale du chargeur), centrés, fond du monde assombri derrière (le lobby
  reste deviné). Titre en haut à gauche (icône + nom), croix ronde en haut à droite. Échap / clic hors du panneau /
  croix = ferme.
- Compare tes écrans à la référence d'Arène (sensation, densité) avant de les déclarer finis.
- **Mobile** : tout au doigt, rien ne cache le joystick (bas gauche) ni le bouton SAUTER (bas droite) de Roblox ; le
  téléphone est bloqué à l'horizontale ; plus petit écran visé : 800 x 360 (après l'UIScale de 0,62).

## 4. Les lots
### UI-A : la base + le HUD (fichiers : `ClientLobby/Style.lua`, `ClientLobby/Panneaux.lua`, `ClientLobby/Hud.lua`,
`ClientLobby/Zones.lua`, `ClientLobby.client.lua`, et dans `src/StarterPlayerScripts/ArenaMenu.client.lua` SEULEMENT
le panneau SETTINGS et le VOTE des maps)
1. **`Style.lua`** : la DA ci-dessus. **Garde TOUTES les fonctions existantes avec la même signature** (les autres
   modules s'en servent : S.cadre, S.texte, S.bouton, S.boutonAction, S.image, S.arrondi, S.contour, S.contourTexte,
   S.marge, S.liste, S.grille, S.defilante, S.survol, S.tween, S.couleurRarete, S.peindreRarete, S.pastilleRarete,
   S.img, S.icPiece, S.son, S.precharger, S.modeleArme, S.apercuArme, S.formater, S.tactile, S.THEME, S.F, S.IMAGES,
   S.SONS...) : elles prennent le nouveau style (police unique : `S.F.titre = S.F.gras = S.F.normal = FredokaOne`).
   **Ajoute** (noms et signatures EXACTS, UI-B et UI-C s'en servent sans les avoir vus) :
   - `S.POLICE` (= Enum.Font.FredokaOne), `S.ENCRE` (couleur des contours de texte).
   - `S.titre(parent, texte, props)` -> TextLabel gros, blanc, contour (titres d'écran, gros chiffres).
   - `S.panneauSombre(parent, props)` -> Frame sombre arrondi façon Arène (petits panneaux de côté, cartes).
   - `S.boutonVert(parent, texte, props)`, `S.boutonBleu(parent, texte, props)`, `S.boutonOr(parent, texte, props)`,
     `S.boutonGris(parent, texte, props)` -> TextButton « 3D » (dégradé, ombre, enfoncement au clic, son clic) ;
     `props` peut contenir `Size`, `Position`, `AnchorPoint`, `LayoutOrder`, `TextSize`, `Visible`, `ZIndex`.
     Renvoie le bouton ; `S.desactiver(bouton, oui, texte?)` le grise (et change le texte si donné).
   - `S.pill(parent, props)` -> petit cadre arrondi en pilule (compteur de pièces, badges).
   - `S.onglets(parent, liste, surChoix, props)` -> barre d'onglets en pilules ; `liste` = { "SHERIFF", "KNIFE", ... } ;
     `surChoix(i, nom)` ; renvoie `{ cadre = Frame, choisir = function(i) end, badge = function(i, texte|nil) end }`.
   - `S.carteObjet(parent, id, props)` -> carte d'objet standard (aperçu 3D ou image, nom, barre et couleur de rareté,
     coins arrondis) utilisée par l'inventaire, le passe, les caisses, l'ouverture. `id` = id d'objet de
     `C.OBJETS`, ou `{ t = "caisse", id = ... }` / `{ t = "pieces", n = ... }` / `{ t = "xp", n = ... }`.
     `props` : `Size`, `Position`, `LayoutOrder`, `petit` (bool : sans nom), `etat` ("verrouille" | "possede" |
     "reclame" | "areclamer" | nil), `surClic` (fonction). Renvoie `{ cadre = Frame, maj = function(props) end }`.
   - `S.badge(parent, texte, couleur, props)` -> petite pastille ronde (« ! », « 3 », « NEW »).
   - `S.compteARebours(secondes)` -> texte court : « 9D 14H » (>= 1 jour), « 13H 05M » (>= 1 h), « 04:59 » (< 1 h),
     « 0:00 ». `S.dateOuvertureClasse()` -> heure unix d'ouverture du classé (`Et.global.classeOuverture`, voir §5).
   - Garde `S.IMAGES` / `S.SONS` (ajoute les clés des icônes de menu : `menu_inventaire`, `menu_caisses`,
     `menu_connexion`, `menu_passe`, `menu_classe`, `menu_boutique`, `menu_classements`, `menu_reglages`, valeur ""
     tant que le pilote ne les a pas envoyées : prévois le secours).
2. **`Panneaux.lua`** : même API (P.enregistrer avec `titre`, `largeur`, `hauteur`, `construire`, `ouvrir`, `fermer`,
   + option `icone` = nom d'image ; P.ouvrir/fermer/basculer/toast/confirmer...) dans la nouvelle DA (fond assombri,
   apparition douce et rapide, croix ronde, titre à gauche avec l'icône). Toast et confirmation dans la DA.
3. **`Hud.lua`** (ce qu'on voit en marchant) — façon Arène, avec beaucoup d'air au milieu :
   - **bas centre** : gros bouton vert **PLAY** (état de la file dessous/dedans : « CANCEL », « Finding a match... »,
     vote...) ; à côté, plus petit, le bouton **RANKED** avec un cadenas et le compte à rebours (« OPENS IN » +
     `S.compteARebours`) tant que le classé est fermé (voir §5) ; un clic ouvre le panneau RANKED ;
   - **sous PLAY, une seule rangée** de 8 boutons-icônes avec leur petit nom dessous : INVENTORY, CRATES, REWARDS,
     BATTLE PASS, RANKED, SHOP, LEADERBOARDS, SETTINGS (icônes `menu_*`), pastilles (« ! », nombre) comme la v1 ;
   - **haut centre** : les pièces (pilule : icône pièce + nombre + petit « + » vert vers la boutique) et le palier du
     passe (« TIER 12 » + mini barre d'XP), compacts ;
   - **un seul petit panneau sombre sur le côté gauche** au plus (ex. l'objectif du moment : « BATTLE PASS 12/50 » + barre,
     ou le prochain cadeau du jour) — pas plus ;
   - le centre de l'écran reste LIBRE ; rien sous le joystick / le bouton SAUTER sur téléphone (vérifie les positions
     au tactile : 800 x 360 après UIScale) ; le HUD disparaît en match (ctx.surMode).
4. **`Zones.lua`** : les invites du monde (ProximityPrompt) dans la DA (style des invites si personnalisé).
5. **`ArenaMenu.client.lua`** : SEULEMENT le panneau **SETTINGS** (mêmes réglages, même sauvegarde, même logique :
   l'apparence change) et le **VOTE des maps** (haut centre, 3 grandes vignettes avec l'image de la map, son nom, le
   nombre de votes, le compte à rebours, façon Arène). NE TOUCHE à rien d'autre dans ce fichier (pause en match,
   LOADOUT, logique, réseau, traduction). Fais des modifications par blocs bien délimités (le pilote les reporte dans
   Studio par remplacements exacts).
6. `ClientLobby.client.lua` : seulement si besoin (échelle, ordre des modules).

### UI-B : `ClientLobby/Inventaire.lua`, `ClientLobby/Passe.lua`, `ClientLobby/Connexion.lua`, `ClientLobby/Boutique.lua`
- **INVENTORY** : le héros = l'arme choisie, en grand, qui tourne (aperçu 3D), son nom, sa rareté, EQUIP. À côté, la
  grille de cartes (`S.carteObjet`) de l'onglet (SHERIFF / KNIFE / CRATES à ouvrir), possédés d'abord. « HOW TO GET »
  et la marque d'exemplaire seulement dans le détail de la carte choisie. Un HOLLYQUILL possédé = Sheriff ET couteau
  (bundle) : le détail le dit (« BUNDLE: SHERIFF + KNIFE ») et un bouton EQUIP BOTH équipe les deux.
- **BATTLE PASS** : la frise des 50 paliers (gratuit en bas, premium en haut, doré), la progression en haut (palier, barre
  d'XP, « 2 matches left today with DOUBLE XP »), CLAIM / CLAIM ALL. **Le palier 50 premium = le WYRMFIRE** (revolver
  dragon, MYTHIC, `C.PASSE.OBJECTIF`) : **il doit se voir de loin, en permanence** — une grande carte « objectif » fixe
  sur le côté de l'écran (aperçu 3D du Wyrmfire qui tourne, « TIER 50 », « PREMIUM », « ONLY IN THE BATTLE PASS »),
  visible quel que soit le défilement de la frise, et un clic dessus fait défiler la frise jusqu'au 50. Si pas premium :
  l'achat du Premium (et +10 tiers) reste clair mais discret (pas une bannière qui mange l'écran). Le passe est plus
  lent maintenant (paliers plus chers) : le chiffre « XP to next tier » doit rassurer (« +150 XP per match »).
- **DAILY REWARDS** : 10 jours (2 rangées de 5), le jour actuel mis en avant, le **jour 10 en grand** : pendant Noël (et
  tant qu'il reste des HOLLYQUILL) c'est la **CHRISTMAS CRATE X2** (id de caisse `NoelX2` : image de la caisse de Noël +
  badge « X2 », sous-titre « 2X HOLLYQUILL CHANCE », lien « ODDS » qui ouvre ses chances :
  `ctx.ouvrir("caisses", { caisse = "NoelX2", cotes = true })`) ; sinon BOUNTY CRATE. Ce que donne le jour 10 se lit
  dans `C.CONNEXION[10]` (`noel` pendant l'événement si `Et.global.noel.restants > 0`).
- **SHOP** : peu d'onglets (COINS, PASS, CRATES, OFFERS ; SKIN SHOP si `Et.restreint()`), grosses cartes, un prix, un
  bouton. Chances visibles avant l'achat d'une caisse ou d'un produit `aleatoire` (bouton ODDS au même endroit ->
  `ctx.ouvrir("caisses", { caisse = id, cotes = true })`, comme la v1). La CHRISTMAS CRATE (très rare) est mise en
  valeur pendant Noël. Les nouvelles quantités / prix viennent de `C.PRODUITS` (ne code aucun chiffre en dur).

### UI-C : `ClientLobby/Caisses.lua`, `ClientLobby/Ouverture.lua`, `ClientLobby/Classements.lua`,
`ClientLobby/Classe.lua`, `ClientLobby/Monde.lua`
- **CRATES** : le héros = la caisse choisie (grand aperçu 3D du modèle `ReplicatedStorage.LobbyCaisses.<id>` qui tourne
  doucement, sinon son image), son nom, son prix, OPEN ; une rangée de 5 vignettes pour changer de caisse. La
  **CHRISTMAS CRATE** est à part, la plus précieuse (cadre or/rouge/vert, « HOLLYQUILL LEFT 87 / 100 », fin de
  l'événement, « VERY RARE ») ; la **CHRISTMAS CRATE X2** (`NoelX2`, jamais achetable) n'apparaît que si le joueur en a
  (`Et.caisses("NoelX2") > 0`), avec OPEN FREE et SES chances. Chances : à côté du bouton d'achat (liste compacte par
  rareté avec chaque objet et son %, action `Cotes`), toujours AVANT l'achat. HOLLYQUILL = « BUNDLE: SHERIFF + KNIFE ».
- **OUVERTURE** : même déroulé que la v1 (secousses, néons, couvercle, éclat, révélation, SKIP) dans la nouvelle DA, avec
  les nouveaux modèles (mêmes noms de pièces ; un néon dont le nom finit par `_C` suit le couvercle ; pièces `Anim_*`
  décrites dans l'attribut `Animations` (JSON) du modèle : `[{piece, pivot, axe, type="rotation", angle,
  moment="secousses"|"ouverture"|"attente"}]` — si l'attribut est absent, rien). Un HOLLYQUILL : écran LIMITED spécial
  qui montre **le Sheriff ET le couteau** (deux aperçus 3D), « CHRISTMAS 2026  #37 / 100 », EQUIP BOTH.
- **LEADERBOARDS** : 5 onglets, **top 100** qui défile (déjà chargé par le serveur), **ta ligne toujours visible** en
  bas, 1-2-3 en or/argent/bronze, la ligne du joueur surlignée s'il est dans le top. RANKED : si le classé n'est pas
  ouvert, un message clair « Ranked opens in ... » au lieu d'une liste vide.
- **RANKED** (panneau + petits affichages) : tant que le classé est fermé (§5), le héros = **« RANKED »** + gros compte
  à rebours « OPENS IN » + `S.compteARebours` (jours, puis heures, puis minutes:secondes), 2-3 lignes qui donnent envie
  (« 1 vs 1 duels against real players. Climb from IRON to SIXSHOOTER. »), les emblèmes des rangs en petit, bouton
  « LOCKED » grisé. Un admin (`Et.etat.adm`) voit en plus un petit bouton « ADMIN: ENTER ANYWAY » qui envoie l'action
  `Classe "rejoindre"` (le serveur laisse passer les admins). Quand l'heure arrive : le panneau RANKED normal de la v1
  (FIND A DUEL...) dans la nouvelle DA, sans recharger. Bandeaux de file / adversaire trouvé / résultat : comme la v1,
  nouvelle DA.
- **`Monde.lua`** (affichages 3D du lobby, côté client) : le nouveau lobby a de nouveaux marqueurs (dossier
  `workspace.<lobby>.Marqueurs` comme la v1) :
  - **tableaux des classements** `Tableau_<Type>` (5) : ils montrent maintenant le **TOP 100** (avant : top 10), en
    `SurfaceGui` placé dans `PlayerGui` avec `Adornee` = le marqueur (pour pouvoir le faire défiler au doigt/à la
    souris) + **défilement automatique** lent quand personne n'y touche, et **la ligne du joueur toujours visible** en
    bas du tableau. Données : `ArenaRemotes.Classements:InvokeServer(type)` (types `classe`, `kills`, `serie`,
    `victoiresTotal`, `victoires`), rafraîchies au plus toutes les 60 s. Le serveur NE dessine plus ces tableaux.
  - **écrans** `Ecran_Noel` (la CHRISTMAS CRATE : image `caisse_Noel`, « CHRISTMAS CRATE », « ONLY 100 HOLLYQUILL »,
    restants en direct, fin de l'événement), `Ecran_Passe` (« BATTLE PASS », « TIER 50 PREMIUM: WYRMFIRE », « ONLY IN
    THE BATTLE PASS »), `Ecran_Classe` (« RANKED », « OPENS IN » + compte à rebours en gros ; quand c'est ouvert :
    « RANKED IS OPEN! ») : SurfaceGui lumineux (LightInfluence 0), gros textes lisibles de loin, dans la DA.
  - **enseigne du portail RANKED** (`Enseigne_Classe`) : sous « RANKED », le compte à rebours tant que c'est fermé.
  - `Socle_Wyrmfire` : le vrai revolver Wyrmfire (modèle 3D, comme `S.modeleArme("sheriff", "Wyrmfire")`), qui tourne
    lentement, avec une petite lueur ; `Socle_Caisse_<id>` : les caisses 3D (comme la v1).
  - Garde ce que fait déjà Monde.lua (caisses sur les socles, tableau du passe...) en l'adaptant.

## 5. Ce que le pilote change en même temps (côté serveur / catalogue) — code CONTRE ces données
- `C.CAISSES` : nouvelle caisse **`NoelX2`** (« CHRISTMAS CRATE X2 », `gagnable = true` : pas de `prix`, pas de
  `produit` ; `x2 = true` ; `base = "Noel"` : même modèle et même image que la caisse de Noël, avec un badge « X2 »).
  Les prix des caisses et des produits changent (lis-les toujours dans `C`, jamais en dur).
- `C.PASSE.OBJECTIF = { piste = "P", palier = 50, id = "Wyrmfire" }` ; `C.PASSE.PREMIUM[50] = { t = "objet", id =
  "Wyrmfire" }`. Le Wyrmfire n'est plus dans aucune caisse ni dans le skin shop (source `"passe"`).
- `C.CONNEXION[10]` : `{ t = "lot", liste = { Bounty + pièces }, noel = { t = "lot", liste = { NoelX2 + pièces } } }`.
- **Classé** : `Et.global.classeOuverture` = heure unix d'ouverture (réglage `C.CLASSE.OUVERTURE`) ; ouvert si
  `workspace:GetServerTimeNow() >= Et.global.classeOuverture`. `Et.etat.adm` = true pour un admin.
- `Et.etat.cai.NoelX2` = nombre de CHRISTMAS CRATE X2 gagnées pas ouvertes.

## 6. Règles (toutes obligatoires)
- Les règles du §2 de `docs/lobby/CONTRAT_UI.md` (anglais simple, aucun emoji, PC + téléphone, Luau propre, le serveur
  décide de tout, règles Roblox des objets aléatoires payants, HOLLYQUILL toujours avec sa marque d'exemplaire).
- N'écris QUE tes fichiers (liste de ton lot). Pas de Studio, pas de git, pas d'upload. Les autres lots avancent en
  même temps : n'utilise de `Style` que ce qui est listé au §4 (UI-A) ou existe déjà.
- Tu ne peux pas lancer Roblox : relis ton code deux fois comme un compilateur (`end`, noms, nil, `ipairs` sur des
  tables JSON vides, état vide `Et.etat = {}`), pas de boucle sans `task.wait`, connexions nettoyées.
- Livre aussi `docs/lobby_v2/UI_<A|B|C>.md` (court) : ce que fait chaque écran, comment il respecte le juste milieu,
  ce que le pilote doit vérifier à l'écran, **la liste de tes nouveaux textes anglais** (pour la traduction).
