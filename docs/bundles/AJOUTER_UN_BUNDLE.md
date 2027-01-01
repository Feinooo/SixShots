# Un bundle : où est quoi, comment en ajouter un (2027-01-01)

Un bundle = un Sheriff **et** le couteau qui va avec. Ce sont deux objets du catalogue, reliés par le champ `paire` du Sheriff (pourquoi, et quelles chances : [ECONOMIE_BUNDLES.md](ECONOMIE_BUNDLES.md)). HOLLYQUILL reste à part : un seul objet, deux armes.

| | WINGBEAT (LEGENDARY) | BIG CATCH (EPIC) | LAST TRAIN (MYTHIC) |
|---|---|---|---|
| Objets | `S:Wingbeat` + `K:K_Monarch` | `S:BigCatch` + `K:K_BigCatch` | `S:LastTrain` + `K:K_LastTrain` |
| Modèle (`ReplicatedStorage`) | `SheriffMesh_Wingbeat` | `SheriffMesh_BigCatch` | `SheriffMesh_LastTrain` |
| Gestes, tir, série, sons | `AnimsSheriffWingbeat` | `AnimsSheriffBigCatch` | `AnimsSheriffLastTrain` |
| Finisher | `FinisherSheriffWingbeat` (METAMORPHOSIS) | `FinisherSheriffBigCatch` (GULP) | `FinisherSheriffLastTrain` (ONE WAY TICKET), puis `FinisherSheriffLastTrainNuit` (NIGHT EXPRESS) à 5 kills et plus |
| Décors du finisher | `SheriffWingbeatEffets` | `SheriffBigCatchEffets` | `SheriffLastTrainEffets`, `SheriffLastTrainNuitEffets` (et `LastTrainEffets`, celui du couteau) |
| Sons, images | préfixe `SW_` | préfixe `SB_` | préfixe `SL_`, `OW_`, `NE_` |

**Piège des noms** : `AnimsBigCatch`, `FinisherLastTrain`, `LastTrainEffets`… sont ceux du **couteau**. Ceux du Sheriff disent toujours « Sheriff ».

## Ajouter un Sheriff premium

1. **Le modèle** : un dossier dans `blender/bundles/<nom>/sheriff/`, d'après [CONTRAT_SHERIFFS.md](CONTRAT_SHERIFFS.md) (pièces, repères, budget, cartes 2048, `fiche.json`).
2. **Les envois** (Open Cloud, un par fichier, IDs dans [identifiants.json](identifiants.json)) : le FBX et les cartes, les décors du finisher, les images, les sons.
3. **Dans Studio, en Edit** : coller [outils/installer.lua](outils/installer.lua), puis appeler `_G.poserSheriff` avec les options ci-dessous, et `_G.poserEffets`.
4. **Une ligne à chaque endroit** : `SkinsPremium.FICHES` (modules, décors, réglages de prise), `SKINS` dans `ArenaServer.server.lua`, `C.OBJETS` (avec `paire`), `C.SORTIES` et les listes de caisses dans `LobbyCommun.lua`, `EFFETS`, `ANCRES` et `VITRINE` dans `CouleursSkins.lua`.
5. **Les textes** : `docs/lobby_v5/traductions/` (15 langues), pour tout nouveau texte affiché.
6. **Essayer** : [outils/essai.lua](outils/essai.lua) ajoute de petits modules de test (`ZZ_…`) ; les retirer avant d'enregistrer la place (`_G.SANS_ESSAI()`).

### Réglages d'installation retenus (essayés dans le jeu)

| Sheriff | Options |
|---|---|
| Wingbeat | `emissif = { force = 0.5, teinte = (235, 118, 20), parties = { { "Barillet", 0.45, (60, 196, 140) } } }` ; `unis = { { "Barillet_Point_", (216, 166, 72), SmoothPlastic } }` |
| LastTrain | `emissif = { force = 0, teinte = (235, 96, 24) }` (la force est montée par le module avec la série de kills) ; `unis = { { "Lueur_Foyer", (70, 16, 6), Neon, 0, false } }` |
| BigCatch | aucune |

## Ajouter une couleur à 10 Robux

1. Dans `blender/bundles/<nom>/couleurs/` : `<Id>_<Couleur>_Couleur.png` (et `_Metal.png` si le métal change), `_Icone.png`, et `palettes.json`. Un Sheriff de bundle a **les mêmes couleurs que son couteau** : même nom, même pastille, mêmes teintes d'effets.
2. `blender/bundles/rassembler_couleurs.py` réunit les palettes et vérifie qu'elles sont d'accord avec celles du couteau.
3. Envoyer les textures (IDs dans [couleurs/textures.json](couleurs/textures.json)), créer le produit à 10 Robux avec l'icône (ID dans [couleurs/produits.json](couleurs/produits.json)).
4. `blender/couleurs/vers_luau.py` refait `PalettesCouleurs.lua` (ne jamais l'écrire à la main). Une couleur sans texture envoyée n'y est pas écrite.
5. Dans Studio : [outils/couleurs.lua](outils/couleurs.lua) pose `ReplicatedStorage.SkinsSA.<Id>_<Couleur>.Arme`.
6. La lumière de la vitrine : `CouleursSkins.VITRINE[<id>] = min(1 ; 0,24 / Y85)`, où Y85 est la luminance linéaire que 85 % des points de la carte de couleur ne dépassent pas.

## Les contrôles automatiques

Chaque module a son banc : le vrai code du jeu, joué hors de Roblox. À relancer après toute modification, avec le Python de Blender (`-I -B`).

- Gestes : `gestes/bigcatch/banc/simuler.py`, `gestes/lasttrain/banc/banc.py`, `gestes/wingbeat/simuler.py --images-en-ligne`.
- Finishers : les bancs de `finishers/*/` (voir le `NOTES.md` de chacun).
- Chances des caisses : `calculs/calculs_bundles.py`.

## Ce qu'il faut savoir

- **Première image d'un finisher en gris** : une texture posée pour la première fois sur une pièce met 1 à 3 secondes à s'afficher. `PretChargement` garde donc l'image du finisher dessinée dans sa petite vue cachée (`SkinsPremium.peinture`), et le finisher a des couleurs de secours tant que `OutilsPremium.prete(image)` dit non.
- **Un finisher ne cache jamais un adversaire plus d'un quart de seconde.** Une grosse pièce (chrysalide, billet) s'efface quand quelqu'un est derrière : `OutilsPremium.adversaireDerriere(f, passe)`, où `passe(p)` dit si le regard vers le point `p` traverse la pièce.
- **Mort prédite** : chez le tireur, le finisher part avant la réponse du serveur, et la vraie victime, cachée, continue de courir un instant. Pour la voir en Play : `settings().Network.InboundNetworkMinDelayMs` et `OutboundNetworkMinDelayMs` à 90, puis **les remettre à 0** (Studio garde ce réglage d'une fois sur l'autre).
- **Le finisher spécial « 5 kills et plus »** est réservé aux MYTHIC, aux skins d'événement et de saison.
- **Les collisions des maps** sont des blocs invisibles (`Col_…`) : un finisher qui cherche un mur ou un plafond doit les lire, pas le décor visible.
