# Produits Robux à créer (agent ÉCONOMIE, LOBBY v5) — pour le pilote (Open Cloud)

Expérience : la même que les produits du 2026-12-11 (10780163284). 8 **developer products** + 1 **game pass** (VIP).
Après création : mettre chaque ID dans `C.ID_PRODUITS` (`src/ReplicatedStorage/LobbyCommun.lua`, après mon patch :
`LUCK_3H = 0, ...` -> les vrais ID). Tant qu'un ID vaut 0, le menu répond « Coming soon » et rien ne casse.
Le nom et la description ci-dessous sont **exactement** ceux de `C.PRODUITS` (anglais simple, honnête).

Règle Roblox des objets aléatoires payants : une luck **change des chances** -> c'est un « paid random item ». Les 4
LUCK ont `aleatoire = true` : cachées et refusées dans les pays où c'est interdit (PolicyService), et la description
explique l'effet EN CHIFFRES (x2 / x1.5, quelles raretés). Le VIP et les couleurs ne sont pas aléatoires : tous pays.

| cle (`C.ID_PRODUITS`) | type Roblox | nom | prix | icône proposée |
|---|---|---|---|---|
| `LUCK_3H` | developer product | 2X Luck - 3 Hours | 9 | trèfle à 4 feuilles vert émeraude sur fond nuit, gros « 2X » champagne, petit sablier + « 3H » |
| `LUCK_1D` | developer product | 2X Luck - 1 Day | 19 | même trèfle, « 2X », sablier + « 1D » (fond un peu plus clair) |
| `LUCK_3D` | developer product | 2X Luck - 3 Days | 39 | même trèfle, « 2X », sablier + « 3D », halo doré plus large (meilleure valeur) |
| `LUCK_PERM` | developer product | 1.5X Luck - Forever | 129 | trèfle DORÉ (laiton champagne), « 1.5X » + signe infini, étincelles |
| `VIP` | **game pass** | VIP | 79 | la plaque « VIP » du jeu : laiton champagne, liseré clair, reflet en biais, sur fond nuit (même dessin que le titre au lobby, `ClientLobby/TitreVIP.lua`) |
| `COULEUR_RGX_Crimson` | developer product | RGX Crimson | 10 | rendu du revolver RGX en rouge (255, 36, 66) sur fond nuit (même cadrage que les portraits de skins) |
| `COULEUR_RGX_Cobalt` | developer product | RGX Cobalt | 10 | rendu du RGX en bleu (30, 144, 255) |
| `COULEUR_RGX_Gold` | developer product | RGX Gold | 10 | rendu du RGX en or (255, 208, 38) |
| `COULEUR_RGX_Violet` | developer product | RGX Violet | 10 | rendu du RGX en violet (184, 51, 255) |

Icônes : 512 x 512, dessinées maison (le trèfle de la boutique, `docs/lobby_v5/boutique/images/trefle.png`, peut servir
de base ; les RGX : le modèle du jeu `ArenaModeles.Sheriff_RGX_<couleur>` ou la scène Blender du RGX). Rien d'un autre jeu.

## Descriptions (à copier telles quelles)

**LUCK_3H** — 2X LUCK for 3 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled
(the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps
running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left
(30 days max).

**LUCK_1D** — 2X LUCK for 24 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled
(the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps
running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left
(30 days max).

**LUCK_3D** — 2X LUCK for 3 days: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled
(the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps
running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left
(30 days max).

**LUCK_PERM** — 1.5X LUCK forever: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is
multiplied by 1.5 (the most common prize of the crate gets less). The game shows the new odds. Lucks do not add up:
while a 2X LUCK is running, the 2X is used.

**VIP** (game pass) — A shiny VIP title above your name in the lobby, seen by everyone, and a VIP tag in the chat.
Just for style: it gives no advantage in matches.

**COULEUR_RGX_Crimson** — The Crimson color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random.

**COULEUR_RGX_Cobalt** — The Cobalt color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random.

**COULEUR_RGX_Gold** — The Gold color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random.

**COULEUR_RGX_Violet** — The Violet color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random.

## Après la création
- Game pass VIP : le mettre « en vente » (79 R$ depuis le 2026-12-22) ; il apparaît aussi sur la page du jeu (normal : rien d'aléatoire).
- Les 4 LUCK ne doivent PAS être des game pass (ils seraient achetables sur la page du jeu dans les pays restreints).
- Vérifier en Studio : `Et.acheter("LUCK_3H")` ouvre la fenêtre Roblox au bon prix (achat de test gratuit en Studio).
