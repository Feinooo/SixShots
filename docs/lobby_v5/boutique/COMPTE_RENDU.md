# Compte rendu de l'agent BOUTIQUE (menu SHOP) — LOBBY v5, 2026-12-13

**Fait.** Le menu SHOP est refait en vitrine : rail d'onglets à gauche (icône + mot) : FEATURED (accueil), CRATES (SKIN SHOP en pays restreint), LUCK, VIP, COLORS, PASS, COINS, OFFERS (pastille « NEW » sur les 3 neuves). Dans l'en-tête
: le solde de pièces et la luck active (trèfle, « 2X », minuteur). Cartes de tailles différentes, fonds teintés, liserés en dégradé qui tournent, reflets, halos, rayons, étincelles, vraies caisses et vraies armes en 3D, apparition et
survol animés, prix avec une icône Robux maison (secours « R$ 99 »). Une seule boucle d'animation, active seulement quand le SHOP est ouvert. FEATURED : bannière qui tourne (6,5 s, flèches, points, pause au survol) : CHRISTMAS CRATE
(Noël), VIP, LUCK ; secours PREMIUM PASS, COLORS ; dessous 3 cartes rapides. LUCK : ma luck + minuteur, 3 formules x2 + la x1,5 pour toujours, chaque carte donne un exemple chiffré (Legend Vault, LEGENDARY OR BETTER a% -> b%) ; acheter
ouvre la fiche DETAILS : pour CHAQUE caisse, chances de chaque rareté sans luck / avec, phrase « rounded », BUY en bas. VIP : aperçu (plaque, tête, pseudo, tag du chat), avantages, « Just for looks », OWNED. COLORS : base + 4 couleurs
en 3D (clic = vitrine), 10 R$, « GET RGX CYBER FIRST » (dit comment l'avoir et ouvre le bon menu), OWNED ; règle prise dans ctx.modules.Inventaire. Gardé : achats, fiche avec chances avant BUY (caisses, paliers, Starter Pack, luck),
pays restreints, THANK YOU (+ lignes luck et VIP), M.ficheAchat et M.ecranGains (Passe), SKIN SHOP (sans les couleurs).

**Fichiers (à moi).** `src/StarterPlayerScripts/ClientLobby/Boutique.lua` (réécrit), **nouveaux** `BoutiqueDeco.lua` et `BoutiquePages.lua` (même dossier) ; images `docs/lobby_v5/boutique/images/` (+ `generer_images.py`). **Aucun
patch** (rien de commun touché).

**Le pilote doit.** 1) Créer les ModuleScripts `BoutiqueDeco` et `BoutiquePages` dans StarterPlayerScripts.ClientLobby (à côté de Boutique ; Boutique les charge lui-même, pas besoin de l'ordre de ClientLobby). 2) Envoyer les 5 PNG
(robux, trefle, halo, rayons, etincelle) et mettre leurs IDs dans `D.IMAGES` en haut de BoutiqueDeco.lua (vide = dessin de secours). 3) Ajouter les textes ci-dessous aux 15 dictionnaires + `docs/traduction/textes_source.lua`. 4) Patchs
ÉCONOMIE appliqués (luck, VIP, couleurs) : sans eux LUCK et COLORS se cachent, rien ne casse.

**Textes nouveaux (anglais exact).** "FEATURED", "LUCK", "VIP", "COLORS", "NEW", "2X LUCK", "1.5X LUCK", "1 HOUR", "{#1} HOURS", "1 DAY", "{#1} DAYS", "{#1} MIN", "With your {1} (already counted)", "Your luck has ended", "GET LUCK",
"SEE LUCK", "DETAILS", "YOUR LUCK", "NO LUCK", "{1} (YOU)", "RARITY", "LUCK DETAILS", "LEGENDARY OR BETTER", "POPULAR", "FOREVER", "Get a luck below!", "No luck for sale right now.", "In every crate you open, forever!", "Better odds in
every crate!", "Better odds in every crate, from 3 hours to forever!", "{1}: LEGENDARY OR BETTER {2} -> {3}", "THE ODDS, CRATE BY CRATE", "Luck makes LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate.", "Luck makes
LEGENDARY, MYTHIC and LIMITED prizes more likely in every crate. The most common prize of the crate gets less.", "{1}: FOREVER!", "{1} for {2}. The timer keeps running when you are offline.", "Buying more time adds to the time left (30
days max).", "You already have {1}. Lucks do not add up: the strongest one is used.", "Lucks do not add up: the strongest one is used.", "Your luck now: {1} (already counted in the crate odds).", "Inside a rarity, every item has the
same chance. Odds are rounded: they add up to 100% in every crate.", "GET VIP", "SEE MORE", "How others see you in the lobby", "A golden title over your head in the lobby!", "A golden VIP title over your head in the lobby", "A golden
VIP title over your head in the lobby. Everyone sees it!", "Everyone in the lobby can see it", "A golden [VIP] tag in the chat", "+ a golden [VIP] tag in the chat", "Yours forever, in every server", "Just for looks: no advantage in
matches.", "Thank you for your support!", "NEW COLORS", "SEE COLORS", "New colors for your skins!", "New colors for your skins! You need the base skin first.", "BASE SKIN", "GET {1} FIRST", "Get {1} to use it", "COMING SOON", "GO", "A
reward on every tier!".

**Choix.** Rail vertical (8 rubriques ne tiennent pas en pilules au téléphone) ; FEATURED par défaut ; « NEW » s'en va à l'ouverture (non sauvé : revient à chaque session) ; la luck s'achète toujours via sa fiche DETAILS (règle Roblox)
; les chances de la fiche luck sont calculées côté client (Et.chances, même formule que le serveur), celles des caisses restent celles du serveur ; THANK YOU du VIP par l'événement serveur (pas de doublon), 2X COINS inchangé ; plaque
VIP aux teintes de TitreVIP.

**À vérifier en Play** (PC + téléphone 800x400) : chaque onglet s'ouvre sans erreur ; bannière qui tourne / flèches ; luck de test (admin F2, 30 s) : pilule + minuteur, puce sur les caisses, fin = message ; fiche DETAILS : chiffres
sans/avec, total 100 % ; pays restreint simulé : LUCK cachée, SKIN SHOP ; VIP (`ServerStorage.TestVIP = true`) : OWNED ; COLORS sans / avec RGX Cyber ; THANK YOU après un achat de luck ; fluidité (une boucle). Test : côté client, `for
_, n in {"Boutique","BoutiqueDeco","BoutiquePages"} do print(n, game.Players.LocalPlayer.PlayerScripts.ClientLobby:FindFirstChild(n) ~= nil) end`. **Captures attendues** : FEATURED, CRATES, LUCK (sans / avec luck), fiche DETAILS, VIP,
COLORS, COINS, OFFERS, THANK YOU luck.

**Corrections après le Play du pilote (2026-12-13).** Flèches + points de la bannière en haut à droite (plus sur les boutons) ; pastille « NEW » du rail petite, sur le bord haut du bouton (ne couvre plus le mot) ; armes 3D cadrées en entier quel que soit le format du cadre (COLORS : canon du RGX plus coupé).
