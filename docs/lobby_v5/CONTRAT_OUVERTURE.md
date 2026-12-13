# Contrat : agent OUVERTURE (l'ouverture des caisses, plus de dopamine) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/INTERFACES.md` (§1 raretés, §3 luck), le prompt §7, §11, §13
(luck), §15 et l'état des lieux §D.1 (l'ouverture v4 : déroulé, réglages par rang, sons, OPEN ALL, écran HOLLYQUILL),
§D.2, §D.6. Le contrat et le compte rendu v4 : `docs/lobby_v4/CONTRAT_OUVERTURE_V4.md`,
`docs/lobby_v4/ouverture/COMPTE_RENDU.md`. La vitrine (`ClientLobby/Vitrine.lua`) montre comment faire une vraie scène
3D privée dans le workspace avec sa caméra. Les caisses 3D : `ReplicatedStorage.LobbyCaisses.<Id>` (pièces `Corps`,
`Couvercle`, `Serrure`, `Neon_*`, `Anim_*` ; marqueurs Charniere_A/B, Centre, Dessous, Avant, Eclat_*, Lueur,
Jaillissement ; attributs JSON Effets / Animations) ; sources dans `blender/lobby/caisses_v4/<Id>/`.

Tes fichiers : `src/StarterPlayerScripts/ClientLobby/Ouverture.lua`, `Caisses.lua` (+ nouveaux modules à toi si tu
découpes), sons faits maison dans `docs/lobby_v5/ouverture/sons/`, patchs pour le reste (`Style.lua` : sons S.SONS...).

## Ce que veut le user
> « Je veux que lorsque j'ouvre des boîtes, les animations soient beaucoup plus stylées, là c'est trop basique. Plus de
> dopamine. »
Prompt §7 : une ouverture **spectaculaire** : suspense qui monte, révélation qui explose, couleur et force de l'effet
qui grandissent avec la rareté, sons qui font plaisir, **moments forts pour les meilleures raretés** ; pour les 5 caisses
(+ CHRISTMAS CRATE X2), pour l'OPEN ALL, et l'écran spécial du HOLLYQUILL. **Honnête** (le jeu vise des enfants) : rien
de trompeur, pas de faux « presque gagné », ce qu'on voit est ce qu'on a gagné. **Rapide à passer** pour qui veut aller
vite. Fluide sur PC et téléphone.

## Ce que tu fais
- Aujourd'hui c'est surtout de la 2D plein écran : passe à une **vraie mise en scène 3D** (scène privée du joueur, sa
  caméra, la VRAIE caisse 3D, lumières de la couleur de la rareté, `ParticleEmitter`, `Beam`, flash, `Bloom` /
  `ColorCorrection` de la scène, secousses de caméra, ralenti au moment clé, l'arme qui jaillit et tourne en grand,
  pluie d'étincelles / confettis 3D...) avec une interface 2D légère par-dessus (nom, rareté, boutons). Monte en
  intensité par rang (COMMON sobre et rapide ; EPIC fort ; LEGENDARY / MYTHIC : un vrai moment, l'écran tremble, la
  lumière envahit tout, son de victoire ; LIMITED HOLLYQUILL et son écran « WINTER 2026  #n / 100 » : le plus grand
  moment du jeu). La couleur du suspense doit rester honnête : un indice de rareté avant la révélation ne doit JAMAIS
  annoncer mieux que ce qui sort (le plus sûr : l'indice arrive juste avant la révélation et dit vrai).
- **Sons** : faits maison (synthèse : numpy avec le Python de Blender, WAV 44,1 kHz) : montée de tension, déclic,
  explosion de révélation par rang, scintillement, fanfare courte pour LEGENDARY+, jingle spécial LIMITED. Doux à
  l'oreille, jamais agressifs (enfants), volume équilibré avec les sons existants. Le pilote les envoie et te donne
  les IDs (ou garde les sons existants de Style.lua quand ils suffisent).
- **OPEN ALL** (2 à 5 caisses, puis paquets de 5) : spectaculaire aussi, mais rythmé (la meilleure en dernier, le
  récapitulatif qui claque). Rapide à passer.
- **Passer vite** : un clic / tap accélère, un 2e va au résultat ; réglage `REG` en haut du fichier pour les durées.
- **Les chances affichées avec la luck** (menu des caisses, `Caisses.lua`) : les cotes viennent du serveur (action
  `Cotes`) : l'agent ÉCONOMIE y applique la luck du joueur. Toi : un bandeau clair « LUCK xN ACTIVE » avec le temps qui
  reste (ou PERMANENT) dans le menu des caisses et pendant l'ouverture, et les chances qui se mettent à jour à la fin
  d'une luck. Lis la luck dans l'attribut `Lobby` (INTERFACES §3) ; si le champ n'existe pas encore, rien ne s'affiche.
- La nouvelle échelle des raretés (INTERFACES §1) est déjà dans `C.RARETES` (mêmes rangs) : vérifie que tout ce que tu
  montres l'utilise, et retire toute trace des anciennes (STANDARD, UNCOMMON).
- Perfs : la scène 3D se construit vite (pas de saccade à l'ouverture), se nettoie entièrement, ne coûte rien quand
  elle est fermée. Le téléphone tient. Une partie qui démarre pendant une ouverture la ferme proprement.

## Livrables
`Ouverture.lua`, `Caisses.lua` (+ modules), `docs/lobby_v5/ouverture/` : `sons/*.wav` + `SONS.md` (nom, rôle, durée),
`patchs/`, `COMPTE_RENDU.md` (+ liste de contrôle en Play : chaque caisse, chaque rareté forcée, OPEN ALL, HOLLYQUILL,
passer vite, téléphone ; avec les extraits Luau pour forcer une rareté via l'action admin / Test existante). Textes
nouveaux.
