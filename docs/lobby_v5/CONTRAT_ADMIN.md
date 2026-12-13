# Contrat : agent ADMIN (panneau admin tout en français + remise à zéro de SA progression) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/INTERFACES.md`, le prompt §8, §9, §13 (« le panneau admin
peut donner de la luck pour les tests »), §15, l'état des lieux §F.3 (le panneau v4) et **§E (données du joueur et
pièges d'une remise à zéro)**, la capture `C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v4\admin_f2_test_tools.jpg`.
Fichiers : `ClientLobby/Admin.lua` et `ServerScriptService/AdminLobby.lua` (à toi), `Economie.lua`, `ArenaServer.server.lua`
(MODE_TESTEUR, ADMIN, attribut Admin, AdminTest), `ClientTraduction.client.lua`, `Traduction.lua`, `Classe.lua`.

Tes fichiers : `src/StarterPlayerScripts/ClientLobby/Admin.lua`, `src/ServerScriptService/AdminLobby.lua`, patchs pour
le reste (`Economie.lua`, `ArenaServer`, `ClientTraduction`...).

## Ce que veut le user
> « Je veux que tu mettes en français le panneau admin. »
> « Je veux aussi pouvoir réinitialiser ma progression dans le jeu : tu mets cette option dans mon panneau admin. »

## Ce que tu fais
1. **Tout le panneau en français** (prompt §8) : titres, onglets, boutons, fenêtres de confirmation, messages de
   réponse du serveur (« Not allowed », « Already owned », « Done »...), ligne d'état, historique, infos, bandeau
   d'annonce côté admin, bouton « ADMIN F2 ». Français simple et clair (le user est débutant), sans emoji. Il est en
   français pour TOUT le monde (seuls les admins le voient), quelle que soit la langue du jeu, et **la traduction
   automatique du jeu ne doit pas l'abîmer** (aujourd'hui ClientTraduction remplace des mots anglais par correspondance :
   coupe-le proprement pour le panneau, ex. un attribut sur son ScreenGui que ClientTraduction respecte (patch) +
   `AutoLocalize = false`). Le message d'annonce envoyé à tout le monde reste tel que l'admin l'écrit. N'oublie pas la
   rangée « ADMIN - PICK THE MAP » du vote (ArenaMenu, vue par tous en MODE_TESTEUR) : elle n'est pas dans le panneau,
   laisse-la en anglais (traduite par le jeu).
2. **Réinitialiser SA progression** (prompt §9) : une option dans le panneau (rubrique joueur, cible = soi-même ; et si
   c'est simple et sûr, un autre joueur ciblé), avec une **vraie confirmation** qu'on ne déclenche pas par erreur (par
   exemple : fenêtre qui liste ce qui sera perdu et ce qui est gardé + bouton à maintenir 3 secondes, ou un mot à
   taper). Après, le profil ressemble **vraiment à celui d'un nouveau joueur**. Décide proprement ce qui repart à zéro et
   ce qui est gardé à partir de l'état des lieux §E, et écris-le dans ton compte rendu ET dans la fenêtre de
   confirmation. Pièges (§E) : registre des HOLLYQUILL numérotés (que devient son exemplaire ? s'il le rend, la
   copie revient-elle dans le stock ? décide et explique) ; reçus d'achats Robux (`d.recus`, `d.adminRecus`) à GARDER
   (sinon double livraison) ; top 100 (OrderedDataStore) qui garderaient les anciennes valeurs : retire ses entrées ;
   game pass non réinitialisables (2X COINS, VIP : propriété Roblox) ; drapeaux de version (à garder, sinon les
   migrations se rejouent) ; réglages (à garder) ; luck (`d.luck`, ajoutée par l'agent ÉCONOMIE : remise à zéro) ;
   écrire par le chemin normal (données en mémoire + `E.ecrireDonnees` + `E.publier`), jamais un SetAsync direct ;
   rafraîchir les attributs (KillStreakPersistant, KillsArmes...) et les menus ouverts. **MODE_TESTEUR et
   ADMIN.TOUT_DEBLOQUE rendent le test trompeur** (l'admin peut tout équiper même après la remise à zéro) : ajoute au
   panneau un interrupteur « Voir comme un joueur normal » (pour cet admin seulement, le temps de la session : ni
   TOUT_DEBLOQUE ni MODE_TESTEUR pour ses skins) pour pouvoir vérifier. Le profil Studio est à part (`..._STUDIO`,
   recopié du vrai profil s'il est vide) : la remise à zéro ne doit pas déclencher cette recopie.
3. **Outils de test des nouveautés** (pour le pilote) : donner / retirer de la **luck** (multiplicateur + durée ou
   permanente : l'agent ÉCONOMIE fournit `E.donnerLuck(joueur, d, mult, duree | "perm")` et `E.retirerLuck(joueur, d)`
   dans Economie : appelle-les ; s'ils n'existent pas encore, bouton grisé), basculer un **VIP de test** (attribut
   `VIP` du joueur, sans toucher au vrai game pass), et la nouvelle échelle des raretés dans l'onglet OBJETS
   (`C.RARETE`, déjà en place).
4. Chaque appel reste revérifié côté serveur (admin seulement, anti-rafale) comme aujourd'hui.

## Livrables
`Admin.lua`, `AdminLobby.lua`, `docs/lobby_v5/admin/` : `patchs/`, `COMPTE_RENDU.md` (ce qui est remis à zéro / gardé,
+ liste de contrôle en Play : tout le panneau en français en langue FR et EN, remise à zéro -> profil neuf vérifié par
un extrait Luau qui lit les données, interrupteur « joueur normal », luck donnée / retirée).
