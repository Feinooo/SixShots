# Lot de 10 Sheriffs RARE — Compte Rendu Technique

Date : 2026-12-14
Rareté : **RARE** (`prix = 500`, `rarete = "RARE"`, `source = "caisse"`, `profil = "Basique"`, `finisher = "Ragdoll"`, `couteauBase = true` — Sheriff uniquement, couteau Classic).
Scripts Blender : `forge_rare.py`, `build_lot_rare.py` (et `Sovereign/build_sovereign.py`).
Tous les modèles respectent le contrat SixShots : 8 marqueurs exacts, grue zéro-collision à 80°, 6 cartouches séparées (`Barillet_Cartouche_1..6`), visée ADS alignée 3 points, atlas PBR Cycles 1024×1024 sur les 13 pièces PBR, et `Enum.Material.Neon` sur `Corps_Lueur` & `Barillet_Lueur` (`CouleursFixes = true`).

## Catalogue complet et Asset IDs Roblox (`userId: 1582569757`)

| Skin | Silhouette & Thème | Triangles | Modèle FBX (Model) | Couleur (Image) | Métal (Image) | Rugosité (Image) | Normale (Image) | Lueur Neon RGB |
|---|---|---:|---|---|---|---|---|---|
| **Sovereign** | Acier indigo-nuit, or impérial, évents & couronne (reclassé RARE) | 8 412 | `126937083840236` | `140482386876116` | `92564055650638` | `85329133908489` | `139908746024555` | `(168, 72, 255)` |
| **Glacier** | Argent givré, ailerons bleu glacier, crête 3 éclats de glace, barillet hex | 7 496 | `119519156831623` | `75014560942858` | `118042386701441` | `107670690371602` | `133682749633333` | `(72, 226, 255)` |
| **Venom** | Gunmetal olive, 4 ouïes branchiales lumineuses, crocs, crête dorsale crantée | 7 896 | `90936647143517` | `74720661716681` | `112581419533753` | `122751448964829` | `139138205687560` | `(96, 255, 64)` |
| **Solaris** | Bronze cuivré, or solaire, crosse ivoire, pont ventilé surélevé à 5 arches | 7 758 | `137640870015411` | `79558802530376` | `117853726341429` | `132576700080113` | `92653347184826` | `(255, 178, 42)` |
| **Crimsonite** | Acier anthracite, double ailerons supérieurs cramoisis, lame basse, crosse carbone | 7 618 | `115372121862054` | `123220157475055` | `139827746274263` | `139070211686877` | `103311027114841` | `(255, 48, 76)` |
| **Sakura** | Céramique rose nacrée, garde Tsuba or rose, canon katana effilé, crosse bois prune | 7 678 | `137330731671315` | `74939244031269` | `76159314010916` | `105962770192409` | `90344273554110` | `(255, 112, 196)` |
| **Cobalt** | Alliage cobalt, canon railgun bi-poutre à 3 étriers chrome et cœur électrique | 7 614 | `108995662262799` | `79443846377679` | `133023838100628` | `95945618944704` | `93840752837220` | `(48, 178, 255)` |
| **Viper** | Titane furtif F-117 facetté diamant, bronze champagne, 3 évents dorsaux | 7 280 | `72235536797436` | `79432858986189` | `105717584902182` | `99817449566544` | `118175774084083` | `(36, 245, 182)` |
| **Nebula** | Violet stellaire, 3 anneaux orbitaux argent-lavande, 2 colliers lumineux magenta | 7 942 | `73720402631915` | `134713694814825` | `118113677681938` | `74523976566046` | `77797575727242` | `(226, 78, 255)` |
| **Aegis** | Platine blindé, 4 créneaux or antique, bouche forteresse, crosse émeraude bouclier | 8 238 | `134923996273603` | `80965843380158` | `129352396799397` | `115677112780869` | `113070342659301` | `(64, 248, 212)` |

## Vérifications effectuées
- **Blender** : 0 erreur de contrat sur les 9 nouveaux modèles (7 280 à 8 238 tris, budget 4 000–8 500) ; corrections pré-export sur alésages de bouche, dégagement tige d'éjection et médaillon de crosse (`Venom`, `Cobalt`, `Viper`).
- **Roblox Studio (Edit)** : 9 nouveaux modèles installés dans `ReplicatedStorage.SheriffMesh_<Id>` (`pbr=13`, `neon=2`, `mark=8`, `scaleFactor=8.743`, ~2,3 studs de long en jeu).
- **Scripts synchronisés** : Studio (`ServerScriptService.Script`, `ReplicatedStorage.LobbyCommun`) et dépôt local (`src/ServerScriptService/ArenaServer.server.lua`, `src/ReplicatedStorage/LobbyCommun.lua`), sans modification des probabilités de caisses (`C.CAISSES`).
- **Playtest** : 0 erreur console, 10/10 `ArenaModeles.Sheriff_<Id>` construits, 10/10 cartes **RARE** vertes dans l'Inventaire, test live en arène avec `Cobalt` (vue FPS + carte HUD verte RARE + 2 tirs -> 4/6 cartouches visibles + synchronisation rotation barillet/lueur = `0.9999999`).
