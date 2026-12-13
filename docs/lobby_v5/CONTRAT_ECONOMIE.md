# Contrat : agent ÉCONOMIE (couleurs à 10 Robux, luck, VIP : serveur, données, produits) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/INTERFACES.md` (§1 à §4 : le modèle de données que tu
implémentes ; tu peux l'affiner, dis-le), le prompt §12, §13, §15, §17, l'état des lieux §D (D.2 à D.6) et §E, et
`docs/lobby/ECONOMIE.md` (section v4 en haut). Règles Roblox : https://create.roblox.com/docs/production/monetization/paid-random-items
(résumé : une luck achetée est un objet aléatoire payant « qui modifie une probabilité » : ses effets sont expliqués
en chiffres avant l'achat, les chances affichées sont celles qui s'appliquent quand elle est active, et elle est
cachée / refusée aux joueurs pour qui `PolicyService` dit `ArePaidRandomItemsRestricted`). Fichiers à lire :
`src/ReplicatedStorage/LobbyCommun.lua`, `src/ServerScriptService/Economie.lua`, `ArenaServer.server.lua` (SKINS,
skins des bots, `familleSkin`, MODE_TESTEUR / ADMIN.TOUT_DEBLOQUE), `AdminLobby.lua`, `ClientLobby/Etat.lua`,
`ClientChatBots.client.lua`.

Tes fichiers : des **patchs** (`docs/lobby_v5/economie/patchs/`) pour `LobbyCommun.lua`, `Economie.lua`,
`ArenaServer.server.lua`, `Etat.lua`, `ClientChatBots.client.lua`, `ClientLobby.client.lua`, `Hud.lua` (si besoin), et
le fichier `docs/lobby/ECONOMIE.md` (nouvelle section v5 en haut). Un nouveau module à toi si utile
(ex. `src/StarterPlayerScripts/ClientLobby/TitreVIP.lua` pour l'affichage du titre VIP au lobby).

## Ce que tu fais
1. **Couleurs de skin à 10 Robux** (prompt §12, INTERFACES §2) : un système GÉNÉRIQUE de couleurs (variantes) d'un
   skin de base : champs `base`, `source = "couleur"`, `produit` dans `C.OBJETS` ; produits `COULEUR_<id>` (type
   `couleur`, 10 R$, uniques, jamais aléatoires) ; aides `C.baseDe`, `C.couleursDe`, `C.estCouleur`,
   `C.peutAcheterCouleur`. Côté serveur : livraison au reçu (idempotente, `d.recus`), possession `d.skins[id]`,
   **équiper une couleur exige la base** (peutEquiperSheriff ; pense au cas TOUT_DEBLOQUE / MODE_TESTEUR qui débloque
   tout : un admin peut tout voir, mais le test « sans la base » doit rester possible : voir §5), un joueur qui avait
   déjà une couleur la garde, les couleurs ne sortent plus des caisses (le pilote les a déjà retirées de Bounty et
   Vault, LobbyCommun), ni du skin shop des pays restreints, ni du passe, ni des offres. Remplace les endroits où le
   préfixe `RGX_` est codé en dur côté serveur (familleSkin...) par la notion générique quand c'est sûr ; le compteur
   de kills à vie commun à une famille reste juste. Les bots n'ont jamais de couleur.
   Ajouter une couleur plus tard doit être simple : écris la marche à suivre dans ECONOMIE.md.
2. **Luck** (prompt §13, INTERFACES §3) : données `d.luck`, `C.LUCK`, `C.luckActive`, `C.chances(caisseId, indispo,
   luck)` (formule : raretés de rang >= LEGENDARY multipliées, la plus commune absorbe, total 100 ; vérifie TOUTES les
   caisses avec la luck max : aucune part négative), tirage serveur (`E.ouvrir`) et cotes envoyées au client
   (`E.cotes`) avec la luck du joueur, pour TOUTES les ouvertures (achetées, gagnées, OPEN FREE, OPEN ALL, admin).
   **Formules et prix à choisir par toi** (compare avec ce qui marche sur Roblox, honnête pour des enfants) : au moins
   une luck **permanente** et des lucks **de quelques heures et de quelques jours** ; le plus fort s'applique, pas
   d'empilement ; plafond `C.LUCK.MAX` (vérifie qu'il passe sur toutes les caisses). La durée court en temps réel
   (heure de fin). Produits Robux `LUCK_*` (type `luck`, `aleatoire = true`), livrés au reçu (un temporaire racheté
   pendant qu'il court : la durée s'ajoute, plafonnée et expliquée). Restrictions : `Et.produitVisible` les cache aux
   joueurs restreints et le serveur refuse / rend en pièces si un reçu arrive quand même (comme les caisses). Publie
   `luck` dans l'attribut `Lobby` (INTERFACES §3). Fonction serveur pour l'admin : `E.donnerLuck(joueur, d, mult,
   duree | "perm")` et `E.retirerLuck(joueur, d)` (l'agent ADMIN fait les boutons ; décris-lui l'appel dans ton compte
   rendu).
3. **VIP** (prompt §13, INTERFACES §4) : un **game pass** `VIP` (produit `type = "gamepass"`, `cle = "VIP"`) ; possession
   vérifiée à l'arrivée et après achat (comme 2X COINS : `verifierX2`, `PromptGamePassPurchaseFinished`) ; attribut
   joueur `VIP` + `vip` dans `Lobby`. **Au lobby, au-dessus du pseudo, un titre VIP vraiment stylé que tout le monde
   voit** (ex. BillboardGui au-dessus de la tête : plaque « VIP » or / champagne avec un liseré qui brille et un léger
   reflet qui passe, au-dessus du nom Roblox, qui reste lisible ; caché en match : attribut `EnArene`) ; un tag VIP
   coloré dans le chat (fusionne avec le `OnIncomingMessage` déjà pris par ClientChatBots : une seule fonction
   possible). Rien qui aide à gagner. Choisis le prix ; propose dans ECONOMIE.md d'autres avantages possibles (non
   activés). Le créateur possède d'office ses game pass : prévois un test (attribut serveur de test en Studio, ex.
   `ServerStorage` attribut `TestVIP`).
4. **Produits** : ajoute dans `C.PRODUITS` les définitions (cle, nom, type, robux, description honnête en anglais pour
   la page de l'achat) ; laisse les IDs à 0 dans `C.ID_PRODUITS` : **le pilote les crée par Open Cloud** à partir de ta
   liste (`docs/lobby_v5/economie/PRODUITS.md` : nom, prix, description, icône proposée) et remplit les IDs.
5. **Docs** : `docs/lobby/ECONOMIE.md` section v5 (raretés v5, couleurs, luck : formules + tableau des chances de
   chaque caisse sans / avec chaque luck, VIP, prix, avantages possibles du VIP, comment ajouter une couleur).

## Livrables
`docs/lobby_v5/economie/` : `patchs/*.json`, `PRODUITS.md`, `COMPTE_RENDU.md` (+ liste de contrôle en Play :
achat de test d'une couleur en Studio, refus sans la base, équiper, luck active -> chances affichées changées, fin de
luck, permanente, VIP vu par un 2e joueur, pays restreint simulé), `docs/lobby/ECONOMIE.md`. Les textes nouveaux.
**Relis tes patchs bloc par bloc** contre le dépôt (chaque `old_string` unique) : ArenaServer est à la limite des 200
variables locales (aucun `local` au niveau du script).
