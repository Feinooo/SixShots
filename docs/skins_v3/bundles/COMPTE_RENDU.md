# BUNDLES, partie client : compte rendu (2027-01-02)

Rien n'a tourné : pas de Studio ni d'exécuteur Luau ici. Le code est relu et contrôlé par un petit script (blocs fermés, noms inconnus, moins de 200 locales). Tout reste à voir en Play.

## Fichiers
| Fichier | Changement |
|---|---|
| `ClientLobby/Bundles.lua` (nouveau) | le stand, l'invite, l'écran `bundles`, `M.acheter(id)` (seul chemin d'achat), `M.note(b)` (la phrase « déjà une moitié ») |
| `ClientLobby.client.lua` | `"Bundles"` dans `ORDRE`, avant `"Stats"` |
| `ClientLobby/Monde.lua` | `M.outils = { modeleArme, copieArme, orienterArme }` |
| `ClientLobby/BoutiqueDeco.lua` | `D.garder(groupe, oui)` : un autre menu anime ses groupes sans que la boutique les éteigne |
| `ClientLobby/Boutique.lua` | onglet BUNDLES (caché si `Et.bundles()` est vide), page refaite quand un bundle sort ou change de main, achat envoyé à `Bundles.acheter`, THANK YOU : « ANDROMEDA SHERIFF » et « ANDROMEDA KNIFE » au lieu de deux fois « ANDROMEDA » |
| `ClientLobby/BoutiquePages.lua` (CRLF gardé) | `Pg.pageBundles`, une diapo dans FEATURED (le premier bundle en vente qu'il n'a pas en entier) |

`Style.lua`, `Panneaux.lua`, `Vitrine.lua` : pas touchés.

## Ce que le modèle doit respecter (installation)
- `ReplicatedStorage.StandBundles` : un **Model**, pièces nommées comme au contrat. `Marqueur_Origine` et `Marqueur_Arme_i` : Part ou Attachment. La rotation de `Marqueur_Origine` est le repère du stand (avant = -Z) : la laisser à zéro si les pièces n'ont pas été tournées.
- `workspace.Lobby.Marqueurs.Stand_Bundles` : une Part dont le **centre** est à la hauteur du sol et dont la face avant regarde le centre. Seul son lacet compte. Pose de la fiche : `CFrame.lookAt(Vector3.new(-15, sol, 29), Vector3.new(0, sol, 0))`, sans demi-tour.
- Collisions : des Parts nommées `Collision...` dans le modèle servent si elles existent ; sinon les boîtes de `COLLISIONS` (Bundles.lua) sont posées. Elles sont les mêmes que les 13 boîtes de `fiche.json`, CanQuery = false compris. Toutes les autres pièces passent sans collision.
- Plaques : penchées de 32 degrés comme dans la fiche (taille et position de la face recalculées : elles tombent juste) ; les écrans sont des Parts ajoutées par le code, rien à préparer ; un attribut `Inclinaison` (degrés) sur `Plaque_i` change l'angle.
- Les néons sont peints par le code (`Neon_Led` champagne, `Neon_Socle_i` à la rareté, gris si le socle est vide).

## Choix
- L'invite est à nous (Style Custom, BillboardGui dans PlayerGui) : elle est traduite et montre E, le bouton X de la manette ou un doigt selon `PreferredInput`.
- Une moitié déjà à lui : écrit sur la carte de la boutique et sur l'écran, puis une confirmation avant la fenêtre Roblox. Dans FEATURED, seulement la confirmation.
- Les caisses de l'écran : celles qui se vendent en ce moment ; aucune si `Et.restreint()`.
- ANDROMEDA : la v3 n'a plus de planète ni d'orbite, donc aucune pièce n'est animée à part. Sa carte émissive est montée à 0,9 au moins sur le stand, et ses étincelles prennent la texture d'étoile de la v2.

## Doutes
- Le cadrage réel des armes sur les socles (tailles : table `EXPO`), la lisibilité des plaques et la place de l'invite.
- Dans les ViewportFrame (écran, boutique), la galaxie dépend de ce que Roblox dessine des cartes émissives.
- Le stand n'existe que chez le joueur : le serveur et les bots ne le connaissent pas, un bot peut le traverser.
- Boutique au téléphone : DETAILS garde la hauteur des boutons de la boutique (48, soit ~28 vrais pixels) ; toucher les armes ouvre aussi l'écran.

## Tests en Play (barre de commande, côté Client)
`require(...ClientLobby.Panneaux)` depuis la barre donne une copie séparée du module : il n'ouvre rien. D'où l'attribut `TestBundle`, lu dans Studio seulement.
```lua
local L, moi = game.ReplicatedStorage.ArenaRemotes.Lobby, game.Players.LocalPlayer
L:InvokeServer("Test", "sorties", 0)                       -- les bundles sortent tout de suite : stand + onglet
moi:SetAttribute("TestBundle", "Andromeda")                -- l'écran BUNDLE
moi:SetAttribute("TestBundle", "BOUTIQUE")                 -- l'onglet de la boutique
moi:SetAttribute("TestBundle", "MERCI Andromeda")          -- THANK YOU, purement visuel
L:InvokeServer("Test", "doublon", "S:Andromeda")           -- il a déjà le Sheriff : la note, puis la confirmation avant l'achat
L:InvokeServer("Test", "recu", "BUNDLE_Andromeda|essai1")  -- faux reçu : donne les deux, THANK YOU, puis OWNED partout
L:InvokeServer("Test", "restreint")                        -- plus de caisses sur l'écran (rebascule au 2e appel)
print(workspace:FindFirstChild("LobbyBundlesClient"))      -- le stand ; nil en match, revient au lobby
```
À la main : E devant chaque socle, clic et toucher sur le socle, VIEW puis retour ; simulateur de téléphone ; manette (X ouvre, B ferme).
