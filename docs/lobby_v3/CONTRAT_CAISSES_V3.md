# Contrat : UNE CAISSE, même base v2, encore plus belle (mission LOBBY v3, 2026-12-12)

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE : 6 agents dans LE
Blender du user, une scène chacun ; mêmes règles qu'en v2 : jamais `bpy.context.scene`, ne change jamais la scène
affichée, pas de purge, pas d'ouverture/sauvegarde du .blend, construction en direct par appels courts, rendus et
exports en headless).

## Ce que veut le user
> « Les boxes : améliore-les, garde la même base, mais en termes de beauté pure améliore-les, plus d'effet de dopamine. »

Tu reprends **ta** caisse v2 (ton Id est dans ton message de lancement) : `blender/lobby/caisses_v2/<Id>/`
(`caisse_<Id>.py`, `fiche.json`, `COMPTE_RENDU.md`, `rendus/`). Sa scène dans le Blender du user : **`CV2_<Id>`**
(elle y est encore, texturée). **Même base** = même silhouette, même gabarit, mêmes pièces nommées, même charnière :
on doit la reconnaître du premier coup d'œil. Ce que tu pousses : la **beauté pure** et la **dopamine**.

- **Matières** : aplats plus riches (dégradés doux, reflets et arêtes claires peints, occlusion douce cuite plus
  belle), or plus « bijou », laques plus profondes, contrastes de matières (mat / verni / brillant). Pas de saleté,
  pas de rayures, pas de réalisme : cartoon épais et brillant façon Arène.
- **Détails** : quelques détails BIEN CHOISIS qui font « précieux » (rivets dorés, filets, gemmes taillées, cabochons,
  moulures, petit emblème original...). Lisible en petit (icône 64 px) : pas de bruit.
- **Lumière et éclat** : plus de surfaces `Neon_*` bien placées (liserés, gemmes, fente) que le jeu allume ; des points
  d'éclat pour les étincelles ; une lueur.
- **Vie sur le socle** : 1 à 3 pièces `Anim_*` qui bougent EN ATTENTE (boucle lente et douce : gemme qui pivote,
  aiguille de cadran, flocon, petite hélice, médaillon qui oscille...), plus des secousses / ouverture.
- La progression de prix doit se lire encore mieux (Starter < Outlaw < Bounty < Vault) et la **CHRISTMAS CRATE reste
  la plus précieuse de toutes**.

## Pièces (le code s'en sert : garde EXACTEMENT ces conventions, voir `docs/lobby_v2/CONTRAT_CAISSES_V2.md` §3-4)
- `Corps`, `Couvercle`, `Serrure`, `Neon_*` (suffixe `_C` = suit le couvercle ; garde `Neon_Interieur`), `Anim_*` +
  `Marqueur_Pivot_<Nom>`, marqueurs `Marqueur_Charniere_A/B`, `Marqueur_Centre`, `Marqueur_Dessous`, `Marqueur_Avant`.
  Repère : 1 unité = 1 stud, Roblox (x, y, z) = Blender (x, z, -y), avant vers -Y Blender.
- **Nouveaux marqueurs (pour les effets codés)** : `Marqueur_Eclat_1..N` (2 à 6 points sur les parties brillantes où
  une étincelle scintille de temps en temps ; suffixe `_C` s'il suit le couvercle), `Marqueur_Lueur` (là où le jeu
  pose une lumière douce), `Marqueur_Jaillissement` (fond de la caisse : d'où jaillit la lumière à l'ouverture).
- Gabarit v2 inchangé (± 5 %). Budget : <= 9 000 triangles (`Noel` <= 11 000). Une texture atlas 1024
  (`<Id>_Couleur`, `_Normale` OpenGL, `_Rugosite`, `_Metal`), **Metal <= 0,3** sauf petites touches (dans Roblox,
  les aperçus en ViewportFrame rendent le métal PBR noir : l'aspect doit venir de la COULEUR peinte).

## fiche.json (le pilote le lit pour l'installer ; le code de l'ouverture et du lobby lit ses données)
Même format que la v2 + :
```json
"animations": [ { "piece": "Anim_X", "pivot": "Marqueur_Pivot_X", "axe_roblox": [0,1,0], "type": "rotation",
                  "angle": 360, "duree": 6, "moment": "attente" | "secousses" | "ouverture", "va_et_vient": false } ],
"effets": { "couleur_signature": [r,g,b], "couleur_secondaire": [r,g,b],
            "eclats": ["Marqueur_Eclat_1", "..."], "lueur": "Marqueur_Lueur", "jaillissement": "Marqueur_Jaillissement",
            "ambiance": "2 phrases : quelles particules / quelle lumière iraient bien autour (ex. flocons, paillettes d'or,
                         braises, éclairs) pour le code de l'attente et de l'ouverture" }
```
`type` peut aussi être `"oscillation"` (va-et-vient de `angle` degrés) ou `"translation"` (`deplacement`: [x,y,z] en
studs Roblox, va-et-vient).

## Livrables (dans `blender/lobby/caisses_v3/<Id>/`, et NULLE PART ailleurs ; ne modifie pas `caisses_v2/`)
- `caisse_<Id>_v3.py` (relançable direct + headless : construit, texture, exporte, rend), `Caisse_<Id>.fbx`,
  textures, `fiche.json`, `icone_<Id>.png` (512, fond transparent, mêmes réglages de caméra/lumière/contour que la v2).
- `rendus/` : `vitrine.png`, `vitrine_sombre.png`, `ouverte.png` (couvercle ~110°, néons allumés d'une couleur de
  rareté), `gros_plan.png`, `lobby.png` (soleil franc, ciel clair, sol blanc-bleu : la lumière du lobby),
  **`comparaison_v2_v3.png`** (ta v2 à gauche, ta v3 à droite, même cadrage).
- `COMPTE_RENDU.md`.
- Dans le Blender du user : la v3 construite dans ta scène `CV2_<Id>` (tu peux remplacer TES objets de cette scène ;
  garde le préfixe `CV2_<Id>_`).

## Qualité
- Au moins 3 tours d'auto-critique sur tes rendus (Read pour de vrai) : la v3 est-elle **nettement** plus belle que la
  v2 sur `comparaison_v2_v3.png` ? Silhouette identique ? Icône lisible à 64 px ? Rien qui traverse ? Pas de zone noire
  ni floue ? Rien de chargé ?
- À la fin, regarde les rendus des 4 autres caisses v3 (`blender/lobby/caisses_v3/*/rendus/vitrine.png` s'ils
  existent) : même échelle, même lumière, même brillance, progression lisible, Noël la plus précieuse. Ajuste TA caisse.
