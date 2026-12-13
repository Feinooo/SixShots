# Journal de l'agent BOUTIQUE (menu SHOP) — LOBBY v5

Contrat : `docs/lobby_v5/CONTRAT_BOUTIQUE.md`. Fichiers à moi : `src/StarterPlayerScripts/ClientLobby/Boutique.lua`
(+ nouveaux modules), `docs/lobby_v5/boutique/` (images, patchs, compte rendu).

## OÙ J'EN SUIS
- [fait] Lecture (contrat, COMMUN, INTERFACES, DA, prompt v5, état des lieux, code, API.md de l'ÉCONOMIE).
- [fait] Plan (voir DÉCISIONS plus bas).
- [fait] Images maison : robux, trefle, halo, rayons, etincelle (docs/lobby_v5/boutique/images/, script generer_images.py).
- [fait] BoutiqueDeco.lua (briques visuelles + animateur unique).
- [fait, à relire] Boutique.lua réécrit (rail, en-tête, pages COINS/PASS/OFFERS/CRATES/SKIN SHOP, fiches, THANK YOU).
- [fait, à relire] BoutiquePages.lua (FEATURED, LUCK + fiche DETAILS, VIP, COLORS).
- [fait] COLORS : règle prise dans ctx.modules.Inventaire (M.couleur, M.famille, M.acheterCouleur, M.couleurPastille...).
- [fait] Relecture (équilibre des blocs, noms libres, ordre des locals), COMPTE_RENDU.md. MISSION FINIE.

## Journal daté
- 2026-12-13 : début de la mission (pas de reprise : dossier vide).
- 2026-12-13 : lecture faite (contrat, COMMUN, INTERFACES, DA, prompt v5, état des lieux, Boutique/Style/Panneaux/Etat/
  Hud/LobbyCommun/Caisses/Ouverture/Monde, règle Roblox « paid random items » relue par http_get : une luck doit être
  expliquée EN CHIFFRES avant l'achat ; chances arrondies -> phrase « rounded » ; chances à jour quand elle est active).
  ÉCONOMIE n'a pas encore publié `docs/lobby_v5/economie/API.md` : je code contre INTERFACES §2-4, en gardant tout
  facultatif (section cachée si le produit manque).
- DÉCISIONS (plan) :
  - Onglets en RAIL VERTICAL à gauche (icône + mot), 8 rubriques : FEATURED (accueil, par défaut), CRATES (SKIN SHOP en
    pays restreint), LUCK (cachée si restreint), VIP, COLORS, PASS, COINS, OFFERS. Raison : 8 rubriques ne tiennent pas
    en pilules horizontales au téléphone (traductions longues) ; un rail tient en 478 de haut (plus petit téléphone).
  - Solde de pièces + pilule de luck active (trèfle + x2 + minuteur) dans l'EN-TÊTE du panneau (à gauche de la croix).
  - FEATURED : bannière qui tourne (6 s, flèches + points, pause au survol) entre 2-3 offres phares : CHRISTMAS CRATE
    (Noël), VIP, LUCK (secours : PREMIUM PASS, COLORS) ; dessous 3 cartes rapides (STARTER PACK / COLORS / PREMIUM /
    meilleur pack de pièces / 2X COINS).
  - Images maison (numpy, script dans boutique/images/) : robux (icône), trefle, halo, rayons, etincelle. Chaque image
    a un secours dessiné si son ID est vide (le pilote remplit `D.IMAGES` dans BoutiqueDeco.lua).
  - Modules neufs : `ClientLobby/BoutiqueDeco.lua` (cartes riches, reflets, halos, étincelles, bouton prix, caisse 3D,
    bannière, animateur unique) et `ClientLobby/BoutiquePages.lua` (FEATURED, LUCK + fiche DETAILS, VIP, COLORS).
- 2026-12-13 : API.md de l'ÉCONOMIE lu (luck LUCK_3H/1D/3D/PERM, VIP game pass, couleurs COULEUR_*). BoutiqueDeco
  écrit, Boutique.lua réécrit, BoutiquePages.lua écrit. Coupure de session (limite d'usage) puis reprise : fichiers
  vérifiés complets. Le pilote signale l'API couleurs de l'INVENTAIRE (ctx.modules.Inventaire) : je m'en sers.
- 2026-12-13 : COLORS branché sur l'INVENTAIRE ; carte large de la luck permanente ; écarts entre cartes ; plaque VIP
  aux teintes de TitreVIP ; noms de caisses laissés tels quels (traduits par le dictionnaire) ; compte rendu écrit.
- 2026-12-13 (retour du pilote après Play, PC 1096x548) : 3 corrections. 1) Bannière : flèches + points en haut à
  droite (ils couvraient le bouton CHANCES), visuel des diapos décalé dessous. 2) Rail : pastille « NEW » plus petite,
  sur le bord haut du bouton (elle mangeait la fin de « COLORS »). 3) D.arme3D : la caméra recule du rapport
  hauteur / largeur du cadre (+12 %), recalculé à chaque image et au changement de taille (canon du RGX coupé à droite).
  IDs de D.IMAGES remplis par le pilote : gardés.
