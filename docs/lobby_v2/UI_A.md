# UI-A : base de l'interface hors combat (LOBBY v2 « façon Arène »), 2026-12-12

Fichiers écrits : `src/StarterPlayerScripts/ClientLobby/Style.lua`, `Panneaux.lua`, `Hud.lua`, `Zones.lua`, et dans
`src/StarterPlayerScripts/ArenaMenu.client.lua` seulement 4 blocs marqués `-- [UI-A v2] DÉBUT BLOC ...` / `FIN BLOC`
(DA + VOTE, VOTE ADMIN, SETTINGS, VOTE (mise à jour) dans la boucle). `ClientLobby.client.lua` n'a pas changé.
Rien d'autre dans ArenaMenu (pause, réseau, réglages sauvés, traduction : identiques). Les 4 blocs vont ensemble
(la table `DA` du 1er sert aux 3 autres) : seul nouveau local de haut niveau, `DA`.

## Style (DA d'Arène pour tout le hors-combat)

Une seule police, Fredoka One (`S.POLICE`, et `S.F.titre = S.F.gras = S.F.normal`). Contours de texte `S.ENCRE`
(22, 24, 38). Les anciennes clés de `S.THEME` restent, avec les nouvelles teintes, plus : `panneau, bleu, dore,
vertHaut, vertBas, vertFonce, grisBouton, desactive, pilule`. Toutes les fonctions v1 gardent nom et signature
(`S.contour` / `S.contourTexte` changent le noir pur en encre ; `S.survol` n'en met qu'un par bouton ;
`S.boutonAction` = bouton 3D). `S.texte` ne met PAS de contour tout seul (un contour reste visible quand un module
fait disparaître le texte en fondu) : `S.titre` et les boutons en ont un.

Nouvelles fonctions (noms exacts du contrat §4) :
- `S.titre(parent, texte, props)` : gros texte blanc à contour, centré par défaut.
- `S.panneauSombre(parent, props)` : petit panneau sombre arrondi, liseré clair.
- `S.boutonVert / Bleu / Or / Gris(parent, texte, props)` : boutons 3D (dégradé + lèvre sombre + contour de la même
  teinte, s'enfoncent au clic, petit clic sonore). Changer leur `BackgroundColor3` recalcule contour et texte.
  Attribut `SansSon = true` : pas de clic sonore.
- `S.desactiver(bouton, oui, texte?)` : grise / rend la couleur (et le texte d'avant si `texte` avait été donné).
  Attention : le clic reste reçu par le module (il décide), seulement plus de son ni d'enfoncement.
- `S.pill(parent, props)`, `S.badge(parent, texte, couleur, props)`.
- `S.onglets(parent, liste, surChoix, props)` -> `{ cadre, choisir(i), badge(i, texte|nil), actif(), boutons }`,
  `surChoix(i, nom)` ; option `centre = true` dans props.
- `S.carteObjet(parent, id, props)` -> `{ cadre, maj(props) }`. id : id d'objet, `{t="caisse",id,n}`,
  `{t="pieces",n}`, `{t="xp",n}`, et aussi `{t="objet"}`, `{t="couteau"}`, `{t="lot"}`, `{t="premium"}`,
  `{t="paliers"}`. props : Size, Position, AnchorPoint, LayoutOrder, ZIndex, Visible, `petit`, `etat`, `surClic`,
  + `genre = "Knife"` (le couteau d'un skin de Sheriff) et `selection = true` (contour blanc). `maj` : `etat` et
  `selection` prennent la valeur donnée (absente = effacée), le reste est gardé ; `id` change l'objet.
  Le HOLLYQUILL possédé porte sa marque d'exemplaire sur la carte ; caisse x2 = pastille X2 ; bundle = pastille BUNDLE.
- `S.compteARebours(s)` -> « 9D 14H » / « 13H 05M » / « 04:59 » / « 0:00 » ; `S.dateOuvertureClasse()`.
- `S.IMAGES.menu_*` : les 8 icônes envoyées par le pilote (ids remplis).
En plus : `S.boutonRond`, `S.iconeMenu(parent, nom, props, couleur)` (image, sinon icône voisine, sinon dessin),
`S.dessin(parent, "engrenage"|"podium"|"cadenas"|"coche"|"gemme", props, couleur)`, `S.classeOuverte()`,
`S.estDesactive`, `S.appliquer`, `S.foncer`, `S.RAYON`.

## Ce que fait chaque écran

- **HUD du lobby** (le centre reste libre) : en haut au centre, la pilule des pièces (toucher = boutique, onglet
  pièces) et le palier (« TIER 12 » + mini barre, toucher = passe). À gauche, UN petit panneau : BATTLE PASS, palier
  / 50, barre, le WYRMFIRE qui tourne (toucher = passe). En bas au centre : gros PLAY vert (rouge CANCEL dans la
  file, violet RANKED DUEL sur un serveur de duel), l'état de la file dans une pilule au-dessus ; à droite, RANKED
  (cadenas + « OPENS IN » + compte à rebours tant que c'est fermé) ; dessous, la rangée des 8 icônes avec leur nom
  et leurs pastilles (chaque case est assez large pour son nom : LEADERBOARDS tient, même taille de texte partout).
  Un panneau ouvert : PLAY et le panneau de gauche s'effacent (la rangée aussi au doigt), le nom du menu ouvert
  passe en or. Rien en match.
- **Panneaux** (même API) : PC 72 % de large, en hauteur l'écran moins les pièces et la rangée (qui restent
  cliquables) ; doigt 90 % x 90 %. Icône + titre en haut à gauche (option `icone` de `P.enregistrer`, sinon
  `menu_<nom>`), croix ronde rouge, Échap / clic dehors / croix = ferme. Toast = pilule sombre au-dessus de PLAY
  (point vert / rouge). Confirmation = panneau sombre, CANCEL gris + bouton vert.
- **Invites des zones** : passées en style Custom chez le joueur et dessinées façon Arène (pilule sombre, touche
  dans un rond blanc, nom du menu en gros, « Open » dessous ; au doigt un rond vert et toute la pilule se touche).
  Si quelque chose casse, l'invite Roblox normale reste. Anneaux au sol aux nouvelles couleurs.
- **VOTE** : en haut au centre, sous les pièces : pilule « VOTE FOR THE NEXT MAP » + chrono doré, puis 2 ou 3
  vignettes 212 x 124 (autant que VoteChoix, 3 au plus) : image de la map, numéro, nombre de votes, VOTED en or,
  nom, barre des votes ; contour doré pour mon vote et pour la map en tête dans les 2 dernières secondes. La
  rangée admin / mode testeur est juste sous les vignettes. Dans le lobby, le vote s'efface tant qu'un panneau du
  lobby est ouvert (sinon il passerait par-dessus).
- **SETTINGS** : même cadre que les menus du lobby (icône engrenage, croix rouge), onglets en pilules bleues,
  une carte arrondie par réglage (curseurs bleus à poignée blanche, interrupteurs verts, flèches rondes bleues,
  pastilles de couleur rondes, touches en pilules sombres). Mêmes réglages et même logique qu'avant.

## À vérifier en Play (le pilote)

1. PC 1920 x 1080 et petit écran (Device Simulator téléphone horizontal) : rien au milieu ; la rangée du bas tient
   (8 noms entiers) ; le panneau de gauche ne touche pas les vignettes du vote.
2. Téléphone : la rangée et PLAY débordent un peu sur la zone du joystick (bas gauche) ; vérifier que marcher reste
   confortable, et que rien ne passe sous le bouton SAUTER (bas droite). RANKED est à droite de PLAY.
3. Ouvrir chaque menu depuis la rangée et depuis les zones à pied ; un menu ouvert, cliquer une autre icône
   l'ouvre directement ; Échap, clic dehors et croix ferment ; SETTINGS s'ouvre par l'icône et par sa zone.
4. Pièces (+), palier et panneau BATTLE PASS ouvrent bien boutique / passe ; le Wyrmfire tourne (sinon icône du passe).
5. RANKED : cadenas + « OPENS IN 9D 14H », puis le bouton seul quand c'est ouvert ; caché sur un serveur de duel.
6. File : PLAY -> CANCEL rouge + « Finding a match... » / « Vote for the map! » ; toast au-dessus de PLAY.
7. Vote : 2 vignettes aujourd'hui (le serveur n'en propose que 2 et `Voter` n'accepte que 1 ou 2 : une 3e vignette
   s'affichera dès que VoteChoix en aura 3, mais son clic sera ignoré tant que le serveur n'accepte pas 3) ; images,
   VOTED, contour doré, rangée admin dessous, vote caché quand un panneau du lobby est ouvert.
8. Invites : touche E au clavier, toucher la pilule au doigt et au clic souris ; nom traduit en français pas coupé.
9. SETTINGS : chaque curseur se tire (souris et doigt), interrupteurs, langue, couleur du viseur, capture de touche
   (« PRESS A KEY (ESC CANCEL) »), presets, RESET ; en match, la croix et le clic dehors renvoient à la pause.
10. Cartes `S.carteObjet` (inventaire, passe, boutique) : verrouillé (cadenas), à réclamer (contour doré qui pulse),
    réclamé (coche), sélection (contour blanc) ; aperçus 3D des skins et des couteaux.

## Nouveaux textes anglais affichés (à ajouter aux dictionnaires + `docs/traduction/textes_source.lua`)

| Texte | Où |
|---|---|
| `Vote for the map!` | Hud : pilule d'état au-dessus de PLAY (dans la file, pendant le vote) |
| `OPENS IN` | Hud : bouton RANKED fermé, avant le compte à rebours (court : ~10 caractères) |
| `BUNDLE` | Style : pastille des cartes de bundle (HOLLYQUILL), très petite (~8 caractères) |

Facultatif (le compte à rebours s'affiche tel quel sinon) : `{#1}D {#2}H` et `{#1}H {#2}M` (jours / heures /
minutes du compte à rebours de RANKED). `X2`, `X`, `<`, `>` ne se traduisent pas. Tous les autres textes de ces
écrans existent déjà (PLAY, CANCEL, RANKED DUEL, TIER {1}, TIER {1} / {2}, TIER 50  -  MAX, Finding a match...,
VOTE FOR THE NEXT MAP, VOTED, {1} VOTES, Open, les réglages...).
