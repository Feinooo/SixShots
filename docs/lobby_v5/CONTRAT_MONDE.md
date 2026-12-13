# Contrat : agent MONDE (le code du lobby 3D v5 : ciel, lumière, enseignes, pièces qui vivent, retour au lobby) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5 surtout), les
contrats des agents 3D (`docs/lobby_v5/CONTRAT_LOBBY3D.md`, `_DOME`, `_FONTAINE`, `_PODIUM`, `_BOUTIQUE3D`, `_NOEL`) et
ce qu'ils publient au fil de l'eau (`docs/lobby_v5/lobby3d/PLAN.md`, `blender/lobby/*v5*/…_donnees.json`, leurs
`JOURNAL.md`), le prompt §2-§6 et §17, l'état des lieux §C (C.0 construction et code, C.4, C.5 fermeture et chute,
C.7 Noël). Code : `src/ServerScriptService/LobbyMonde.lua`, `src/StarterPlayerScripts/ClientLobby/Monde.lua`,
`Zones.lua`, `Lumiere.lua`, `Glisse.lua`, `ClientLobby.client.lua`, `ArenaServer.server.lua` (PARC, apparitions,
réapparition, LoadCharacter), et le compte rendu v4 `docs/lobby_v4/monde/COMPTE_RENDU.md`.

Tes fichiers : `ClientLobby/Monde.lua`, `Zones.lua`, `Lumiere.lua` ; patchs pour `LobbyMonde.lua`, `ArenaServer`,
`ClientLobby.client.lua`, `Glisse.lua`.

## Ce que tu fais
1. **Le lobby v5 dans le code** : `ServerStorage.MapLobby_v5` (installé par le pilote avec l'installeur de l'agent
   LOBBY 3D) remplacera `MapLobby`. Tout ce qui marche aujourd'hui continue : apparitions, portail JOUER (fermé hors
   match, ouvert pendant le match, lames, voyant, barrière, vortex), portail CLASSÉ (grille), ronds au sol, caisses sur
   leurs socles, vitrines et présentoirs cliquables, tableaux du top 100, écran du passe, écrans, glissade. Les
   marqueurs gardent leurs noms ; si des positions / formes changent, adapte ce qui le demande. Le code doit marcher
   avec la v4 ET la v5 tant que le pilote n'a pas basculé (repli propre).
2. **La nouvelle DA dans ce que le code dessine** (DA.md) : enseignes SurfaceGui (LobbyMonde), tableaux du top 100,
   écrans, ronds au sol, portails, flèches : police moderne (BuilderSans / Montserrat / Gotham, capitales espacées),
   couleurs de la DA, plus de style cartoon Fredoka dans le monde 3D (les menus 2D, eux, ne changent pas).
3. **Le ciel et la lumière du lobby** : appliquer le ciel de l'agent DÔME (`blender/lobby/v5_dome/ciel/` : 6 images que
   le pilote enverra, `ciel.json`) et l'ambiance de la DA au lobby ; rendre EXACTEMENT le ciel et la lumière de la map
   en match (aujourd'hui on voit au lobby le ciel de la dernière map). Bloom, ColorCorrection, Atmosphere du lobby
   propres et rendus au match. Attention au bug v3 déjà corrigé : la lumière du lobby restait en match (Lumiere.lua).
4. **Les pièces qui vivent** : appeler les modules des pièces (`ClientLobby/LobbyFontaine`, `LobbyPodium`,
   `LobbyBoutique3D`, `LobbyNoel`, + ce que l'agent DÔME décrit à animer : `Anim_Dome_*`, lumières `Lumiere_Toit_*`)
   avec `M.demarrer(lobby, outils)` / `M.arreter()` (INTERFACES §5), en `pcall` (une pièce qui plante ne casse pas le
   lobby), seulement s'ils existent. Neige qui tombe dehors si l'agent DÔME / NOËL la décrit sans la poser lui-même.
   Retrait du secteur `Noel` après `C.NOEL.FIN` (comme aujourd'hui).
5. **Retour au lobby immédiat** (prompt §5) : si quelqu'un se retrouve quand même hors du lobby (sous le sol, au-dessus
   du dôme, hors de la boîte de l'intérieur que donne PLAN.md), il est **ramené tout de suite** sur une apparition (pas
   900 studs de chute ni 10 s d'attente) : côté serveur (patch LobbyMonde / ArenaServer), seulement au lobby (jamais en
   match), sans gêner la glissade ni le portail.
6. Perfs : rien qui tourne en match ; au lobby, pas plus lourd qu'une partie (PC et téléphone).
7. Le pilote corrige en parallèle le bug du réticule (prompt §1) ; il pourra toucher au flash du portail
   (`LobbyPortailFlash`, Zones.lua) : si c'est le cas, il te le dira ; ne réécris pas ce bloc sans raison.

## Livrables
`Monde.lua`, `Zones.lua`, `Lumiere.lua`, `docs/lobby_v5/monde/` : `patchs/`, `COMPTE_RENDU.md` (+ liste de contrôle en
Play : bascule v5, ciel lobby / ciel map, chaque pièce qui vit, retour au lobby, perfs), textes nouveaux.
