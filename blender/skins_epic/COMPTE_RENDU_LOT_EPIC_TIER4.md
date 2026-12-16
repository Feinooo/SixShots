# Compte Rendu — Lot **ÉPIQUE (Tier 4 Violet)** : 10 Sheriffs à Réacteur Cinétique & Noyau Gyroscopique

Date : 2026-12-15  
Place Roblox Studio : `[🎄 Événement] Revolvers à six balles` (`placeId: 74278297522896`, `universeId: 10780163284`)

---

## 1. Palier ÉPIQUE (Tier 4 Violet) — Montée en gamme au-dessus du RARE

| Palier | Clé | Quantité | Cinématique 3D | Animations & Audio | Finisher |
| :--- | :--- | :---: | :--- | :--- | :--- |
| Tier 1 | `COMMON` | 5 | Statique | Basique | `Ragdoll` |
| Tier 2 | `UNCOMMON` | 10 | Sculpté PBR + néons fixes | Basique | `Ragdoll` |
| Tier 3 | `RARE` | 10 | Ailes mobiles + glissière + 5 néons | `AnimsRare` (demi-tour, 2 tours barillet, crescendo kills) | `FinisherRare` (~1,65 s, pulse + 28 éclats) |
| **Tier 4** | **`EPIC`** | **10** | **Ailes 44° + glissière fendue double-rail + NOYAU GYROSCOPIQUE ROTATIF (`Corps_Noyau` + `Corps_Noyau_Lueur` en contre-rotation 1,5×) + 6 néons** | **`AnimsEpic` (spin 360°, overdrive 4,3 s avec 3 tours barillet, vitesse/lévitation du noyau qui monte avec les kills 1→5+, flash+anneau d'onde de bouche)** | **`FinisherEpic` (~2,25 s, « Singularity Collapse » : sceau au sol, pilier compressif, 2 anneaux gyroscopiques orbitaux, lévitation +1,15 stud, implosion + double onde + vortex 36 éclats)** |

---

## 2. Les 10 Sheriffs **ÉPIQUES (Tier 4)** — Géométrie, PBR & 50 Asset IDs Open Cloud

Tous les modèles ont été sculptés via `forge_epic_v1.py` + `build_lot_epic_tier4.py`, vérifiés à **0 erreur** (< 8 500 tris, 17 `MeshPart` PBR + 6 `MeshPart` `Neon` + 11 marqueurs dont `Marqueur_AxeMobile_G/D` et `Marqueur_AxeNoyau`), uploadés en lot (**50 assets** : 10 Models + 40 Images PBR), et installés sous `game.ReplicatedStorage.SheriffMesh_<Id>`.

- **Taille brute dans `ReplicatedStorage`** : `(0.08, 0.26, 0.34–0.35)` studs (normalisée automatiquement à **2,3 studs** crosse-bouche par `ArenaServer.construireArmeMesh`).

| # | Skin | Tris | Noyau & Palette | Accent Néon (`AccentRGX`) | Model ID | ColorMap | MetalnessMap | RoughnessMap | NormalMap |
| :-: | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | **Astral** | 8 072 | Anneau astrolabe • Indigo Cosmique + Or Stellaire | Cyan Stellaire `(74, 232, 255)` | `93663873876009` | `115791746407729` | `82715461805407` | `137270325476999` | `116889518957947` |
| 2 | **Obsidian** | 8 390 | Prisme magma • Basalte + Cuivre Noirci | Lave Incandescente `(255, 86, 24)` | `79793874645964` | `137221915706862` | `138190504690925` | `91102051888568` | `113634665017431` |
| 3 | **Seraph** | 8 084 | Prisme céleste • Ivoire Nacré + Or Blanc + Bleu Royal | Or Céleste `(255, 224, 96)` | `97591766832537` | `109129692285282` | `77776432054546` | `125250858619049` | `129731782963817` |
| 4 | **Specter** | 8 106 | Talisman stealth • Titane Fantôme + Argent Fumé | Émeraude Spectrale `(44, 255, 198)` | `99316654091790` | `132306916542865` | `80197141039621` | `93034705035349` | `99159288784623` |
| 5 | **Plasma** | 8 290 | Bobine plasma • Céramique Blanche + Graphite | Violet Plasma `(192, 68, 255)` | `95307957631242` | `126697372486770` | `75952480459513` | `90630288300415` | `102466001862670` |
| 6 | **Kitsune** | 8 064 | Talisman impérial • Porcelaine Blanche + Vermillon Laqué | Rose-Rouge Kitsune `(255, 58, 126)` | `114632996844204` | `139814227171890` | `129536878407773` | `98253023000197` | `130114585424015` |
| 7 | **Kraken** | 8 230 | Bobine abyssale • Acier Abysse + Bronze Patiné | Turquoise Abyssal `(24, 240, 224)` | `75645728676552` | `131694337822888` | `135891780224788` | `117473397577239` | `111381211904713` |
| 8 | **Titan** | 8 410 | Bobine lourde • Tungstène + Jaune-Ambre Industriel | Ambre Réacteur `(255, 174, 28)` | `70509710722550` | `81868663216278` | `84873791284816` | `114993768550178` | `85146742062146` |
| 9 | **Nova** | 8 032 | Anneau supernova • Violet Nébuleuse + Platine | Magenta Nova `(255, 72, 232)` | `137449459486588` | `138431680830705` | `108752202914206` | `129649177619042` | `84429794569941` |
| 10 | **Frostwyrm** | 8 294 | Prisme givre • Acier Glace + Bleu Polaire | Bleu Cryo-Glace `(96, 198, 255)` | `102366115352854` | `107638159635762` | `132995067408932` | `82031931857482` | `74044114746150` |

Total uploadé : **50 assets** (10 Models + 40 Images PBR).

---

## 3. Scripts & Modules câblés (Studio + dépôt local)
- `ReplicatedStorage.AnimsEpic` ([AnimsEpic.lua](file:///C:/Users/User/Documents/SixShots/src/ReplicatedStorage/AnimsEpic.lua))
- `ReplicatedStorage.FinisherEpic` ([FinisherEpic.lua](file:///C:/Users/User/Documents/SixShots/src/ReplicatedStorage/FinisherEpic.lua))
- `ReplicatedStorage.AnimsSkins` ([AnimsSkins.lua](file:///C:/Users/User/Documents/SixShots/src/ReplicatedStorage/AnimsSkins.lua))
- `ReplicatedStorage.LobbyCommun` ([LobbyCommun.lua](file:///C:/Users/User/Documents/SixShots/src/ReplicatedStorage/LobbyCommun.lua))
- `ServerScriptService.Script` ([ArenaServer.server.lua](file:///C:/Users/User/Documents/SixShots/src/ServerScriptService/ArenaServer.server.lua))
- `StarterPlayerScripts.Finishers` ([Finishers.client.lua](file:///C:/Users/User/Documents/SixShots/src/StarterPlayerScripts/Finishers.client.lua))
- `StarterPlayerScripts.ClientJeu` ([ArenaJeu.client.lua](file:///C:/Users/User/Documents/SixShots/src/StarterPlayerScripts/ArenaJeu.client.lua))
- `StarterPlayerScripts.ClientLobby.Vitrine` ([Vitrine.lua](file:///C:/Users/User/Documents/SixShots/src/StarterPlayerScripts/ClientLobby/Vitrine.lua))

---

## 4. Vérification Playtest & Correctifs
- **Serveur (`ArenaModeles`)** : `COMMON=5`, `UNCOMMON=10`, `RARE=10`, `EPIC=10`, `LEGENDARY=1`, `MYTHIC=6`, `LIMITED=1`, `SEASON1=1` (**44 Sheriffs** au total) ; 10/10 modèles Épiques conformes (`Profil=Epic`, `Finisher=Epic`, `AccentRGX=OK`, `AxeMobileG/D=OK`, `AxeNoyau=OK`, `17` PBR, `6` Néon, `6` cartouches).
- **Inventaire & Vitrine 3D** : 10 cartes violettes **ÉPIQUE** vérifiées en jeu + Vitrine 3D **ASTRAL** + **FinisherEpic** validé visuellement en Phase 1 (lévitation + pilier + 2 anneaux orbitaux) et Phase 2 (implosion Singularity + anneau aérien oblique + onde au sol + 36 éclats, `47` descendants).
- **Télémétrie cinétique live (`Astral`)** : ailes symétriques `36.5° / 36.5°`, glissière `0.0246 stud`, **double-rotation du noyau** `172.9°` / `176.6°` + lévitation `0.0066 stud`, barillet `176.4°`, Néon `[2.27 .. 2.82]` ; **0 erreur console**.
- **Correctifs faits en amont** : optimisation budget triangles sur `Obsidian` (8 582 → **8 390 tris**) et `Titan` (8 498 → **8 410 tris**).
