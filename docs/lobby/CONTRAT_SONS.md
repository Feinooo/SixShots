# Contrat : les SONS du lobby (faits maison) — 2026-12-11

Le jeu (SixShot Revolvers, Roblox) reçoit un lobby : caisses de skins à ouvrir, passe de combat, récompenses de
connexion, boutique, mode classé. Il faut **tous les sons de ces moments**, **fabriqués de zéro** (synthèse numpy,
aucun enregistrement, aucun son d'un autre jeu, d'un clip ou d'un artiste), du même niveau que les sons déjà faits
pour le jeu. Le pilote (Opus) les envoie sur Roblox et les branche.

## Lis d'abord
- `audio/watergun_sons.py` (la boîte à outils : piste, poser, bruit, bande, env, reverb, mastering, cloches FM…),
  `audio/basique_sons.py`, `audio/hollyquill/` + le script qui les a faits (sons festifs : grelots, carillons),
  `audio/couteau_baril_sons.py`. Reprends leur méthode : un script relançable, un .wav + un .png (enveloppe +
  spectrogramme) par son, un `SONS.md` avec durées, crêtes, RMS et instants mesurés.
- Le public : des enfants. Ça doit être **satisfaisant, clair, joyeux, jamais agressif** (pas de grésillement, pas
  d'aigus qui piquent au-dessus de ~9 kHz, pas de basses qui saturent les petits haut-parleurs de téléphone).

## La liste (dossier `audio/lobby/`, préfixe `LB_`, 44,1 kHz 16 bits mono, crête <= -1 dBFS)
| Fichier | Moment | Durée | Idée |
|---|---|---|---|
| `LB_Caisse_Secousse` | la caisse tremble 3 fois avant de s'ouvrir (à 0,0 / 0,45 / 0,85 s) | ~1,2 s | 3 secousses de bois/métal de plus en plus fortes + tension qui monte |
| `LB_Caisse_Ouverture` | le couvercle saute, lumière qui jaillit | ~1,0 s | clac de loquet + whoosh lumineux + souffle |
| `LB_Revele_Standard` … `LB_Revele_Mythic` (6 fichiers : Standard, Uncommon, Rare, Epic, Legendary, Mythic) | l'objet apparaît, couleur de sa rareté | 1,2 → 3,0 s | même « signature » qui gagne en ampleur : Standard = petit ding sobre ; Rare = accord brillant ; Epic = accord + scintillement ; Legendary = fanfare courte + cloches ; Mythic = grande montée + explosion de cloches + basse chaude |
| `LB_Revele_Limited` | HOLLYQUILL sort (100 exemplaires dans tout le jeu, Noël 2026) | ~4 s | le plus grand moment : grelots de Noël, carillon, chœur synthétique doux, grosse cloche finale ; festif et magique |
| `LB_Doublon` | objet déjà possédé → il se change en pièces | ~0,9 s | pièces qui tombent en cascade (« tchink » métal clair) |
| `LB_Achat` | achat réussi (pièces dépensées, produit Robux reçu) | ~0,7 s | « ka-tching » joyeux |
| `LB_Refus` | pas assez de pièces / action impossible | ~0,35 s | petit « bonk » doux, pas une alarme |
| `LB_Reclamer` | réclamer une récompense du passe / du jour | ~0,8 s | pop + paillettes montantes |
| `LB_Palier` | un nouveau palier du passe atteint (dans le lobby) | ~1,4 s | montée rapide + accord majeur |
| `LB_Jour` | l'écran de récompense du jour s'ouvre | ~1,2 s | carillon d'accueil chaleureux |
| `LB_Jour10` | le gros cadeau du 10e jour | ~2,5 s | même famille que LB_Jour, en grand |
| `LB_Classe_Trouve` | adversaire trouvé en classé | ~1,2 s | 2 notes d'alerte nettes + impact (on doit l'entendre en plein match) |
| `LB_Classe_Monte` | on monte de rang | ~2,2 s | fanfare héroïque courte |
| `LB_Classe_Descend` | on descend de rang | ~1,5 s | descente douce, un peu triste mais pas humiliante |
| `LB_Classe_Victoire` / `LB_Classe_Defaite` | fin d'un duel classé | ~2 s / ~1,6 s | victoire éclatante / défaite sobre |
| `LB_Manche` | une manche du duel est gagnée/perdue (neutre) | ~0,6 s | coup de gong court et sec |
| `LB_Portail` | on entre dans un portail (PLAY / RANKED) | ~1,0 s | whoosh d'aspiration + petit scintillement |
| `LB_Ouvrir` / `LB_Fermer` | ouverture / fermeture d'un panneau | ~0,25 s | souffle court montant / descendant, très discret |
| `LB_Roulette_Tic` | un « tic » (servira en boucle rapide pendant le suspense) | ~0,06 s | tic de cliquet net, utilisable 20 fois/s sans fatiguer |
- Cohérence : les 7 « révélations » forment une famille (mêmes timbres, de plus en plus grandes) ; chaque niveau
  doit se reconnaître les yeux fermés. Mesure-les : sonie croissante de Standard à Limited, Mythic et Limited au
  plus fort mais sans écrêtage.
- Livrables : `audio/lobby_sons.py` (ton script, relançable, écrit dans `audio/lobby/`), les `.wav`, les `.png`,
  `audio/lobby/SONS.md`, `audio/lobby/COMPTE_RENDU.md` (15 lignes max : ce que tu as fait, ce qui reste discutable).

## Règles
- N'écris que `audio/lobby_sons.py` et dans `audio/lobby/`. Lecture libre. Pas de Studio, pas d'upload, pas de git.
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
- Écoute impossible : juge sur les mesures et les spectrogrammes (regarde les .png), et fais au moins 2 tours
  d'auto-critique (attaque nette ? rien qui siffle ? niveaux cohérents ? durée juste ?).
