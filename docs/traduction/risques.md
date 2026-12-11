# Traduction : risques trouvés dans le code (2026-12-11)

Relevé en lecture seule dans ArenaMenu, ArenaJeu, ArenaServer, Finishers, PosesPersos, ReplicatedStorage et le lobby en cours (ClientLobby/*, LobbyCommun, Economie, Classe, LobbyMonde).

## 1. Code qui relit un `.Text` pour le comparer à un texte

**Aucun.** Nulle part le code ne lit un `.Text` pour le comparer à un littéral (du genre `if bouton.Text == "PLAY"`), ni pour le recopier ailleurs. Tous les états sont gardés dans des variables (`pret`, `etat`, `enCapture`...), donc traduire les labels ne casse aucune logique.

À garder comme règle pour le lobby en cours d'écriture (Inventaire, Passe, Caisses, Boutique, Classements... pas encore écrits) : ne jamais relire un `.Text`.

- Exemple déjà présent : `ClientLobby/Hud.lua:61` ouvre la boutique avec `{ onglet = "COINS" }`. Quand le module Boutique sera écrit, il devra choisir l'onglet par cet identifiant, jamais en comparant le texte affiché d'un onglet (qui sera traduit).

## 2. Code qui mesure un texte pour placer l'interface

| Où | Ce que fait le code | Risque |
|---|---|---|
| `ArenaJeu.client.lua:2459-2460`, utilisé à `2476` et `2520` (fil des kills, haut droite) | `largeurTexte` mesure chaque morceau avec `GetTextSize` (TextSize 14, Gotham gras). Il calcule ainsi la largeur du CanvasGroup de la ligne (`2491`) et la largeur exacte de chaque label (`w + 2`). | **Moyen.** La mesure se fait sur l'ANGLAIS (« died », pseudos), avant que le moteur traduise. Une traduction plus longue de « died » ne tient pas dans son label de `w + 2` px. Comme ClientTraduction rétrécit le texte qui ne tient pas, le mot sera écrit plus petit (pas coupé) et ne recouvrira pas le reste. Correction propre : traduire le morceau AVANT de mesurer (passer `m[2]` par la fonction de traduction du module `Traduction` dans `largeurTexte` et dans le `Text`). Le label garderait alors sa taille normale. |
| `ArenaJeu.client.lua:2569-2570`, utilisé à `2585` (taille du CanvasGroup) et `2592` (labels) (ligne « HEADSHOT PSEUDO » / « Eliminated PSEUDO » en bas au milieu) | Même principe : `GetTextSize` (TextSize 19, Gotham Black) sur « HEADSHOT » / « Eliminated », puis taille du CanvasGroup et de chaque label. | **Moyen.** Mêmes conséquences : une traduction plus longue sera rétrécie. Même correction : traduire avant de mesurer. |
| `ArenaJeu.client.lua:6094` (chiffres des dégâts) | Mesure les deux moitiés d'un nombre de dégâts. | **Aucun** : uniquement des chiffres, jamais traduits. |
| `ArenaMenu.client.lua:628` (menu principal) | Mesure la hauteur du nom du jeu pour placer « D E A T H M A T C H » et le bouton PLAY en dessous. | **Faible.** Le nom du jeu n'est pas traduit (il n'est pas dans le dictionnaire). Il ne faut PAS l'y ajouter, sinon la mise en page du menu serait calculée sur l'ancien texte. |

Aucune mesure dans ClientLobby, LobbyCommun, ni dans les scripts serveur.

## 3. Autres points de vigilance pour le moteur

1. **Texte posé avant le parent.** Les fonctions `texte()` et `bouton()` (ArenaMenu, ArenaJeu, ClientLobby/Style) mettent `Text` AVANT `Parent`. Le moteur doit donc traduire au moment où le label est ajouté (`DescendantAdded`), pas seulement quand `Text` change. ClientTraduction le fait déjà.

2. **Textes que le moteur ne voit pas** (pas des TextLabel) :
   - `LobbyMonde.lua:161` : l'invite ProximityPrompt des zones du lobby. `ActionText = "Open"` et `ObjectText` = nom de l'enseigne (PLAY, CRATES...). C'est Roblox qui l'affiche, le moteur ne la traduit pas. Il faudrait que le client pose lui-même `ActionText` / `ObjectText` traduits, ou une invite personnalisée (`Style = Custom`).
   - `Classe.lua:261` : message de `Kick` à la fin d'un duel classé (« Ranked duel over. Rejoin SixShot Revolvers to keep playing! »). C'est un écran Roblox, et le serveur ne connaît pas la langue choisie dans le jeu. Il reste en anglais, sauf si le serveur lit un attribut de langue du joueur (ClientTraduction pose `Langue`).
   - leaderstats « Kills » / « Level » (`ArenaServer:6093-6094`) : uniquement dans la liste des joueurs Roblox, que le jeu cache. Rien à faire.

3. **Collisions entre une entrée exacte et un nom propre.** Le moteur traduit tout label dont le texte entier est une entrée exacte.
   - Le skin « Gold » est affiché en majuscules (« GOLD ») sur la carte d'arme en jeu (`ArenaJeu:2019`) et dans les récompenses du lobby (`LobbyCommun:447`, `string.upper(o.nom)`). Il serait traduit comme le rang « GOLD » (« OR »). Même risque pour tout futur skin qui porte un mot du dictionnaire.
   - Un pseudo identique à une entrée (« Aim », « Menu », « Jump », « Error »...) serait traduit dans le tableau des scores, le fil des kills, etc.
   - Parade possible : ne pas traduire les labels qui affichent un nom (attribut du genre `NePasTraduire` sur le label), ou ne traduire les entrées courtes que dans les labels connus.

4. **Modèle trop large : `{1}x {2}`** (`LobbyCommun:443`, « 2x STARTER CRATE »). Avec `^(.-)x (.-)$`, il correspond à n'importe quel texte qui contient « x » suivi d'un espace : des pseudos (« Alex Smith »), des noms de skins... Si une langue change l'ordre (ex. « {2} ×{1} »), ces textes seront abîmés. Deux solutions :
   - les traducteurs gardent exactement « {1}x {2} » ;
   - ou le moteur n'accepte un {n} que s'il est un nombre quand le modèle le demande, ou le code écrit plutôt « x2 STARTER CRATE » sous forme d'entrée dédiée.

5. **{n} construit avec un modèle : pas traduit.** Le moteur ne traduit un {n} que s'il est une entrée EXACTE.
   - `ClientLobby/Monde.lua:166` « NEXT: {1} » : si {1} vaut « 250 COINS » ou « +100 XP » (eux-mêmes des modèles), ce morceau reste en anglais. Un nom de caisse seul (« OUTLAW CRATE ») est bien traduit.
   - Même problème pour les récompenses groupées « LEGEND VAULT + 1,000 COINS ». J'ai ajouté les modèles « {1} + {2} COINS » et « {1} COINS + {2} + {3} » pour les couvrir.
   - Le mieux serait que `C.texteRecompense` traduise lui-même chaque morceau.

6. **Rangs du mode classé.** `LobbyCommun:417` colle le rang et la division (« GOLD II »). Le moteur ignore un modèle « {1} {2} », parce que sa partie fixe n'a pas de lettres. Les 18 combinaisons sont donc dans l'inventaire comme entrées exactes, plus les 7 rangs seuls. Si un rang ou une division est ajouté, il faudra ajouter les combinaisons.

7. **Textes envoyés par le serveur.** Les réponses de la boutique (`ArenaServer:3358-3382`), du lobby (`Economie`, `Classe`) et les descriptions de maps (`ArenaServer:1050...2864`) sont des clés du dictionnaire. Si quelqu'un change une virgule côté serveur, la traduction ne se fait plus. Il faut garder ces chaînes identiques, ou mettre à jour l'inventaire en même temps.

8. **Labels à largeur fixe où l'anglais est déjà juste.** ClientTraduction rétrécit le texte, mais il devient vite illisible si la traduction est beaucoup plus longue :
   - SETTINGS : libellés des lignes (45 % de la ligne, TextSize 14 ; « Dynamic (opens when moving / shooting) » remplit déjà la place) ; valeur du réglage Style (142 px) ; bouton de touche pendant la capture, « PRESS A KEY (ESC CANCEL) » (186 px, TextSize 12).
   - Profil : « LEVEL {1} » (82 px).
   - Vote : badge « VOTED » (62 px).
   - Haut de l'écran en jeu : « TIED » (60 px).
   - Boutons ronds tactiles : FIRE 88 px, AIM 62 px, SLIDE 64 px, SWAP 56 px.
   - Cartes d'armes : SHERIFF / KNIFE (108 px, TextTruncate).
   - Ligne d'info des skins du LOADOUT (138 px, TextSize 11).

   Le champ `max` de l'inventaire en tient compte.

9. **Texte affiché en lettres espacées.** « D E A T H M A T C H » (`ArenaMenu:636`) est écrit avec un espace entre chaque lettre. La traduction doit suivre le même style.

10. **Texte RichText.**
    - Aide du spectateur et « PRESS <touche> TO RESPAWN » (`ArenaJeu:6485-6487`) : les balises `<font>` doivent rester intactes dans les traductions. Le moteur traduit d'abord le texte entier, sinon chaque morceau entre balises. Les morceaux « NEXT PLAYER », « PREVIOUS », « PRESS », « TO RESPAWN » sont donc aussi dans l'inventaire.
    - « TAP THE SCREEN  -  NEXT PLAYER » est dans un label RichText : une traduction ne doit pas contenir de « < » ou de « & » nus.

11. **Fin de partie, cas limite** (`ArenaJeu:6553`). Sans place (`data.rang` nil) mais avec une série de victoires, le label vaut « `   -   WIN STREAK 3` ». Le moteur enlève les espaces du début : c'est l'entrée « -   WIN STREAK {1} ».

## 4. Lobby v2 (ajout du 2026-12-11 après-midi)

Relevé en lecture seule dans les nouveaux écrans du lobby (ClientLobby/Connexion, Inventaire, Caisses, Ouverture, Boutique, Passe, Classements, Classe, jusqu'au commit 09e2060). Les entrées sont dans la section « LOBBY v2 » à la fin de `textes_source.lua`.

1. **`.Text` relu : toujours aucun.** Les onglets et les modes sont choisis par identifiant (`Boutique` : `ONGLETS` / `ALIAS`, `Classements` : `onglet` / `mode`). `Classements.lua:378` accepte aussi le nom affiché (« BEST STREAK ») comme argument, mais cet argument vient du code, pas d'un label : sans risque tant que personne ne lui passe un `.Text`.

2. **Mesures de texte : aucune** (`GetTextSize`, `TextBounds`) dans le lobby. Mais la place se gère de trois façons, avec des effets différents sur une traduction plus longue :
   - **TextScaled + taille max** (`tailleMax`, ~70 labels dans Inventaire, Boutique, Passe, Connexion) : ClientTraduction ne touche pas ces labels, ils rétrécissent seuls. Une traduction longue devient vite petite, surtout sur les cartes de l'inventaire (« où l'avoir » sur 136 px, max 12), le sous-titre de DAILY REWARDS et la note du SKIN SHOP.
   - **AutomaticSize** (pastilles NEW! / DUPLICATE, bandeau de file du classé, bandeau « RANKED DUEL  -  first to 7 kills », annonce LIMITED, ligne « SHERIFF + KNIFE ») : le cadre s'agrandit, rien ne rétrécit. Sur téléphone, un texte très long peut sortir de l'écran.
   - **TextTruncate** (`Caisses.lua:255-271` lignes des cotes, `Classe.lua:287` ligne d'état, `Classe.lua:364-370` bandeau de file) : ClientTraduction voit que le texte ne tient pas et le rétrécit au lieu de le couper.

3. **{n} qui reçoit un modèle : reste en anglais** (le moteur ne traduit un {n} que si c'est une entrée EXACTE).
   - « TODAY YOU GOT: {1} » (`Connexion:497`) et « YOU GOT: {1} » (`Passe:287`) : {1} = « 100 COINS », « +250 XP », « BOUNTY CRATE + 500 COINS », « SAKURA (duplicate: +220 COINS) »... J'ai ajouté des entrées dédiées pour les cas courants (« TODAY YOU GOT: {#1} COINS », « TODAY YOU GOT: +{#1} XP », « TODAY YOU GOT: {1} + {#2} COINS », « YOU GOT: {#1} COINS »). Les autres mélanges restent en partie en anglais.
   - « Comes with the {1} Sheriff. {2} » (`Inventaire:172`) : quand {2} vaut « Battle Pass tier 20 », c'est un modèle. Il y a donc deux entrées dédiées (gratuit / Premium).
   - « Searching...  {1}  -  {2} » (`Classe:148`) et « {1}  -  You can keep playing... » (`Classe:389`) : {2} / {1} = « 3 players in queue ». Je les ai couverts avec des entrées complètes (singulier et pluriel).
   - « Couldn't load the odds ({1}). » (`Caisses:313`) : le message du serveur n'est traduit que si c'est une entrée exacte.
   - Correction propre pour tout ce point : faire traduire chaque morceau par le module `Traduction` AVANT de les coller (`C.texteRecompense`, `resumeTexte`, `texteFile`, `commentObtenir`).

4. **Durées avec unités anglaises.** « 10h 19m » / « 12m 30s » (`Connexion:78-84`) et « 3d 12h » (`Caisses:92-96`) passent dans {1} : les lettres d / h / m / s restent en anglais dans toutes les langues. Il faudrait les écrire en chiffres (« 10:19:00 ») ou former la durée avec le moteur.

5. **Listes de caisses dans « où l'avoir »** (`Inventaire:188-193`) : le code colle les noms (`table.concat(noms, ", ")`). Les 5 listes possibles aujourd'hui, avec et sans « or the Skin Shop », sont des entrées exactes. Si le contenu de `C.CAISSES` change, une nouvelle liste apparaîtra et restera en anglais. Le mieux est de traduire chaque nom avant de les coller.

6. **Titre de rareté des cotes ignoré** (`Caisses:221`, « EPIC  -  18% ») : le modèle « {1}  -  {2} » n'a pas de lettres, le moteur l'ignore. La rareté reste donc en anglais à cet endroit. Correction : mettre la rareté et le pourcentage dans deux labels séparés.

7. **RichText sur deux lignes : bannière du passe** (`Passe:757`). Le moteur traduit ligne par ligne et ne découpe pas ensuite les morceaux entre balises. La 1re ligne (en jaune) n'est traduite que grâce à deux entrées qui contiennent la balise `<font color="#FFE27A">...</font>`. Si la couleur change dans le code, cette ligne reste en anglais.
   - `Inventaire:522` « HOW TO GET: ... » est traduit morceau par morceau. Il ne faut PAS ajouter de modèle qui commence par {1} et finit comme une phrase « où l'avoir » (« {1} or the Skin Shop »...) : il avalerait le label entier, balises comprises.

8. **Modèles qui commencent par {1}** (« {1} KNIFE », « {1} SHERIFF », « {1}  (OWNED) », « {1}  -  ODDS », « {1} unboxed {2}! ») : ils attrapent tout texte qui finit de la même façon. J'ai vérifié qu'aucun autre texte actuel ne finit ainsi (aucun nom de skin ne finit par KNIFE ou SHERIFF). À revoir si un skin s'appelle un jour « ... Knife ».

9. **Nouvelles entrées courtes** (« YOU », « OK », « NEXT », « TODAY », « FREE », « OPEN », « BUY », « CLOSE », « NORMAL », « DRAW », « Someone », « start »...) : même risque de collision avec un pseudo ou un nom que dans le point 3.3, avec la même parade.

10. **Textes que le moteur ne voit pas** (en plus de l'invite ProximityPrompt et du `Kick`, déjà notés plus haut) : les fenêtres d'achat Roblox (`Etat.lua:151-153`, `PromptProductPurchase` / `PromptGamePassPurchase`) affichent le nom du produit enregistré sur Roblox. Il se traduit dans le Creator Dashboard, pas dans notre dictionnaire.

11. **Labels qui changent très souvent.** Les RP qui défilent (`Classe:682`, à chaque image), « +N COINS » d'un doublon (`Ouverture:786`, à chaque image), les comptes à rebours (`Connexion:465`, `Caisses:94-96`, chaque seconde) et le chrono de la file (`Classe:148`, toutes les 0,5 s) : chaque changement repasse par le moteur, qui parcourt ~600 entrées. C'est à surveiller sur téléphone. Parade possible : ClientTraduction garde en cache le dernier texte source → traduction de chaque label.
