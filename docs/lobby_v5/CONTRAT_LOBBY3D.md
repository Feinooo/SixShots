# Contrat : agent LOBBY 3D (nouvelle DA, plan, enceinte, lobby FERMÉ, installeur commun) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5 surtout),
`docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt (§2, §5, §6 et §17) et l'état des lieux §C (le lobby v4 :
plan, marqueurs, perfs, et **§C.5 les chemins d'escalade qui permettent de sortir**). La v4 :
`blender/lobby/monde_v4/` (lobby_v4.py = le plan entier en code, lobby_donnees.json, lobby_installer_gen.py,
COMPTE_RENDU.md, rendus/) et ses captures en jeu `C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v4\`.
Le code qui lit le lobby : `src/ServerScriptService/LobbyMonde.lua`, `src/StarterPlayerScripts/ClientLobby/Monde.lua`,
`Zones.lua`, `Lumiere.lua`, `Glisse.lua` (lecture seule pour toi).

Tes fichiers : `blender/lobby/monde_v5/` (+ `docs/lobby_v5/lobby3d/` pour tes notes), scène Blender `LV5_Lobby`,
collection `LV5_Lobby`, préfixe `LV5_Lobby_`. Tu es le **gardien de la DA** et de l'**assemblage**.

## Ce que veut le user
> « Pour le lobby, fais quelque chose de moderne, vraiment : ne garde pas cette DA comme les maps. »
> « Fais attention que je ne puisse pas monter sur des blocs dans le lobby puis pouvoir m'échapper du lobby, genre du
> coup arriver dans le vide et sauter. Je veux bien que ce soit fermé. »
> « Plus de déco de Noël dans le lobby » (agent NOËL) ; fontaine, podium, dôme, boutique 3D : 4 autres agents.

## Ce que tu fais
1. **Phase 1 (rapide, ~45 min, puis tu t'arrêtes et rends la main)** : la planche de la DA. Une petite scène de test
   (un pan de mur, un morceau de sol, un socle de caisse, une enseigne, un rond au sol, la lumière et le ciel) rendue
   en 2-3 vues dans la nouvelle DA, + `docs/lobby_v5/lobby3d/PLAN.md` (le plan v5 : ce qui reste du plan v4, ce qui
   bouge, les emplacements réservés aux pièces maîtresses avec leur emprise et la hauteur des murs = 20, la position
   du sapin et des pièces de Noël, la liste des marqueurs). Rends un compte rendu de phase 1 (chemins des rendus) :
   le pilote valide ou corrige, puis te relance pour la phase 2. Ne pars pas en phase 2 sans ce retour.
2. **Phase 2 : tout le lobby au sol et sur les murs** jusqu'à z = 20, dans la nouvelle DA : sol, enceinte, plinthes,
   portail JOUER (garde ses 6 lames en diaphragme qui s'ouvrent / se ferment, `Portail_Jouer_Lame_1..6`,
   `Marqueur_Pivot_Lame_1..6`, `Portail_Jouer_Barriere`, `Portail_Jouer_Voyant`, le vortex : même fonctionnement, look
   moderne), portail CLASSÉ (garde sa grille `Grille`, qui disparaît quand le classé ouvre), ronds au sol (`Rond_*`,
   lisibles par un enfant), socles des 5 caisses (`Socle_Caisse_*`, mêmes gabarits : les caisses v4 se posent dessus),
   `Socle_Wyrmfire`, la vitrine de l'inventaire (`Presentoir_*`), les 5 tableaux du top 100 (`Tableau_*`), les écrans
   (`Ecran_*`), les enseignes (`Enseigne_*`), les apparitions (`Marqueur_Spawn_*`), les zones (`Marqueur_Zone_*`). Tous
   les marqueurs de la v4 restent (même nom, même rôle) ; vérifie-le par un script (liste v4 ⊂ liste v5) ; si un
   marqueur bouge, le code qui le lit suit tout seul (il lit les positions), dis-le dans PLAN.md.
   Les emplacements des pièces maîtresses (fontaine, podium, boutique 3D, sapin et décor de Noël, dôme) sont LAISSÉS
   LIBRES selon PLAN.md : ces pièces arrivent des autres agents (`blender/lobby/v5_<piece>/`, format INTERFACES §5).
3. **Le lobby FERMÉ** (le plus important pour le user après la beauté) :
   - plafond solide : le dôme de l'agent DÔME a sa collision, mais TOI tu garantis la fermeture : une collision
     continue (murs jusqu'à z = 20 sans trou + raccord étanche avec la collision du dôme, que l'agent DÔME publie dans
     son JSON) ; aucun trou, aucune fente ;
   - **aucun décor ne sert de marche** pour monter haut : refais le contrôle d'escalade de la v4 avec les VRAIES
     valeurs (saut Roblox JumpHeight 7,2, WalkSpeed 16 ; glissade du lobby jusqu'à 44 studs/s, puis saut = portée
     horizontale ~12 ; perso le plus grand possible ~ 7 studs de haut) : liste toute surface où l'on peut se tenir,
     la hauteur où l'on peut monter de proche en proche, et assure qu'on ne peut atteindre ni le haut des murs, ni le
     dôme, ni sortir. Ce que tu ne veux pas comme marche : collision plus basse que le visuel (on ne tient pas sur une
     statue), ou collision qui monte jusqu'au plafond (colonne), ou forme dont le dessus n'est pas praticable ;
   - fais pareil sur les collisions des pièces des autres agents (lis leurs JSON) et écris dans `verifs.txt` le
     résultat global ; renvoie au pilote ce qui ne va pas chez un autre ;
   - le retour au lobby de quelqu'un qui tomberait quand même dehors = code (agent MONDE) : donne-lui dans PLAN.md la
     boîte de l'intérieur du lobby (repère Roblox).
4. **L'installeur commun** (`lobby_installer_gen.py` -> `lobby_installer.lua`) : monte TON lobby + les pièces des
   autres agents (format INTERFACES §5) dans `ServerStorage.MapLobby_v5` (`Visuel/<Piece>`, `Collisions`,
   `Marqueurs`), applique familles, textures (IDs que le pilote te donnera après envoi ; prévois des emplacements
   faciles à remplir), lumières, attributs, `Secteur = Noel` pour le Noël. Il doit pouvoir être relancé (il nettoie
   l'ancien `MapLobby_v5`). Le pilote renommera.
5. **Perfs** : budget INTERFACES §5 pour tout le lobby (pièces comprises) ; le tien : <= 70 MeshParts, <= 80 000 tri,
   textures 1024 max (tes textures sont NEUVES : sol terrazzo, bois, champagne brossé... dans ton dossier, signalées).

## Livrables (dans `blender/lobby/monde_v5/`)
- `lobby_v5.py` (construit en direct dans `LV5_Lobby` par étapes courtes + headless pour exporter), `Map_Lobby_v5.fbx`,
  `lobby_donnees.json` (même structure que la v4, mise à jour), `lobby_installer_gen.py`, `lobby_installer.lua`,
  textures PNG, `LV5_Lobby.blend` (scène sauvée, COMMUN « Blender »), `verifs.txt`, `COMPTE_RENDU.md`.
- `rendus/` (lumière = celle du lobby v5 avec le ciel de l'agent DÔME quand il est là) : `oeil_apparition.png`
  (caméra à 5 studs, FOV 70, regard des apparitions), `aerien.png`, `plan.png`, `portail_ferme.png`,
  `portail_ouvert.png`, `caisses.png`, `inventaire.png`, `ronds.png`, `details_1..4.png`, `comparaison_v4_v5.png`
  (oeil_apparition v4 | v5) et, quand les pièces des autres sont là, `ensemble_1..3.png` (tout le lobby assemblé).
- Au moins 3 tours d'auto-critique (Read pour de vrai) : vraiment moderne et haut de gamme (pas un changement de
  teinte) ? cohérent d'un bout à l'autre ? clair et accueillant ? stands lisibles pour un enfant ? rien de chargé ?
  fermé partout ?
