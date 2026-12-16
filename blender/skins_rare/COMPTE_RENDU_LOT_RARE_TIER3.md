# Compte Rendu — Lot **RARE (Tier 3)** & Refonte de l'Échelle 6 Raretés

Date : 2026-12-15  
Place Roblox Studio : `[🎄 Événement] Revolvers à six balles` (`placeId: 74278297522896`, `universeId: 10780163284`, version sauvegardée : **523**)

---

## 1. Refonte de l'échelle des 6 raretés principales

L'échelle complète passe désormais de **Commun** à **Mythique** (`LIMITED` rang 7 et `SEASON1` rang 8 conservés) :

| Rang | Clé | Couleur | Contenu Sheriff actuel | Niveau d'animations & effets |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `COMMON` | Gris | **5 armes du début du jeu** (`Service`, `Frontier`, `Marshal`, `Ironclad`, `Tactical`) | Standard |
| 2 | `UNCOMMON` | Vert | **10 armes sculptées PBR récentes** (`Sovereign`, `Glacier`, `Venom`, `Solaris`, `Crimsonite`, `Sakura`, `Cobalt`, `Viper`, `Nebula`, `Aegis`) | Silhouette sculptée PBR + finition soignée |
| 3 | `RARE` | Bleu | **10 nouveaux Sheriffs cinétiques Tier 3** (`Valkyrie`, `Tempest`, `Phantom`, `Inferno`, `Chronos`, `Ronin`, `Pulse`, `Eclipse`, `Zenith`, `Vortex`) | **Ailettes latérales mobiles**, **culasse mobile**, **5 zones Néon réactives teintées**, **sortie / inspection / repos dédiés**, **sonorité multicouche + crescendo kills 1–5+**, **Finisher Tier 3 (`FinisherRare`)** |
| 4 | `EPIC` | Violet | Prêt pour la prochaine vague | Marge nette prévue au-dessus du Rare |
| 5 | `LEGENDARY` | Or | `Prime` | Niveau supérieur (effets + finisher dédiés) |
| 6 | `MYTHIC` | Rose / Rubis | `Noel`, `Reaver`, `SakuraMythic`, `SovereignMythic`, `AegisMythic`, `EclipseMythic` (existant) | Sommet cinématique & VFX complets |

- Zéro référence résiduelle à `VERY_RARE` dans le code (`LobbyCommun`, `Script`, `ClientMenu`, `ClientJeu`, `ClientLobby.Ouverture`, `ClientLobby.Admin`).
- Ajout de la clé `["COMMON"]` dans les **15 langues** de `ReplicatedStorage.Traductions` (Studio + dépôt local `src/ReplicatedStorage/Traductions/`).
- Somme des probabilités vérifiée à **100,000 %** sur les 6 caisses (`Starter`, `Outlaw`, `Bounty`, `Vault`, `Noel`, `NoelX2`).

---

## 2. Les 10 Sheriffs **RARE (Tier 3)** — Géométrie, PBR & 50 Asset IDs Open Cloud

Tous les modèles ont été sculptés via `forge_rare_v2.py` + `build_lot_rare_tier3.py`, vérifiés à **0 erreur** (alésage de canon débouchant, budget < 8 500 triangles, 16 `MeshPart` PBR + 5 `MeshPart` `Neon` + 10 marqueurs dont `Marqueur_AxeMobile_G/D`), uploadés en lot (50 assets : 10 Models + 40 Images PBR), puis installés sous `game.ReplicatedStorage.SheriffMesh_<Id>`.

- **Taille brute dans `ReplicatedStorage`** : `(0.08, 0.26, 0.34–0.35)` studs (normalisée automatiquement à **2,3 studs** crosse-bouche par `ArenaServer.construireArmeMesh`).

| Skin | Tris | Palette & Accent Néon (`AccentRGX`) | Model ID | ColorMap ID | MetalnessMap ID | RoughnessMap ID | NormalMap ID |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Valkyrie** | 8 260 | Blanc Perle + Or Champagne + **Cyan Ciel** `(64, 214, 255)` | `102376032969792` | `72047452191336` | `73298288510710` | `135981010450979` | `127832829047866` |
| **Tempest** | 8 174 | Acier Tempête + Cuivre Bronze + **Bleu Orage** `(56, 156, 255)` | `135042034624029` | `92856140068867` | `133955057354660` | `83905202562495` | `84337513383280` |
| **Phantom** | 7 906 | Titane Cendre + Indigo Nuit + **Violet Spectral** `(148, 82, 255)` | `83189491330555` | `70424314865535` | `96131098714321` | `127193515941390` | `97664503092392` |
| **Inferno** | 8 382 | Acier Forgé + Bronze Chaleur + **Magma Orange** `(255, 118, 28)` | `82047640143443` | `90781663432820` | `102899497881252` | `99189948298442` | `139787402863673` |
| **Chronos** | 8 332 | Sarcelle Sombre + Or Horloger + Ivoire + **Menthe Temporelle** `(46, 244, 208)` | `73698794274236` | `124898668856856` | `128274659310252` | `89175854044767` | `123805081397634` |
| **Ronin** | 8 032 | Céramique Cramoisie + Argent Forgé + **Corail Néon** `(255, 62, 94)` | `73186719103441` | `84491235744708` | `96576240647619` | `136818037226396` | `88706087036460` |
| **Pulse** | 8 278 | Céramique Blanche + Graphite Usiné + **Volt Lime** `(142, 255, 44)` | `114265112572425` | `128822330221129` | `88379309741353` | `73353621292188` | `108150618449135` |
| **Eclipse** | 8 264 | Obsidienne Indigo + Or Rose + **Magenta Solaire** `(255, 92, 214)` | `77216248652622` | `77405880457305` | `120038009305087` | `86494456147768` | `83676207360747` |
| **Zenith** | 8 416 | Carbone Prestige + Or Solaire + **Ambre Électrique** `(255, 204, 46)` | `78493015974323` | `98749679641193` | `138926794251952` | `108885876751538` | `131518686773863` |
| **Vortex** | 8 262 | Titane Platine-Ardoise + Sarcelle + **Émeraude Néon** `(34, 248, 138)` | `72146751578507` | `76210843157127` | `133586325675470` | `112287518079767` | `138834158172984` |

Total uploadé : **50 assets** (10 Models + 40 Images PBR).

---

## 3. Animations cinétiques (`AnimsRare`) & Finisher Tier 3 (`FinisherRare`)

- **`ReplicatedStorage.AnimsRare`** (`src/ReplicatedStorage/AnimsRare.lua`) :
  - Déploiement cinétique symétrique des volets latéraux (`Corps_Mobile_G/D` + `Corps_Mobile_Lueur_G/D`) autour de `AxeMobileG` / `AxeMobileD`.
  - Recul de culasse (`Corps_Glissiere` + `Corps_Glissiere_Lueur`) sur tir, inspection et sortie.
  - Respiration Néon vivante (`Corps_Lueur`, `Barillet_Lueur`, etc.) teintée sur `AccentRGX` avec surintensité au tir et en inspection.
  - Indexation cumulative du barillet (60° par tir), décompte/éjection/rechargement des 6 cartouches, flash de bouche et étincelles teintées (`M.tir`, `M.tirDistant`), audio multicouche + crescendo de kills (1 à 5+).
- **`ReplicatedStorage.FinisherRare`** (`src/ReplicatedStorage/FinisherRare.lua`) :
  - **« Kinetic Pulse / Energy Shatter »** (~1,65 s, `CACHE = 0.42`), teinté dynamiquement sur l'`AccentRGX` de chaque skin : anneau d'onde de choc à l'impact, balayage énergétique ascendant, implosion/éclatement en ~28 éclats Néon/Verre, halo au sol + étincelles ascendantes et accord cristallin.
- Intégré dans `AnimsSkins`, `Finishers`, `ClientJeu` (`sortieSheriffRare`, `inspectionSheriffRare`, `attenteRare`), `ClientLobby.Vitrine` et `ServerScriptService.Script` (`construireArmeMesh`).

---

## 4. Vérification Playtest & Corrections effectuées

- **Vérification serveur** : `COMMON=5`, `UNCOMMON=10`, `RARE=8`, `LEGENDARY=1`, `MYTHIC=6`, `SEASON1=1`, `LIMITED=1` ; les 8 modèles `ArenaModeles` affichent `Profil=Rare Finisher=Rare Accent=OK AxeG=OK AxeD=OK PBR=16 Lueur=5 Cart=6`.
- **Vérification visuelle en jeu** :
  - Inventaire : 8 cartes **RARE** (bleu), 10 cartes **PEU COMMUN** (vert), 5 cartes **COMMUN** (gris).
  - Vitrine 3D (`Valkyrie`) + **FinisherRare** capturé en FPS (sphère d'énergie cyan, onde au sol, 28 éclats, `ArenaFinishers=FinisherRare(34 desc)`).
- **Télémétrie cinétique en temps réel (`inspection` + `tir` sur `Valkyrie`)** :
  - `maxWingG = 39.7°`, `maxWingD = 39.7°`, `maxSlide = 0.0230 studs`, `maxCylinder = 172.4°`, `lumRange = [1.82 .. 2.42]`.
- **Console** : **0 erreur script** côté Serveur et Client.
- **Correctifs appliqués en cours de route** :
  - Alésage booléen ajouté sur les bagues de bouche de `Valkyrie`, `Chronos` et `Eclipse` pour garder le canon creux.
  - Réduction du biseau des petites bobines de `Tempest` (8 590 → **8 174 tris**).
  - Lecture des attributs cinétiques via `vue.attributs` dans `AnimsRare.lua`.
  - Ajout de la traduction `["COMMON"]` dans les 15 langues non-anglaises de `ReplicatedStorage.Traductions`.
