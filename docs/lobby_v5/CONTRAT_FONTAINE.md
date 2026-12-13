# Contrat : agent FONTAINE (pièce maîtresse du lobby) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5),
`docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt §3 et §5, l'état des lieux §C.2 (la fontaine v4 :
`blender/lobby/monde_v4/lobby_v4.py` l.~892-965, rendus `oeil_sud.png`, `oeil_ouest.png`). Plan v5 :
`docs/lobby_v5/lobby3d/PLAN.md` (quand il existe) ; d'ici là, la fontaine garde son pan de mur v4 (cap 230,
apothème 48, sud-ouest ; emprise max ~18 de large le long du mur x 11 vers la place, hauteur libre jusqu'à 18).

Tes fichiers : `blender/lobby/v5_fontaine/`, `docs/lobby_v5/fontaine/`, scène `LV5_Fontaine` (préfixe
`LV5_Fontaine_`) et le module client NEUF `src/StarterPlayerScripts/ClientLobby/LobbyFontaine.lua`.

## Ce que veut le user
> « La fontaine qu'il y a dans le lobby, tu améliores vraiment le design, la beauté, car là c'est vraiment moche. »
Prompt §3 : une vraie belle fontaine moderne, digne d'une pièce maîtresse : **vraie eau qui vit** (jets, chute,
reflets, éclaboussures, son d'eau doux), lumière, détails. **Rien d'opaque ou de figé qui fait « plastique ».** Pas de
collision qui permette de grimper.

## Ce que tu fais
- Le dessin : moderne, sculptural, dans la DA « salon d'hiver » (pierre claire, verre, champagne, lumière). Une idée
  (libre à toi de faire mieux) : un mur d'eau (lame d'eau qui tombe d'une fente lumineuse le long d'une paroi de verre
  ou de pierre) dans un bassin à débordement, avec des jets laminaires en arc et des lumières sous l'eau. Un élément
  discret qui rappelle le jeu (six jets = « six coups ») est un plus, sans cartoon.
- **L'eau vit dans Roblox** (pas seulement dans tes rendus) : c'est ton module `LobbyFontaine.lua` qui la fait vivre
  avec les outils de Roblox : surfaces d'eau transparentes à texture qui défile (Texture.OffsetStudsU/V animés),
  `Beam` à texture qui défile pour les lames et les jets, `ParticleEmitter` pour les gouttes, l'écume et les
  éclaboussures, lumières sous l'eau qui ondulent doucement, reflets (Reflectance / Glass), et un **son d'eau doux en
  boucle placé dans le monde** (`AudioPlayer` + `AudioEmitter`, ou `Sound` dans une Part : un son SOUS LICENCE du
  Creator Store trouvé par le pilote, ou fait maison par synthèse ; propose un fichier .wav fait maison dans ton dossier,
  le pilote l'enverra). Textures d'eau faites maison (PNG dans ton dossier, signalées). Arrêté en match, repris au
  retour (attribut `EnArene`). Léger sur téléphone (peu de particules, `ParticleEmitter.Rate` raisonnable).
- Interface du module : INTERFACES §5 (`M.demarrer(lobby, outils)`, `M.arreter()`). Il ne lit que tes pièces et tes
  marqueurs (`LV5_Fontaine_*`, `Anim_Fontaine_*`, `Marqueur_Fontaine_*`).
- **Collision** : le bassin se contourne ou on y marche au bord, mais on ne monte sur rien de haut (prompt §5). Décris
  toutes tes collisions dans ton JSON.
- Perfs : <= 15 MeshParts, <= 20 000 triangles, <= 4 lumières, <= 8 émetteurs.

## Livrables
`blender/lobby/v5_fontaine/` : `fontaine.py` (direct + headless), `LV5_Fontaine.fbx`, `fontaine_donnees.json`
(INTERFACES §5), textures, son proposé, `LV5_Fontaine.blend`, `rendus/` (`face.png` à hauteur d'yeux à 12 studs,
`trois_quarts.png`, `detail_eau.png`, `nuit.png` avec seulement ses lumières) ; `ClientLobby/LobbyFontaine.lua` ;
`docs/lobby_v5/fontaine/COMPTE_RENDU.md` (avec une liste de contrôle en Play : ce qu'on doit voir bouger).
Auto-critique (au moins 3 tours, Read pour de vrai) : est-ce que c'est BEAU et moderne ? l'eau a-t-elle l'air vivante
(dans Roblox, pas seulement dans Cycles : pense au rendu Roblox) ? digne d'une pièce maîtresse ?
