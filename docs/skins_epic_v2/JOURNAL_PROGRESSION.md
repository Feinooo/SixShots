# Journal de Progression — Refonte Complète des 10 Skins Épiques v2 (Sheriff)

> Place Studio : `74278297522896` (Univers `10780163284`, Créateur `1582569757`)
> Statut global : **10/10 modèles 3D bakés PBR 1024 px, validés sur 4 angles, uploadés & installés dans Studio ; 60/60 sons synthétisés, uploadés & câblés ; 7/7 scripts Luau mis à jour.**

---

## 1. Inventaire Complet des 50 Assets 3D & PBR (10 Modèles + 40 Cartes PBR)

| Skin | Titre | Tris | Pièces | Modèle FBX (`Model`) | Couleur (`ColorMap`) | Métal (`MetalnessMap`) | Rugosité (`RoughnessMap`) | Normale (`NormalMap`) | Lueur (`Neon` RGB) | Statut |
|---|---|---:|---:|---|---|---|---|---|---|---|
| **Astral** | Astrolabe Céleste | 12 216 | 18 | `109025160109902` | `123663807539070` | `133514938577892` | `139601604310229` | `122627721808884` | `(110, 232, 255)` | Approuvé & Installé |
| **Obsidian** | Forge Basaltique | 11 564 | 18 | `133252888171756` | `97550853104766` | `130924994264293` | `120445688302732` | `120948651417067` | `(255, 96, 26)` | Approuvé & Installé |
| **Seraph** | Reliquaire Séraphique | 10 988 | 20 | `139256618444061` | `98507221786246` | `88664929056284` | `81977246863241` | `83913204428703` | `(255, 224, 118)` | Approuvé & Installé |
| **Specter** | Ombre Tactique | 10 976 | 17 | `88109731364976` | `117781902367756` | `96638823508217` | `110305771617358` | `131925436714966` | `(48, 255, 202)` | Approuvé & Installé |
| **Plasma** | Accélérateur Magnétique | 12 824 | 19 | `139058297578127` | `140679560264924` | `80899973607551` | `90407989624852` | `100477651731004` | `(196, 74, 255)` | Approuvé & Installé |
| **Kitsune** | Porcelaine & Ofuda | 11 368 | 18 | `94349637890773` | `86459246741267` | `83039193818525` | `117906749271838` | `129042861804829` | `(255, 76, 148)` | Approuvé & Installé |
| **Kraken** | Bathyscaphe & Laiton | 12 956 | 18 | `75555305989870` | `130957545120818` | `73104201719576` | `137279513191751` | `88206773549687` | `(28, 238, 224)` + Vitre `(140, 236, 232)` | Approuvé & Installé |
| **Titan** | Bélier Hydraulique | 11 664 | 18 | `96102021208738` | `77039705599070` | `70704282396156` | `140327971621377` | `100451850172524` | `(255, 174, 34)` | Approuvé & Installé |
| **Nova** | Prisme Solaire | 11 598 | 17 | `87401667607919` | `101789215719324` | `103342994944315` | `110830270797475` | `134679640805382` | `(255, 76, 224)` | Approuvé & Installé |
| **Frostwyrm** | Croc Boréal | 10 344 | 18 | `87450023895804` | `138426744191641` | `121820317863293` | `133761254727412` | `115699917025861` | `(92, 208, 255)` | Approuvé & Installé |

### Archive de sécurité dans Roblox Studio
Les 10 anciens modèles v1 ont été conservés intacts dans `ServerStorage` sous `SheriffMesh_<Id>_epic_v1_ancien`.

---

## 2. Pièces Articulées & Marqueurs Custom par Skin

| Skin | Pièces articulées dédiées | Marqueurs d'axe (`Marqueur_Axe*`) |
|---|---|---|
| **Astral** | `Corps_Astrolabe_Ext`, `Corps_Astrolabe_Int`, `Corps_Astrolabe_Lueur` | `Marqueur_AxeAstrolabe` |
| **Obsidian** | `Corps_Event_1`, `Corps_Event_2`, `Corps_Event_3`, `Corps_Foyer_Lueur` | `Marqueur_AxeEvent_1`, `Marqueur_AxeEvent_2`, `Marqueur_AxeEvent_3` |
| **Seraph** | `Corps_Plume_G`, `Corps_Plume_D`, `Corps_Plume_Lueur_G`, `Corps_Plume_Lueur_D`, `Corps_Halo` | `Marqueur_AxePlume_G`, `Marqueur_AxePlume_D`, `Marqueur_AxeHalo` |
| **Specter** | `Corps_Silencieux`, `Corps_Capot`, `Corps_Coeur_Lueur` | `Marqueur_AxeSilencieux`, `Marqueur_AxeCapot` |
| **Plasma** | `Corps_Bobine_1..4`, `Corps_Arc_Lueur` | `Marqueur_AxeBobine_1..4` |
| **Kitsune** | `Corps_Ofuda`, `Corps_Joue_G`, `Corps_Joue_D`, `Corps_Oeil_Lueur` | `Marqueur_AxeOfuda`, `Marqueur_AxeJoue_G`, `Marqueur_AxeJoue_D` |
| **Kraken** | `Corps_Aiguille`, `Corps_Valve`, `Corps_Hublot_Vitre`, `Corps_Hublot_Lueur` | `Marqueur_AxeAiguille`, `Marqueur_AxeValve` |
| **Titan** | `Corps_Verin_G`, `Corps_Verin_D`, `Corps_Capot_Titan`, `Corps_Manifold_Lueur` | `Marqueur_AxeVerin`, `Marqueur_AxeCapotTitan` |
| **Nova** | `Corps_Orbite_1`, `Corps_Orbite_2`, `Corps_Orbite_Lueur` | `Marqueur_AxeOrbite` |
| **Frostwyrm** | `Corps_Croc_G`, `Corps_Croc_D`, `Corps_Crete`, `Corps_Givre_Lueur` | `Marqueur_AxeCroc_G`, `Marqueur_AxeCroc_D`, `Marqueur_AxeCrete` |

---

## 3. Audio Personnalisé (60 fichiers WAV)

- Générateur : `audio/epic_v2/epic_v2_sons.py`
- Rapport QC détaillé : `audio/epic_v2/SONS.md` (60/60 conformes : -1,0 dBFS crête, 0 écrêtage, 0 clic de bord, <= 0,01 % > 9,5 kHz).
- Les 60 Asset IDs Open Cloud sont câblés dans `src/ReplicatedStorage/AnimsEpic.lua` (50 IDs : `Sortie`, `Inspect`, `Recharge`, `TirMeca`, `Kill` × 10) et `src/ReplicatedStorage/FinisherEpic.lua` (10 IDs : `Finisher` × 10).

---

## 4. Scripts Luau Mis à Jour (Dépôt + Studio)

1. `src/ReplicatedStorage/AnimsEpic.lua` <-> `ReplicatedStorage.AnimsEpic`
2. `src/ReplicatedStorage/FinisherEpic.lua` <-> `ReplicatedStorage.FinisherEpic`
3. `src/ReplicatedStorage/AnimsSkins.lua` <-> `ReplicatedStorage.AnimsSkins`
4. `src/ServerScriptService/ArenaServer.server.lua` <-> `ServerScriptService.Script`
5. `src/StarterPlayerScripts/ArenaJeu.client.lua` <-> `StarterPlayer.StarterPlayerScripts.ClientJeu`
6. `src/StarterPlayerScripts/Finishers.client.lua` <-> `StarterPlayer.StarterPlayerScripts.Finishers`
7. `src/StarterPlayerScripts/ClientLobby/Vitrine.lua` <-> `StarterPlayer.StarterPlayerScripts.ClientLobby.Vitrine`


---

## Patch Correctif (Sorties Épiques 100 % Originales + 50 Sons Kill Crescendo 1 -> 5)

- **Exclusivité Saison 1 (`Wyrmfire`) & `Hollyquill` restaurée à 100 %** :
  - `Nova` : suppression totale de `vrilleCanon` (dans `sortieEpic_Nova` et `inspectEpic_Nova`), remplacée par une **lévitation orbitale en courbe S** avec écartement des anneaux en apesanteur (`vrilleCanon` 100 % exclusif à `Hollyquill`).
  - `Frostwyrm` : suppression du dressé vertical + piqué (façon `Wyrmfire` S1), remplacée par une **fauche horizontale givrée rasante** gauche -> droite.
  - `Obsidian` : remplacée par un **balancier horizontal lourd d'enclume** ras de hanche + claquement pesant dans la paume.
  - `Titan` : remplacée par un **armement hydraulique plat en 2 temps** (compression puis poussée horizontale lourde).
  - `Kraken` : remplacée par un **roulis nautique de bathyscaphe** (flanc droit manomètre -> contre-roulis flanc gauche vanne).
  - `Astral` : suppression du demi-tour `tour = 0.50` (Base/Rare), remplacée par une **présentation horlogère en arc pendulaire** + quart de tour précis.
  - `Plasma` : remplacée par une **bascule magnétique inclinée 45° -> redressement sec** avec cascade des 4 bobines.
  - `Seraph`, `Specter`, `Kitsune` : calages (`cale`) synchronisés au millième sur les pics audio de leurs `E_<Id>_Sortie.wav` (et `Seraph` départ bas-gauche ras, zéro similitude `Wyrmfire`).
- **50 nouveaux sons de kill crescendo `1 -> 5` (`audio/epic_v2/E_<Id>_Kill_{1..5}.wav`, QC 50/50 PASS)** + volume crescendo renforcé dans `AnimsEpic.lua` (`VOL_KILL_EPIC = {1.00, 1.16, 1.34, 1.54, 1.78}`) et `AnimsRare.lua` (`VOL_KILL_RARE = {0.96, 1.16, 1.38, 1.62, 1.85}`) :

| Skin | Kill 1 | Kill 2 | Kill 3 | Kill 4 | Kill 5 (ACE) |
|---|---|---|---|---|---|
| Astral | `136785183616448` | `106576023020469` | `84982027719638` | `85091016570392` | `93923286988650` |
| Obsidian | `101866584551982` | `133888195868240` | `78580538600476` | `92733445738003` | `97218557998761` |
| Seraph | `119228183818984` | `90039851691485` | `119822847697897` | `131503454228314` | `128076358079878` |
| Specter | `135312103395467` | `114921975595807` | `88946960864735` | `110789396185906` | `90620668801234` |
| Plasma | `109072538162354` | `119709232514804` | `76833741586293` | `127887540941779` | `136939209580205` |
| Kitsune | `94363395841401` | `84764527517692` | `136846088334190` | `90905827032364` | `106194636588267` |
| Kraken | `111764788672315` | `96665052882532` | `135110250119494` | `95734516456036` | `105518455054917` |
| Titan | `107597311293843` | `133973673953982` | `96654471495358` | `76844783099297` | `84366421548149` |
| Nova | `87067116900235` | `134733756730788` | `84803814008417` | `125751727241275` | `132065479745196` |
| Frostwyrm | `86900914835269` | `92831450924677` | `83027672604407` | `110006576051863` | `113296074062756` |
