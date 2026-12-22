# Doublons et échanges entre joueurs (2026-12-19)

Demande du user : garder les **doublons** et pouvoir **échanger** des skins avec les autres joueurs ; un clic sur
l'avatar d'un joueur au lobby montre son **profil** ou lui **demande un échange**.

## Règles (décisions du user)

- **Ne s'échangent jamais** : les 5 Sheriffs de départ, les skins du passe de combat (Wyrmfire), le couteau Classic.
  Les couleurs RGX à 10 R$ s'échangent mais ne se **vendent** pas (sinon : Robux -> pièces).
- **Tous les autres skins de Sheriff** s'échangent, et les futurs skins de couteau aussi (même principe).
- **Bundle** (HOLLYQUILL) : son Sheriff et son couteau sont deux **parties** séparées ; on échange l'une, l'autre ou
  les deux. Un exemplaire numéroté garde son numéro (« #37 », (2026-12-22) sans « / 100 ») en changeant de
  main ; ceux des admins sont des « #000 ».
- **Pas de pièces** dans un échange, que des skins (8 au plus de chaque côté).
- **Doublon** : un skin échangeable déjà possédé qui ressort d'une caisse est **gardé** (x2, x3...). Bouton **SELL**
  dans l'inventaire : prix `vente` de la rareté (LobbyCommun `C.RARETES`) : UNCOMMON 150, RARE 400, EPIC 1 000,
  LEGENDARY 2 500, MYTHIC 5 000 (~1/5 du prix direct, jamais plus que le lot de pièces de la même rareté dans les
  caisses). On en garde toujours un ; un exemplaire numéroté ne se vend pas.
- **Bots du lobby** : profil visible (inventé d'après leur nom, toujours le même), ils refusent les échanges.
- Roblox : sans `PolicyService.IsPaidItemTradingAllowed`, le joueur voit les profils mais ne peut pas échanger.

## Données (sauvegarde du joueur, `ServerScriptService.Economie`)

| champ | sens |
| --- | --- |
| `skins[id] = true` | au moins 1 exemplaire de la partie principale (inchangé : tout l'ancien code s'y fie) |
| `doublons[id] = n` | exemplaires EN PLUS de la partie principale |
| `lames[id] = n` | exemplaires du couteau d'un bundle |
| `numeros["S:id"]` / `numeros["K:id"]` | numéros détenus (triés) ; `exemplaires[id]` = le plus petit (ancien affichage) |
| `limitesRecus[limite]` | 1er numéro du registre des 100 donné à ce compte (gardé pour les anciens serveurs) |
| `recusLimite` | (2026-12-22) TOUS les numéros du registre déjà donnés à ce compte (il peut en avoir plusieurs) : jamais redonnés, même partis en échange |
| `numerosARendre` | (2026-12-22) numéros retirés par l'admin, pas encore remis au stock |
| `echanges` | 20 derniers échanges (historique) |
| `versionInventaire = 1` | migration faite (un HOLLYQUILL possédé reçoit sa partie couteau, même numéro) |

Toujours passer par `E.ajouterUn` / `E.retirerUn` / `E.nombre` (Economie) pour donner, enlever, compter.

## Code

- `ReplicatedStorage.LobbyCommun` : `C.ECHANGE` (limites), `C.partiePrincipale`, `C.partieExiste`, `C.echangeable`,
  `C.prixVente`, `C.clePartie`.
- `ServerScriptService.Echanges` : demandes (20 s, 6 s entre deux), sessions, vérifications, échange d'un bloc sur
  des copies (rien n'est touché si une vérification échoue), sauvegarde immédiate des deux joueurs, journal
  `SS_Echanges_v1`, profils (`Profil`), annulation si l'un part / entre en match / ne fait rien pendant 5 min.
  Actions : `Profil`, `EchangeDemander`, `EchangeRepondre`, `EchangeOffre`, `EchangePret`, `EchangeAnnuler`,
  `EchangeTest` (Studio + admin : faux joueur « TestTrader »). Une offre qui change remet les deux ACCEPT à zéro ;
  ACCEPT des deux côtés -> 5 s -> échange.
- `ClientLobby.Echanges` : clic / tap sur un avatar (liseré blanc au survol sur PC), petit menu PROFILE / TRADE,
  panneaux « profil » et « echange », cartes des demandes reçues, écran « TRADE COMPLETE! ». Le menu, les demandes et
  l'écran de fin sont dans un ScreenGui à part (`EchangesDessus`, DisplayOrder 12) pour passer au-dessus du vote de
  la map. Tests sans souris (Studio) : attributs `TestClicAvatar` = "x,y" puis `TestMenuAvatar` = "PROFILE" / "TRADE".
- Vente : `Economie` action `VendreDoublon` ; `ClientLobby.Inventaire` bouton SELL + « x2 » sur les cartes.
- Panneau admin (F2) : « donner » un skin déjà possédé donne un doublon ; « retirer » enlève tous les exemplaires
  qui ne viennent pas d'un échange, et remet leurs numéros au stock (2026-12-22). Tests Economie : `doublon` ("S:Gaia" / "K:Hollyquill#37"), `echanges` (bascule le feu vert Roblox).
