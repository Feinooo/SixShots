# UI-C : CRATES, ouverture, LEADERBOARDS, RANKED, affichages 3D du lobby (2026-12-12)

Lot UI-C de la mission « LOBBY v2 façon Arène » (contrat : `docs/lobby_v2/CONTRAT_UI_V2.md` §4 et §5).
Fichiers : `src/StarterPlayerScripts/ClientLobby/Caisses.lua`, `Ouverture.lua`, `Classements.lua`, `Classe.lua`, `Monde.lua`.

Chaque module a en tête un petit bloc « DA » qui appelle les nouvelles fonctions de Style (UI-A) : `S.panneauSombre`,
`S.titre`, `S.boutonVert/Bleu/Or/Gris`, `S.desactiver`, `S.badge`, `S.onglets`, `S.compteARebours`,
`S.dateOuvertureClasse`. Chaque appel passe par un `pcall`, avec un secours propre, pour que l'écran marche même si
Style v2 n'est pas encore là ou change un détail. Aucune clé de `S.THEME` n'est lue : les couleurs sont des
constantes en tête de fichier (celles du contrat §3). Partout : Fredoka One, texte blanc avec un contour sombre
(22, 24, 38).

## Ce que fait chaque écran (et comment il reste « juste milieu »)
- **CRATES** (`caisses`) :
  - Le héros est la caisse choisie, en grand. On voit son modèle 3D qui se balance doucement, avec ses pièces
    `Anim_*` « attente ». Sinon, on voit son image.
  - Sous la caisse : son nom, son accroche, le prix, le bouton OPEN (ou OPEN FREE si on en a une) et le bouton
    `R$` si le produit Robux est proposé.
  - En bas, une rangée de vignettes pour changer de caisse, avec un compteur vert si on en possède.
  - À droite, les CHANCES de la caisse choisie (action `Cotes`). Elles sont groupées par rareté, avec chaque objet
    et son %. Elles sont donc toujours dans la même vue que le bouton d'achat. Les boutons d'achat restent gris tant
    que les chances ne sont pas chargées.
  - CHRISTMAS CRATE : un cadre rouge / or / vert, et une colonne avec « VERY RARE », « HOLLYQUILL LEFT 87 / 100 »
    et « ENDS IN » suivi du compte à rebours.
  - CHRISTMAS CRATE X2 (`NoelX2`) : visible seulement si on en a. Elle n'a pas de prix, seulement OPEN FREE, avec un
    badge X2 et SES propres chances. Le lien ODDS du jour 10 l'affiche quand même, avec ses chances et le message
    « Win it on day 10 of Daily Rewards! ».
  - HOLLYQUILL est marqué « BUNDLE: SHERIFF + KNIFE » dans les chances.
  - `Et.restreint()` : aucun achat, mais les caisses gagnées s'ouvrent quand même.
- **OUVERTURE** (plein écran, Z 70) :
  - Même déroulé que la v1 : 3 secousses, les néons qui montent l'échelle des raretés, le couvercle qui saute,
    l'éclat, la révélation, SKIP après 1 s.
  - Nouveaux modèles :
    - une pièce dont le nom finit par `_C` (ou qui est enfant de `Couvercle`, ou qui a l'attribut
      `Suit = "Couvercle"`) suit le couvercle ;
    - les pièces `Anim_*` de l'attribut JSON `Animations` tournent au bon moment : « secousses » de 0,35 à 1,65 s,
      « ouverture » au saut du couvercle, « attente » en continu ;
    - la caisse X2 prend le modèle de `base`.
  - HOLLYQUILL : écran LIMITED. On voit le SHERIFF et le KNIFE côte à côte (deux aperçus 3D avec leur étiquette),
    puis « CHRISTMAS 2026  #37 / 100 » sur la grosse cloche, et le bouton EQUIP BOTH (il équipe le Sheriff puis le
    couteau).
  - Boutons : EQUIP, OPEN ANOTHER (+ ODDS quand c'est payant), CLOSE.
  - Le bandeau « X unboxed HOLLYQUILL #37 / 100! » s'affiche à Y 140 dans le lobby (réglage `Y_ANNONCE_LOBBY`).
- **LEADERBOARDS** (`classements`) :
  - 5 onglets en pilules : KILLS, BEST STREAK, WINS, WIN STREAK, RANKED.
  - Le héros, à gauche : le podium 1-2-3, avec de grosses têtes et des marches or / argent / bronze.
  - À droite : le TOP 100 qui défile, avec MA ligne surlignée en or si j'y suis. MA ligne est aussi toujours
    visible en bas (« #57 », sinon « 100+ » avec ma valeur).
  - Le petit sélecteur NORMAL | RANKED (stats du classé) n'apparaît que quand le classé est ouvert.
  - Onglet RANKED quand le classé est fermé : « RANKED », « OPENS IN » et un gros compte à rebours, au lieu d'une
    liste vide. Le classement apparaît tout seul à l'heure d'ouverture.
  - `ctx.ouvrir("classements", { onglet = "RANKED" })` accepte l'id ou le nom affiché.
- **RANKED** (`classe`) :
  - Fermé (avant `Et.global.classeOuverture`), le héros montre :
    - « RANKED », puis « OPENS IN » et un très gros compte à rebours mis à jour chaque demi-seconde ;
    - 3 lignes qui donnent envie : « 1 vs 1 duels against real players. », « Climb from IRON to SIXSHOOTER. »,
      « First to 7 kills wins. » ;
    - les 7 emblèmes, le plus haut un peu plus grand ;
    - « Get ready: reach tier 5! » ou « You're ready! See you there. » ;
    - le bouton LOCKED en gris (un clic affiche « Ranked opens soon »).
  - Un admin voit en plus « ADMIN: ENTER ANYWAY », qui envoie `Classe "rejoindre"` puis devient LEAVE QUEUE.
  - À l'heure d'ouverture, le panneau passe tout seul, sans recharger, au panneau de la v1 dans la nouvelle DA :
    - à gauche, mon rang (emblème, RP, barre, placement, 4 stats) ;
    - à droite, HOW IT WORKS, FIND A DUEL (vert) ou LEAVE QUEUE (gris), la liste des rangs et LEADERBOARD.
  - Hors du panneau, comme la v1 (nouvelle DA) : le bandeau de file, OPPONENT FOUND, l'écran de fin de duel et le
    bandeau du serveur de duel.
- **MONDE** (lobby, à chaque joueur) :
  - Les SurfaceGui sont dans PlayerGui (`Adornee` = le marqueur, face Front, LightInfluence 0, `ResetOnSpawn`
    false). Ils s'éteignent en match.
  - `Tableau_Classe/Kills/Serie/Victoires/SuiteVictoires` : le TOP 100 défile tout seul (22 px/s, arrêt de 3 s en
    haut et en bas). Il se met en pause 6 s si le joueur fait défiler la liste lui-même. 1-2-3 sont en or / argent /
    bronze, et MA ligne est fixée en bas. Les données sont redemandées au plus toutes les 60 s, une à la fois,
    seulement dans le lobby. Le tableau RANKED montre « OPENS IN » et le compte à rebours tant que c'est fermé.
  - `Enseigne_Classe` est entièrement dessinée ici, sur le gabarit des enseignes du serveur :
    - un panneau sombre arrondi, avec un contour violet (150, 80, 255) ;
    - « RANKED » en gros et en blanc ;
    - dessous, « OPENS IN » et le compte à rebours tant que c'est fermé, puis « 1 VS 1 DUELS ».
  - `Ecran_Noel` : l'image `caisse_Noel` (sinon la caisse 3D qui tourne), « CHRISTMAS CRATE »,
    « ONLY 100 HOLLYQUILL », « HOLLYQUILL LEFT » avec les restants en direct (sinon « HOLLYQUILL: SOLD OUT »),
    « ENDS IN » avec le compte à rebours (sinon « EVENT OVER »), et un contour rouge / or / vert qui tourne.
  - `Ecran_Passe` : le Wyrmfire en 3D qui tourne, « BATTLE PASS », la pastille MYTHIC,
    « TIER 50 PREMIUM: WYRMFIRE » et « ONLY IN THE BATTLE PASS ». Tout est lu dans `C.PASSE.OBJECTIF`.
  - `Ecran_Classe` : « RANKED », « OPENS IN » et un énorme compte à rebours, puis « RANKED IS OPEN! » et
    « 1 VS 1 DUELS », avec les emblèmes.
  - `Socle_Wyrmfire` : le vrai modèle `Sheriff_Wyrmfire` (x 2,2), qui tourne et flotte, avec une lueur orange
    (PointLight). Si le modèle n'est pas encore chargé, on réessaie 6 fois, toutes les 5 s.
  - Comme la v1 : les caisses sur les `Socle_Caisse_<id>` (pivot remis au centre du dessous, pièces `Anim_*`
    « attente »), la caisse de Noël seulement pendant l'événement, les piles `Deco_Caisse_N`, le
    `Presentoir_Arme` (TON Sheriff) et le `Tableau_Passe`.
  - Si un marqueur arrive plus tard (streaming), il est installé à son arrivée.

## À vérifier en Play
1. **CRATES** :
   - le héros, les vignettes et les chances tiennent en 800 x 360 (téléphone) ;
   - les chances s'affichent avant que OPEN / R$ deviennent cliquables ;
   - X2 : visible seulement si on en a, avec ses propres chances ;
   - le lien ODDS du jour 10 affiche la X2 même si on n'en a pas.
2. **Ouverture** avec les nouveaux modèles :
   - le couvercle s'ouvre vers le haut ;
   - les néons `_C` suivent le couvercle ;
   - les `Anim_*` tournent autour du bon axe (l'axe du JSON est lu dans le repère du pivot du modèle) ;
   - HOLLYQUILL : les deux aperçus et EQUIP BOTH équipent bien les deux.
3. **LEADERBOARDS** :
   - les têtes du podium se chargent ;
   - MA ligne est juste ;
   - l'onglet RANKED est fermé avec le compte à rebours.
4. **RANKED** :
   - le compte à rebours tourne ;
   - un admin voit ADMIN: ENTER ANYWAY, et la file marche ;
   - en changeant `C.CLASSE.OUVERTURE` pour une date passée, le panneau passe à FIND A DUEL sans recharger.
   - Bandeau de file : `Y_BANDEAU_LOBBY = 72` (haut centre, sous les pièces) ; vérifier qu'il ne chevauche pas le
     HUD d'UI-A ni le vote des maps.
5. **Monde** :
   - le sens et la lisibilité des 3 écrans et de l'enseigne (face Front des marqueurs) ;
   - les tableaux défilent tout seuls ;
   - la molette ou le doigt font défiler un tableau. Le client met `CanQuery = true` sur les marqueurs `Tableau_*`
     (seulement chez lui) pour que la souris puisse les viser. Si ça ne défile pas, c'est là qu'il faut regarder.
   - les caisses tournent sur elles-mêmes et restent posées sur leur socle ;
   - le Wyrmfire est bien à hauteur d'yeux (`ECHELLE_ARME` en tête de Monde.lua).
6. Langue française : les nouveaux textes ci-dessous sont à ajouter aux dictionnaires.

## Nouveaux textes anglais (à ajouter aux dictionnaires de traduction)
| Texte | Où |
|---|---|
| `VERY RARE` | Caisses : pastille de la CHRISTMAS CRATE |
| `HOLLYQUILL LEFT` | Caisses (pastille) ; Monde (Ecran_Noel), suivi à part de « 87 / 100 » |
| `ENDS IN` | Caisses ; Monde (Ecran_Noel), suivi à part du compte à rebours (« 9D 14H », « 13H 05M », « 04:59 ») |
| `BUNDLE: SHERIFF + KNIFE` | Caisses (ligne du HOLLYQUILL dans les chances) ; Ouverture (sous le nom) |
| `Win it on day 10 of Daily Rewards!` | Caisses : X2 qu'on n'a pas (ouverte par le lien ODDS) |
| `R$ {#1}` | Caisses : bouton Robux (R$ ne se traduit pas) |
| `EQUIP BOTH` | Ouverture : bouton du HOLLYQUILL |
| `OPENS IN` | Classe, Classements, Monde (enseigne, Ecran_Classe, Tableau_Classe), suivi à part du compte à rebours |
| `The leaderboard starts when Ranked opens.` | Classements (onglet RANKED fermé) ; Monde (Tableau_Classe fermé) |
| `1 vs 1 duels against real players.` | Classe (vue fermée) ; Monde (Ecran_Classe) |
| `Climb from IRON to SIXSHOOTER.` | Classe (vue fermée) — IRON / SIXSHOOTER = noms de rangs |
| `Get ready: reach tier {#1}!` | Classe (vue fermée, palier < 5) |
| `You're ready! See you there.` | Classe (vue fermée, palier >= 5) |
| `ADMIN: ENTER ANYWAY` | Classe : bouton réservé aux admins |
| `Ranked opens soon` | Classe : toast du bouton LOCKED (même texte que la réponse du serveur) |
| `TOP 100  -  ALL SERVERS` | Monde : sous-titre des 5 tableaux (remplace « TOP 10  -  ALL SERVERS ») |
| `RANKED IS OPEN!` | Monde : Ecran_Classe une fois ouvert |
| `ONLY {#1} HOLLYQUILL` | Monde : Ecran_Noel ({#1} = 100) |
| `TIER {#1} PREMIUM: {2}` | Monde : Ecran_Passe ({#1} = 50, {2} = nom du skin, ne se traduit pas) |
| `ONLY IN THE BATTLE PASS` | Monde : Ecran_Passe |

Textes déjà dans `docs/traduction/textes_source.lua` et réutilisés tels quels : par exemple LOCKED, LEAVE QUEUE, FIND A
DUEL, `{#1} RP`, `TIER {1} / {2}`, `NEXT: {1}`, EVENT OVER, `HOLLYQUILL: SOLD OUT`, CHRISTMAS CRATE, YOU,
`1 VS 1 DUELS`, `Only {#1} in the whole game!`, `Sheriff and knife equipped!`, et toutes les phrases v1 du classé.
Les comptes à rebours (« 9D 14H ») et les nombres (« 87 / 100 », « #57 », « 100+ ») sont dans des labels à part et ne
se traduisent pas.
