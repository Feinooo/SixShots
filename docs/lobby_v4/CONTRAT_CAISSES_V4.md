# Contrat : UNE CAISSE, même modèle v3, encore plus belle (mission LOBBY v4, 2026-12-12)

Lis d'abord `docs/lobby_v4/COMMUN.md`, puis `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE : 6 agents dans LE
Blender du user, une scène chacun ; jamais `bpy.context.scene`, ne change jamais la scène affichée, pas de purge, pas
d'ouverture/sauvegarde du .blend, construction en direct par appels courts < 10 s, rendus et exports en headless),
puis `docs/lobby_v3/CONTRAT_CAISSES_V3.md` (conventions des pièces et de `fiche.json` : elles restent EXACTEMENT les
mêmes), puis le dossier de TA caisse v3 : `blender/lobby/caisses_v3/<Id>/` (script, fiche, COMPTE_RENDU, rendus).
Skill de rendu : `C:\Users\User\.claude\skills\blender-armes\SKILL.md` (studio, goûts du user).

## Ce que veut le user
> « Les caisses pareil » (= améliore encore, en te basant sur ce que tu as déjà fait, tous les détails, le design ;
> amélioration globale, concentre-toi bien). Le prompt : « Garde les modèles v3 des 5 caisses et pousse encore la
> beauté pure : matières, détails, lumière, éclat, vie sur leur socle. » La CHRISTMAS CRATE reste la plus précieuse.

**Même base** = même silhouette, même gabarit (± 3 %), mêmes pièces nommées, même charnière, mêmes marqueurs : un
joueur doit la reconnaître du premier coup d'œil et le code (socles du lobby, menu, ouverture) doit marcher sans
changement. Tu pousses : la **beauté pure**, la **finition**, l'**éclat**, la **vie**.

- **Matières** : relis tes rendus v3 en grand et corrige TOUT ce qui fait « pas fini » (arêtes molles, aplats plats,
  joints qui bavent, textures floues ou étirées, zones mortes). Aplats riches, dégradés doux peints, arêtes claires,
  occlusion douce cuite plus belle, or « bijou », laques profondes, contrastes mat / verni / brillant. Texture 1024
  nette (pas de flou) ; si un détail est flou, re-déplie ou donne-lui plus de place dans l'atlas.
- **Détails** : quelques détails BIEN CHOISIS de plus, qui récompensent le gros plan (le menu de l'ouverture montre
  la caisse en très grand) sans charger l'icône 64 px.
- **Lumière et éclat** : surfaces `Neon_*` mieux placées, `Marqueur_Eclat_*` sur les points qui brillent,
  `Marqueur_Lueur`, `Marqueur_Jaillissement` (garde ceux de la v3, ajoute-en si utile).
- **Vie sur le socle** : tes `Anim_*` d'attente (1 à 3) plus belles / mieux rythmées ; tu peux en ajouter une si elle
  apporte vraiment quelque chose (budget, lisibilité).
- Progression lisible : Starter < Outlaw < Bounty < Vault, et la CHRISTMAS CRATE au-dessus de tout.
- Budget : <= 9 000 triangles (Noel <= 11 000). Une texture atlas 1024 (`<Id>_Couleur`, `_Normale` OpenGL,
  `_Rugosite`, `_Metal`), **Metal <= 0,3** sauf petites touches (les aperçus ViewportFrame rendent le métal PBR noir :
  l'aspect vient de la COULEUR peinte).

## Livrables (dans `blender/lobby/caisses_v4/<Id>/`, et NULLE PART ailleurs ; ne modifie pas `caisses_v3/`)
- `caisse_<Id>_v4.py` (copie de ta v3 qui évolue ; relançable direct + headless : construit, texture, exporte, rend),
  `Caisse_<Id>.fbx`, les 4 textures, `fiche.json` (même format que la v3), `icone_<Id>.png` (512, fond transparent,
  mêmes réglages de caméra / lumière / contour que la v3).
- `rendus/` : `vitrine.png`, `vitrine_sombre.png`, `ouverte.png` (couvercle ~110°, néons allumés), `gros_plan.png`,
  `lobby.png` (soleil franc, ciel clair, sol blanc-bleu), **`comparaison_v3_v4.png`** (v3 à gauche, v4 à droite, même
  cadrage, même lumière).
- `COMPTE_RENDU.md` : ce qui a changé et pourquoi, triangles, ce que le pilote doit envoyer.
- Dans le Blender du user : la v4 construite EN DIRECT dans ta scène **`CV4_<Id>`** (collection `CV4_<Id>`, préfixe
  `CV4_<Id>_` partout). Ne touche pas aux scènes `CV2_*` (elles contiennent les v3).

## Qualité
- Au moins 3 tours d'auto-critique sur tes rendus (Read pour de vrai, en grand) : la v4 est-elle **nettement** plus
  belle que la v3 sur `comparaison_v3_v4.png` ? Silhouette identique ? Icône lisible à 64 px ? Rien qui traverse ?
  Pas de zone noire ni floue ? Rien de chargé ?
- À la fin, regarde les rendus des 4 autres caisses v4 (`blender/lobby/caisses_v4/*/rendus/vitrine.png` s'ils
  existent) : même échelle, même lumière, même brillance, progression lisible, Noël la plus précieuse. Ajuste TA caisse.
