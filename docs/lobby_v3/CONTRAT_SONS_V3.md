# Contrat : les SONS DES BOUTONS du lobby — 2026-12-12

Lis d'abord `docs/lobby_v3/COMMUN.md`, puis `docs/lobby/CONTRAT_SONS.md`, `audio/lobby/COMPTE_RENDU.md`,
`audio/lobby/SONS.md` et `audio/lobby_sons.py` (l'outil maison des sons du lobby : synthèse numpy, aucun
enregistrement). Lance-le avec `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.

## Ce que veut le user
> « J'aimerais que dans le lobby tu mettes un bruit full dopamine, très addictif mais doux, pour les boutons, lorsque
> je passe ma souris dessus et lorsque je clique dessus. »

## Tes fichiers
- `audio/lobby_v3/boutons_sons.py` (importe les outils de `audio/lobby_sons.py` ou de ses modules, sans les modifier),
  sortie `audio/lobby_v3/boutons/` (.wav 44,1 kHz 16 bits mono + .png + SONS.md mesuré + COMPTE_RENDU.md).
- `src/StarterPlayerScripts/ClientLobby/SonsBoutons.lua` (nouveau module ; le pilote l'ajoute à l'ORDRE du chargeur).

## 1. Les sons
- **Survol** (souris qui passe sur un bouton) : très court (40-90 ms), léger, doux, « bulle » / « tic cristallin » /
  « pop feutré » ; il ne doit JAMAIS fatiguer même entendu 200 fois de suite.
- **Clic** : plus fort et plus riche que le survol (100-250 ms), satisfaisant, « full dopamine » : un petit « bloop »
  / « pling » brillant, avec un corps et une queue courte ; doux (pas d'aigus qui piquent, rien au-dessus de ~9 kHz,
  pas de grave sous 70 Hz). Dans la gamme du lobby (RÉ majeur, ré fa# la).
- Variation pour que ça reste addictif sans lasser : 3 à 5 variantes très proches par son (hauteur ±1 à 2 demi-tons
  dans la gamme, ou petites différences) tirées au hasard, OU une hauteur qui monte légèrement quand on survole
  plusieurs boutons à la suite (comme un glissando de xylophone), qui revient au repos après ~0,6 s sans survol.
- Fais **plusieurs versions** (au moins 4 familles survol + clic), MESURE-les (durée, crête, RMS, sonie, centroïde
  spectral : SONS.md), écoute-les « avec les chiffres » (les PNG), garde la meilleure famille et explique pourquoi
  (le pilote le dit au user). Garde les autres fichiers dans `audio/lobby_v3/boutons/essais/`.
- Option : un son « retour / fermer » (plus grave, doux) et un son « onglet » (entre survol et clic) si ça rend
  mieux ; pas obligatoire.

## 2. Le module `SonsBoutons.lua`
- Interface : `M.init(ctx)` comme les autres modules (voir `ClientLobby.client.lua` et `docs/lobby/CONTRAT_UI.md`).
- Il branche **tout seul** tous les boutons (`GuiButton` : TextButton et ImageButton) du ScreenGui du lobby
  (`ctx.gui`, « ArenaLobby »), y compris ceux créés plus tard (DescendantAdded) : barre du bas, PLAY, RANKED, boutons
  des menus, onglets, croix de fermeture... Aussi le menu des réglages et l'écran de vote quand le joueur est dans le
  lobby (ScreenGui de `ArenaMenu.client.lua` : regarde leurs noms dans le code et branche-les SEULEMENT quand
  `ctx.dansLobby()` est vrai) — **jamais** pendant un combat.
- Survol = `MouseEnter` (pas de survol au doigt : sur tactile, seulement le clic) ; clic = `Activated`. Un bouton
  invisible, désactivé (`Active = false` ou attribut `PasDeSon = true`) ou d'opacité nulle ne sonne pas. Anti-rafale :
  un même son pas plus d'une fois toutes les ~45 ms. Pas de double son si le bouton joue déjà un son à lui (attribut
  `PasDeSon` respecté ; liste dans ton compte rendu les boutons qui jouent déjà un son via `S.son` et propose quoi
  faire : ex. garder leur son « achat » et ne pas ajouter le clic).
- Volume : multiplié par `S.volumeEffets()` (réglage « volume des effets » du joueur, lu à chaque son).
- Lecture : pour des sons NEUFS, Roblox recommande `AudioPlayer` -> `Wire` -> `AudioDeviceOutput` (plusieurs
  AudioPlayer pré-créés en tourniquet pour jouer vite sans créer d'objet à chaque clic). Si tu préfères `Sound`
  (comme `S.son`), justifie-le. Préchargement (`ContentProvider:PreloadAsync`).
- Les IDs : le pilote envoie tes .wav sur Roblox et remplit une table `IDS = { Survol = { ... }, Clic = { ... } }` en
  haut du module (mets des 0 en attendant ; le module ne doit rien casser tant que les IDs valent 0).
