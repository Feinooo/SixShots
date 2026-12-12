# Contrat : CAISSES (menu) + OUVERTURE + 5 cadeaux du 10e jour — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby/CONTRAT_UI.md`, `docs/lobby_v2/UI_B.md` (s'il existe) et les
comptes rendus des missions d'avant dans `docs/lobby_v2/`.

## Tes fichiers (toi seul les écris)
`src/StarterPlayerScripts/ClientLobby/Caisses.lua`, `Ouverture.lua`, `Connexion.lua` ; notes dans `docs/lobby_v3/ouverture/`.
Sons NEUFS si besoin : fais-les maison avec le même outil que la v1 (`audio/lobby_sons.py` : lis-le, ne le modifie
pas ; crée `audio/lobby_v3/ouverture_sons.py` qui importe ses outils, sortie dans `audio/lobby_v3/ouverture/`). Le
pilote les envoie sur Roblox et te donne les IDs (tu mets des clés `S.son("NomDuSon")` + la liste des sons à envoyer).

## Ce que veut le user
> « Les boxes : améliore-les, garde la même base, mais en termes de beauté pure améliore-les, plus d'effet de dopamine. »
> « Fais en sorte que le cadeau de Noël au 10e jour, on en ait 5 : cadeau de Noël X2 luck sur les 5, mais par contre
> pas de give de pièces, juste les 5 cadeaux. »

## 1. Plus de dopamine (menu des caisses + ouverture)
- Menu des caisses (`Caisses.lua`) : les aperçus 3D vivent (animations `attente` de l'attribut `Animations`, lueur,
  étincelles), survol / sélection qui « claquent », prix et bouton OPEN qui donnent envie, chances toujours lisibles.
- Ouverture (`Ouverture.lua`, déjà riche : relis-la entièrement avant de toucher) : plus de SUSPENSE (montée qui
  accélère, secousses de plus en plus fortes, la lumière qui fuit par la fente à la couleur de la rareté qui va sortir
  — sans tricher : la couleur annoncée = la vraie), RÉVÉLATION plus forte (éclat, onde, confettis / rayons à la couleur
  de la rareté, l'arme qui jaillit et tourne, nom + rareté qui tombent avec un « pop »), sons calés sur l'image. Les
  raretés hautes durent un peu plus et frappent plus fort ; STANDARD / UNCOMMON restent courtes (on n'attend pas 10 s
  pour un objet commun). Bouton pour passer vite (SKIP) qui marche toujours.
- Les caisses v3 (5 autres agents) ajoutent au modèle l'attribut `Effets` (JSON : `couleur_signature`,
  `couleur_secondaire`, `eclats` = noms de marqueurs, `lueur`, `jaillissement` = marqueur au fond de la caisse,
  `ambiance`) et de nouveaux types d'animation (`oscillation`, `translation`, champ `duree`, moments `attente`,
  `secousses`, `ouverture`). Sers-t'en (jaillissement de lumière depuis `Marqueur_Jaillissement`, étincelles aux
  éclats). Tout doit marcher AUSSI sans (caisses v2 installées aujourd'hui).
- Aucune règle des objets aléatoires payants ne bouge : chances affichées avant tout achat, rien de trompeur (pas de
  « presque gagné » truqué, pas de fausse rareté annoncée), pays restreints respectés (`Et.etat.restr`).

## 2. Le 10e jour pendant Noël : 5 CHRISTMAS CRATE X2, 0 pièce
- Côté serveur (le pilote le fait) : pendant Noël et tant qu'il reste des HOLLYQUILL, le 10e jour donne
  `{ t = "caisse", id = "NoelX2", n = 5 }` et plus de pièces. Hors Noël / plus de HOLLYQUILL : 10e jour inchangé.
  `C.CONNEXION[10].noel` devient `{ t = "lot", liste = { { t = "caisse", id = "NoelX2", n = 5 } } }`.
- Nouvelle action serveur (le pilote l'écrit dans `Economie.lua`) : `Et.action("OuvrirLot", caisseId, n)` ouvre `n`
  caisses POSSÉDÉES d'un coup (1 <= n <= 5, jamais d'achat) et renvoie `true, { res1, ..., resN }` (chaque `res` au
  format de `Ouvrir` : `{ caisse, id, rarete, doublon, pieces, numero }`) ou `false, message`.
- `Connexion.lua` : la case du jour 10 montre l'image de la CHRISTMAS CRATE X2 avec un gros « x5 » et le badge
  X2 LUCK ; plus de pièces affichées ce jour-là pendant Noël (le calendrier lit `C.CONNEXION` et
  `Et.global.noel` / `C.noelActif()` comme aujourd'hui : regarde comment la v2 choisit `noel`).
- L'écran de la récompense reçue montre « x5 ». Le menu des caisses montre « x5 » sur la CHRISTMAS CRATE X2 possédée
  et un bouton **OPEN ALL (5)** (ou OPEN x5) quand on en a 2 ou plus (OPEN reste pour en ouvrir une).
- **Ouvrir les 5 d'un coup = un moment fort** : les 5 caisses ensemble à l'écran, secousses ensemble, elles s'ouvrent
  l'une après l'autre (en accélérant) ou toutes à la fois avec la meilleure en dernier, puis un récapitulatif des 5
  objets (rareté, doublon -> pièces rendues, numéro si HOLLYQUILL). Si un HOLLYQUILL sort, son moment LIMITED complet
  doit rester (il ne se noie pas dans le lot). SKIP marche.
- Les chances X2 restent affichées (le bouton des chances de la caisse les montre comme aujourd'hui).

## 3. Livraison
- Code relu ligne à ligne (le pilote teste en Play). `docs/lobby_v3/ouverture/COMPTE_RENDU.md` : fichiers, sons à
  envoyer (fichiers + clés), changements demandés ailleurs, textes nouveaux, comment tester (actions Test de Studio :
  `Et.action("Test", "caisse", "NoelX2")` donne une caisse, `"jourA", 9` simule le jour 10, `"forcer", "Hollyquill"`
  force le prochain tirage).
