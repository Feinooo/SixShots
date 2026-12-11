# UI du lobby — lot E1 (Inventaire, Passe, Connexion, Boutique) — 2026-12-11

Quatre ModuleScripts enfants de `ClientLobby` (contrat : `CONTRAT_UI.md`). Aucun autre fichier touché.
Textes du jeu en anglais simple, commentaires en français, pas d'emoji. Chaque panneau marche avec `Et.etat = {}`.

## Ce que fait chaque panneau

**INVENTORY** (`Inventaire.lua`, panneau `"inventaire"`)
- Onglets SHERIFF / KNIFE / CRATES (pastille rouge = nombre de caisses gagnées pas ouvertes).
- À gauche : grande vue 3D qui tourne seule (on la fait tourner au doigt / à la souris), halo de la couleur de rareté,
  nom, pastille de rareté + type (« SHERIFF + MATCHING KNIFE »...), marque du HOLLYQUILL, texte « HOW TO GET », gros
  bouton EQUIP / EQUIPPED / OPEN BATTLE PASS / SEE CRATES / GO TO SHOP / LOCKED.
- À droite : grille de cartes 156 x 206 (équipé, possédés, mode testeur, puis les autres en grisé avec cadenas).
- En haut à droite : YOUR LOADOUT (mini cartes du Sheriff et du couteau équipés ; clic = son onglet).
- CRATES : grandes cartes des caisses gagnées (x2, OPEN -> panneau `caisses`) ; vide : « NO CRATES TO OPEN YET » +
  BATTLE PASS / SEE CRATES.
- Arguments : `{ onglet = "sheriff" | "couteau" | "caisses", id = "<objet>" }`.

**BATTLE PASS** (`Passe.lua`, panneau `"passe"`)
- Entête : badge TIER, SEASON 1 (+ pastille PREMIUM), « Tier 12 -> 13 » / « MAX TIER! », barre d'XP (barre de bonus
  au palier 50), ligne DOUBLE XP (`bj`), CLAIM ALL (n), +1 TIER / +10 TIERS.
- Bannière PREMIUM PASS (si pas premium) : dégradé violet -> or avec reflet, « n Premium rewards are waiting »,
  4 aperçus 3D, GET PREMIUM R$ 399 et PREMIUM + 10 TIERS R$ 649.
- Frise des 50 paliers (s'ouvre centrée sur le palier actuel, flèches < >) : case PREMIUM dorée en haut, case FREE
  en bas, rond numéroté au milieu sur le trait de progression. États : verrouillé (voile + cadenas), à réclamer
  (contour vert qui pulse + pilule CLAIM), réclamé (assombri + coche). Pastille ODDS sur les caisses.
- Hors panneau : bandeau « TIER n UNLOCKED - claim your reward! » (événement `palier`, gardé pendant un match et
  montré au retour) ; toast du bonus du palier 50 (événement `bonus`).

**DAILY REWARDS** (`Connexion.lua`, panneau `"connexion"`)
- Jours 1 à 9 en grille (5 + 4), jour 10 en GROS à droite (cadeau doré ; pendant Noël la Christmas Crate en dessin
  + dégradé rouge / or / vert, titre « CHRISTMAS GIFT! »).
- Passés : voile + grosse coche ; TODAY : fond doré + étiquette ; NEXT : contour + étiquette cyan.
- Bas : « TODAY YOU GOT: ... », « Come back in 5h 12m for day 4! » (chaque seconde, heure du serveur), « Miss a day? ... »,
  OPEN CRATE (si la caisse reçue est encore là) et COLLECT! / OK.
- S'ouvre tout seul 2,5 s après l'arrivée si `cx.vu == false` (réessaie si un autre menu est ouvert, ou au retour
  d'un match) ; action `Jour` -> révélation (pop + étincelles + son Jour / Jour10) ; `VuJour` à la fermeture.

**SHOP** (`Boutique.lua`, panneau `"boutique"`)
- Onglets COINS / PASS / OFFERS / CRATES (ou SKIN SHOP si `Et.restreint()`), solde de pièces à droite.
- COINS : 5 cartes (images `pieces_1..5`), « +20% MORE » ... « +85% MORE » calculés, « BEST VALUE » sur le 5e.
- PASS : grande carte PREMIUM PASS (4 aperçus 3D, GET PREMIUM ou « PREMIUM ACTIVE ») + lignes PREMIUM + 10 TIERS,
  +1 TIER, +10 TIERS + OPEN BATTLE PASS.
- OFFERS : STARTER PACK (contenu montré, OWNED une fois pris) et 2X COINS (OWNED si acheté).
- CRATES : une carte par caisse (Noël en premier, compteur « HOLLYQUILL LEFT: x / 100 » / SOLD OUT), prix R$ + bouton
  ODDS côte à côte, « OPEN: 800 COINS » (panneau `caisses`).
- SKIN SHOP (pays restreints) : grille des skins des caisses et de Noël (sauf HOLLYQUILL), BUY / NEED x / OWNED,
  confirmation, action `AcheterDirect`.
- Arguments : `{ onglet = "pieces" | "passe" | "offres" | "caisses" | "skins" }` ; les libellés (« COINS »...) marchent aussi.

**Écrans partagés exposés par Boutique** (utilisés par Passe, utilisables par les autres) :
- `Boutique.ecranGains(titre, sousTitre, lignes)` : plein écran (ZIndex 86) avec rayons dorés, cartes des gains qui
  apparaissent une à une (NEW! / DUPLICATE: +x COINS / marque d'exemplaire), AWESOME! + OPEN CRATE ou SEE IT.
- `Boutique.ficheAchat(cle)` : fiche d'achat (ZIndex 84) de tout produit `aleatoire` : ce qu'on reçoit + les chances
  de chaque caisse (action `Cotes`) ; BUY reste grisé (« LOADING ODDS... ») tant que les chances ne sont pas affichées.
- Écran THANK YOU! sur l'événement `achat` (gardé pendant un match, montré au retour) et à la fin d'achat du game pass.

## À vérifier à l'écran en priorité
1. Frise du passe : à l'ouverture, centrée sur le palier actuel (petit écran ET grand écran). Hypothèse :
   `CanvasPosition` est en unités du canevas (sans l'UIScale du ScreenGui) ; si elle est décalée, regarder
   `unite()` / `centrer()` dans `Passe.lua`.
2. Téléphone 800 x 400 : hauteur des cases du passe avec la bannière premium (environ 134 unités), cartes COINS /
   CRATES de la boutique, bas de DAILY REWARDS.
3. Ordre d'affichage des éléments qui se chevauchent (étiquettes TODAY / NEXT à cheval sur le haut des cases, rubans
   « BEST VALUE » / « +40% MORE », pastille rouge de CRATES, cadenas et coches).
4. Fiche d'achat : chances bien chargées, BUY qui passe au vert, CANCEL / clic à côté qui ferme.
5. Rotation au doigt de la grande vue de l'inventaire (et que le défilement de la grille marche encore).
6. Ouverture automatique de DAILY REWARDS à l'arrivée (une seule fois), son du 10e jour.
7. Images `x2_pieces` et `passe_premium` : le « 2X » écrit par-dessus l'image des pièces doit rester lisible.
