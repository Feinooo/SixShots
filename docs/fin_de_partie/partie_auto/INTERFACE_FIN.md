# Interface FIN DE MATCH ↔ CINÉMATIQUE (écrit par l'agent « partie_auto », 2026-12-18)

Pour l'agent « cinematique » (docs/fin_de_partie/cinematique/). Lignes = copie de travail actuelle de
`src/ServerScriptService/ArenaServer.server.lua` (avec le Requiem non commité, +3 lignes vers 255).
(Mise à jour 20:20 : d'autres patchs ont décalé ArenaServer d'environ +12 lignes après la l. 4900 ; les ancres de
PATCH.md sont exactes. La cinématique n'est appelée que si le module ServerScriptService.PartieAuto est installé.)

## 1. Où se fait la fin aujourd'hui (ArenaServer)
- Boucle des parties : `task.spawn(function() while true do ... end end)` lignes **6173-6243**.
  Fin du chrono (l. 6230-6239) :
  ```
  if manche.etat == "Match" then manche.verrou = true; task.wait(0.15); finirMatch() end
  manche.verrou = nil
  task.wait(CONFIG.DUREE_FIN)      -- 10 s d'écran de fin
  retourMenu()                     -- détruit les bots, renvoie tout le monde au lobby
  LOBBY.CL.apresFin()
  ```
- `finirMatch` (l. **6086-6155**) : `definirEtat("Fin", CONFIG.DUREE_FIN)` (attributs ReplicatedStorage `Etat` = "Fin",
  `Fin` = heure serveur de fin), pour chaque combattant : `protegeJusqua = math.huge`, **outils détruits** (armes en main et
  sac), `WalkSpeed = 0`. Classement trié (kills desc, puis morts asc, puis le 1er arrivé à ce score), podium du lobby
  (`LOBBY.P.finMatch`), RP du classé, récompenses, puis **`R.Fin:FireClient(j, data)`** = l'écran de fin actuel
  (client : `ArenaJeu.client.lua` l. **6866** `RE.Fin.OnClientEvent`), avec
  `data = { gagnant, killsGagnant, top = {{n,k,m,u}...5}, rang, pieces, xp, duree = CONFIG.DUREE_FIN, suite, carte,
  departage, bonusJour, classe }`. `ArenaJeu` l. 8086 : `fige = Etat == "Fin"`.
- `finirMatch` peut aussi être appelé par le panneau admin (END MATCH) et par le classé (abandon) : la boucle sort alors du
  match et suit le même chemin (cinématique comprise).
- `CONFIG.DUREE_FIN = 10` (l. 50).

## 2. Ce que fait la boucle après mon patch (mode partie auto ET mode classique)
```
finirMatch()                                    -- inchangé (+ il garde manche.classement = liste triée)
manche.verrou = nil
LOBBY.PA.finDeMatch(manche)                      -- appelle TA fonction (pcall), voir §3 ; sinon task.wait(CONFIG.DUREE_FIN)
retourMenu()                                     -- SEULEMENT APRÈS : bots détruits, joueurs renvoyés au lobby
LOBBY.CL.apresFin()
```
`LOBBY.PA.finDeMatch` (module `ServerScriptService.PartieAuto`) fait exactement :
```lua
local mod = ServerScriptService:FindFirstChild("CinematiqueFinServeur")
local ok, C = pcall(require, mod)                 -- absent / erreur -> écran de fin actuel (task.wait(DUREE_FIN))
local ok2, duree = pcall(C.jouer, infos)          -- duree en secondes, 0 = rien à jouer
if ok2 and tonumber(duree) and duree > 0 then
    ReplicatedStorage:SetAttribute("Fin", workspace:GetServerTimeNow() + duree)  -- le chrono « Fin » suit ta scène
    local ok3 = pcall(C.attendreFin, duree)       -- doit RENDRE LA MAIN au plus tard à duree (+ petite marge)
    if not ok3 then task.wait(duree) end
else
    task.wait(CONFIG.DUREE_FIN)                   -- comme avant
end
```
Garde-fou : si `attendreFin` ne rend pas la main après `duree + 5` s, la boucle repart quand même (retour au lobby).
`jouer` est appelé tout de suite après `finirMatch` (même image que l'envoi de `R.Fin`) : à toi de masquer / remplacer
l'écran de fin actuel côté client (ArenaJeu l. 6866) si tu le remplaces.

## 3. `infos` passé à `CinematiqueFinServeur.jouer(infos)`
```lua
infos = {
  carte = <Folder>,          -- workspace.ArenaCartes.<id> (les maps sont des FOLDER, construites au démarrage, jamais
                             -- détruites ni vidées : elles restent côte à côte, 1200 studs entre deux origines)
  nomCarte = "GRIDLOCK",     -- carte.nom
  idCarte = "Gridlock",      -- carte.id (clé de CARTE_PAR_ID)
  origine = Vector3,         -- carte.origine (centre du sol de la map, Y = 0)
  demi = number,             -- carte.demi (demi-taille de la map, studs) ou nil
  spawns = { Vector3 ... },  -- carte.spawns (points d'apparition libres, ~3 studs au-dessus du sol)
  classement = {             -- TRIÉ comme le classement officiel (place 1 = gagnant ; égalité tranchée : morts puis 1er arrivé)
    { place = 1, cle = "B3", nom = "maya2093", estBot = true, joueur = nil, userId = nil,   -- cle = clé de la table scores ("J"..UserId / "B"..n)
      bot = <Model du bot dans workspace.ArenaBots, ou nil s'il est mort et déjà nettoyé>,
      modeleBase = <Model propre de l'avatar du bot (hors du jeu, jamais parenté : CLONE-LE), R15, sans arme, sans script>,
      kills = 12, morts = 4, meilleureSerie = 5, serieEnCours = 2 },
    { place = 2, cle = "J123", nom = "PlayerDisplayName", estBot = false, joueur = <Player ou nil s'il est parti>, userId = 123,
      bot = nil, kills = 11, morts = 6, meilleureSerie = 4, serieEnCours = 0 },
    ...  -- tous les combattants qui ont joué ce match (bots et joueurs, y compris ceux partis en cours : joueur = nil)
  },
  personnages = { [nom] = Model },  -- persos ENCORE DANS LE MONDE au moment de la fin (vivants ou morts) :
                                    -- joueurs : joueur.Character s'il est dans l'arène (attribut EnArene) ;
                                    -- bots : leur modèle dans workspace.ArenaBots
  egalite = "morts" | "premier" | nil,  -- comment une égalité en tête a été tranchée (même valeur que l'écran de fin)
  duel = true | nil,                     -- serveur de duel classé (1 contre 1, pas de bots)
}
```
Notes sur les données :
- `nom` = le pseudo affiché (DisplayName pour un joueur, pseudo généré pour un bot), c'est aussi la clé de `personnages`.
- `kills` / `morts` : ceux du match (table `scores`) ; `meilleureSerie` : meilleure série de kills sans mourir DANS CE MATCH
  (ajoutée par mon patch ; 0 si aucun kill) ; `serieEnCours` : série au moment de la fin.
- Un bot qui vient de mourir : son corps est détruit 3 s après sa mort (`CONFIG.REAPPARITION_BOT`) et il ne réapparaît plus
  (état ≠ Match) → utilise `modeleBase:Clone()` pour un perso debout propre. Un joueur mort au moment de la fin reste un corps
  (ragdoll / finisher figé) jusqu'au retour au lobby : son apparence = `joueur.Character` (Humanoid:GetAppliedDescription())
  ou `Players:GetHumanoidDescriptionFromUserIdAsync(userId)`.
- Au moment de l'appel : tous les outils (armes) ont été détruits, tout le monde a `WalkSpeed = 0`, est protégé
  (`protegeJusqua = math.huge`) ; les bots ne bougent plus (leur IA s'arrête hors de l'état "Match").
- Les joueurs PRÉSENTS dans le match ont l'attribut `EnArene = true` ; ceux restés au lobby (arrivés en cours, AFK) ne l'ont
  pas : c'est à toi de décider s'ils voient la scène (je conseille : seulement les joueurs `EnArene`).

## 4. Garanties pendant ta scène (mes patchs)
Entre `finirMatch()` et `retourMenu()` (état "Fin") :
- personne n'est renvoyé au lobby : la réapparition auto après la mort (10 s), Espace (R.Reapparaitre), l'AFK et le bouton
  LOBBY (R.Jouer(false)) ne font plus rien pendant "Fin" ; les persos des joueurs et des bots vivants restent en place ;
- `retourMenu()` (après ta scène) détruit les bots de `workspace.ArenaBots` et refait apparaître chaque joueur `EnArene` au
  lobby (nouveau perso). Ne détruis rien toi-même que tu n'as pas créé ; nettoie TES objets avant de rendre la main
  (ou au plus tard quand `Etat` quitte "Fin").
- Attribut `ReplicatedStorage.Etat` : "Fin" pendant toute ta scène, puis "Attente" (retour au lobby), puis "Vote" (lobby
  avec compte à rebours et vote de la map, partie auto).

## 5. Qui est bot
`estBot = true` dans le classement ; côté client, un bot est un Model de `workspace.ArenaBots` (sans Player). Dans l'attribut
`ReplicatedStorage.Scores` (JSON, publié pendant le match) : `{ n = nom, k = kills, m = morts, u = userId ou nil, s = série }`
→ `u == nil` = bot. Les bots ne sont jamais dans les classements sauvegardés.
