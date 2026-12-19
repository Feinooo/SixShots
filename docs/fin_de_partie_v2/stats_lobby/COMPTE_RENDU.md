# COMPTE RENDU — chantier « stats_lobby » (FIN DE PARTIE v2)

Demande du user : « lorsque je suis au lobby et que le match se termine fais une meilleure présentation des stats,
une meilleure interface, je te fais confiance ».

## 1. Ce qu'on voit aujourd'hui (constat)

- **Joueur resté au lobby pendant le match** : rien de prévu pour lui. `RE.Fin` (ArenaServer `finirMatch`, envoyé à
  TOUS les joueurs) arrive dans ArenaJeu (`RE.Fin.OnClientEvent`) : le joueur n'est pas dans la cinématique, donc après
  ~1,5 s d'attente il reçoit **l'ancien écran de fin du match** (`UI.fin`, ScreenGui ArenaHUD, cadre 540×488 au
  centre) : « MATCH OVER », « WINNER: X - n KILLS - map », le top **5** seulement (#, pseudo, kills / morts, KD),
  « MATCH COMPLETE », la barre de NIVEAU, « NEXT VOTE IN 10s ». Pas de portraits, pas de podium, pas de durée, pas de
  meilleure série, et il reste 10 s au milieu de l'écran du lobby (il chevauche le vote des maps qui revient).
- **Joueur revenu du match** : il a vu la cinématique (check des 2 premiers + cartes de stats d'Ecran.lua) ; au lobby,
  **aucun récapitulatif** ensuite.
- Données disponibles côté client : `R.Fin` (gagnant, top 5 `{n,k,m,u}`, rang, pièces, XP, niveau, suite de victoires,
  map, égalité) + l'attribut `ReplicatedStorage.Scores` (TOUS les combattants `{n,k,m,u,s}` dans l'ordre du classement
  final). Manquait : la **meilleure série du match** (calculée côté serveur dans `sk.meilleure`, jamais publiée) et la
  **durée** (déduite côté client du chrono `Fin` et de `Config.dureeMatch`). Pas de précision / tirs à la tête suivis
  par le serveur : je ne les ai pas inventés.

## 2. Ce qui est livré (dans `docs/fin_de_partie_v2/stats_lobby/`)

| Fichier | Rôle |
|---|---|
| `ResultatsMatch.lua` | NOUVEAU ModuleScript client. À installer : `src/StarterPlayerScripts/ClientLobby/ResultatsMatch.lua` = Studio **StarterPlayer.StarterPlayerScripts.ClientLobby > ResultatsMatch** (ModuleScript). Crée son propre ScreenGui `ResultatsMatch` (DisplayOrder 8). |
| `PATCH.md` | 3 petits patchs à ancres exactes uniques : **C1** ClientLobby (ORDRE), **J1** ArenaJeu (l'ancien écran se tait au lobby), **S1** ArenaServer (`b` = meilleure série dans `Scores`). |
| `TEXTES.md` | 3 nouveaux textes anglais (+ FR proposé) : `MATCH RESULTS`, `BEST K/D`, `Play the next match to earn rewards!` ; le reste réutilise des clés déjà traduites. |
| `JOURNAL.md` | suivi du chantier. |

Aucun fichier en cours chez le pilote n'est touché (Cinematique*, Effets, Glisse, PartieAuto).

## 3. Le panneau « MATCH RESULTS »

Panneau sombre arrondi du lobby (880×420 unités, même UIScale que les menus), liseré clair, légère lueur dorée en haut.
- **En-tête** : trait doré + « MATCH RESULTS » (gros texte à contour), pilule « GRIDLOCK • 3:07 » (map + durée jouée),
  étiquette « TIE-BREAK: ... » si l'égalité a été tranchée ou « NO WINNER » (0 kill), croix rouge ronde (bouton 3D).
- **Podium (gauche)** : marches or / argent / bronze en dégradé (2e - 1er - 3e, gros chiffre), et sur chaque marche
  une carte : **buste 3D** (le même rendu que les portraits du classement du match : copie au repos, caméra de face),
  pseudo, gros nombre de kills qui défile + « KILLS ». Le 1er : la couronne du classement qui tombe sur sa carte, des
  rayons dorés qui tournent lentement, un halo qui respire, quelques étincelles. Toi sur le podium : « YOU » bleu.
- **Classement complet (droite)** : #, mini-portrait, pseudo, KILLS, DEATHS, K/D (cyan), STREAK (« x4 » orange =
  meilleure série du match). Liseré de couleur pour les 3 premiers ; **ta ligne en bleu** (comme ta tuile en match)
  avec « YOU » et un liseré qui pulse. Jusqu'à 8 lignes sans défilement ; au-delà la liste défile (et va jusqu'à toi).
- **Bas** : encarts « BEST STREAK » (pseudo + x6) et « BEST K/D » (pseudo + 3.50) ; à droite TON résultat si tu as
  joué : « You finished #2 » (couleur de ta place) + pièce « +35 COINS » « +120 XP » qui défilent (+ « 2X » le jour
  du bonus) ; sinon « Play the next match to earn rewards! ». Fine barre dorée de temps tout en bas.
- **Entrée** : le panneau monte et grossit (Back), le titre glisse, les marches poussent (3e, 2e, 1er), les cartes
  sautent l'une après l'autre (sons maison du lobby Texte_Pop / Recap_Carte, déjà en ligne), la couronne tombe, les
  lignes glissent de la droite en cascade, puis les encarts et les gains. Sortie : petit rétrécissement + « Fermer ».

## 4. Qui voit quoi, quand

- **Resté au lobby** à la fin : le panneau s'ouvre tout seul (son « Ouvrir »), se **ferme tout seul après 16 s** (la
  barre dorée se vide ; en pause tant que la souris est dessus) ou par la croix. S'il était occupé (un menu du lobby,
  une caisse, la vitrine, une confirmation d'achat, le choix du 1er Sheriff, les réglages) : il s'ouvre dès qu'il a
  fini (25 s au plus après la fin).
- **Revenu du match** (cinématique vue) : rien ne s'ouvre ; une **pilule « MATCH RESULTS »** (icône podium + ta place
  « #2 » en or / argent / bronze) apparaît à droite de l'écran (en face du panneau BATTLE PASS) et rouvre le panneau.
  La pilule reste pour tout le monde jusqu'au départ du match suivant (alors tout s'efface).
- **Ne bloque rien** : pas de voile, aucune touche prise, aucun cadre « Active » (on marche, on glisse, la caméra
  tourne). ScreenGui SOUS le vote des maps (10), le compte à rebours (27) et le panneau admin. Sur PC il est placé
  entre le vote (haut) et la pastille / PLAY / la rangée des menus (bas) : rien n'est caché. Un menu du lobby qui
  s'ouvre le range dans la pilule ; sur petit écran, si le vote arrive dessus pendant qu'il est ouvert tout seul, il
  se range aussi (rouvert à la main, il reste : le vote passe devant). Entrer dans le match le ferme.
- **Téléphone** : boutons plus gros (croix 48), panneau au centre (entre le haut et la rangée des menus), réduit si
  l'écran est trop étroit ; pas d'effet de survol au doigt.
- Sons des boutons : la pilule et la croix sont branchées sur SonsBoutons (survol / clic), la croix ne double pas le
  son « Fermer ».

## 5. Données et portraits

- Classement complet = attribut `Scores` (vérifié contre le top envoyé avec la fin ; s'il ne colle pas, le top 5 de
  `R.Fin`). Meilleure série = champ `b` (patch S1) ; **sans S1 : colonne STREAK et BEST STREAK cachées**, rien ne casse.
- Durée = fin du match − (chrono `Fin` − `Config.dureeMatch`) ; un « FINIR LE MATCH » admin donne la durée réelle.
  Inconnue (module installé en plein match) : la pilule n'affiche que la map.
- Bustes : bots = copiés **à l'avance** sur les bots du lobby (ce sont les mêmes que ceux du match ; refaits à chaque
  retour), sinon les acteurs de la cinématique (2 premiers), sinon le bot du match s'il est chargé, sinon silhouette
  grise remplacée en fondu dès que le bot revient au lobby. Joueurs : leur perso s'ils sont au lobby, sinon l'acteur
  de la cinématique (2 premiers), sinon leur photo Roblox (`rbxthumb` AvatarHeadShot). Cache de 40 bustes.
- Pseudos, map, chiffres marqués `SansTraduction` ; les textes anglais passent par ClientTraduction.

## 6. Installation (ordre)

1. Créer le ModuleScript **ResultatsMatch** sous **StarterPlayer.StarterPlayerScripts.ClientLobby** avec le contenu de
   `ResultatsMatch.lua` (dépôt : `src/StarterPlayerScripts/ClientLobby/ResultatsMatch.lua`).
2. PATCH **C1** (ClientLobby : `"ResultatsMatch"` dans ORDRE).
3. PATCH **J1** (ArenaJeu / ClientJeu : l'ancien écran se tait pour le joueur du lobby).
4. PATCH **S1** (ArenaServer / Script : `b = s.meilleure or 0` dans `publierScores`).
5. Ajouter les 3 textes de TEXTES.md aux 15 dictionnaires.

## 7. Test Play précis

Prérequis : Studio Play solo (les bots remplissent), panneau admin F2 disponible.

**A. Resté au lobby (cas principal)**
1. Play. Au lobby, le compte à rebours du vote démarre. **Ne vote pour aucune map et n'appuie pas sur PLAY NOW**
   (règle du 2026-12-19 `PartieAuto.REGLAGES.VOTE_POUR_PARTIR = true` : seuls les votants partent). Pour ne pas
   attendre 45 s : **F2 > onglet MATCH > LANCER MAINTENANT** (départ 2 s après ; toi, tu restes au lobby).
   - Si ta version de PartieAuto n'a pas encore cette règle : rejoins le match puis **Échap > LEAVE MATCH** (ou meurs >
     BACK TO LOBBY) : tu es au lobby avec un score (tu verras aussi ta ligne et tes gains).
2. Vérifier `EnArene` faux (tu marches au lobby). Laisser les bots jouer ~30-60 s (des kills et des séries).
3. **F2 > MATCH > FINIR LE MATCH > confirmer**, puis refermer F2 (le panneau admin passe devant tout).
4. Attendu : **plus d'ancien écran de fin** ; le panneau MATCH RESULTS arrive (animation, sons), podium avec bustes des
   bots, classement complet, map + durée (~0:30-1:00), BEST STREAK / BEST K/D, « Play the next match to earn
   rewards! » (ou ta place + gains si tu as joué). Barre dorée qui se vide en 16 s (souris dessus = pause) puis
   fermeture ; la pilule « MATCH RESULTS » apparaît à droite ; clic = réouverture (sans minuteur) ; croix = fermeture.
5. Pendant qu'il est ouvert : marcher, glisser, tourner la caméra (rien de bloqué) ; ouvrir INVENTORY : il se range
   dans la pilule. Quand le vote suivant revient : sur PC il est au-dessus du panneau, sans chevauchement.
6. Au départ du match suivant (Etat « Match ») : la pilule disparaît.

**B. Occupé à la fin** : refaire A mais ouvrir un menu (ex. CRATES) avant FINIR LE MATCH ; le fermer dans les 25 s :
le panneau s'ouvre à ce moment-là.

**C. Revenu du match** : voter pour une map (tu pars), jouer, F2 > FINIR LE MATCH : la cinématique se joue, retour
au lobby : rien ne s'ouvre, **pilule « MATCH RESULTS » avec ta place** à droite ; clic : le panneau (ta ligne bleue,
« You finished #N », +COINS / +XP).

**D. Téléphone** : Studio > Test > Device (un téléphone en paysage) : panneau centré, lisible, croix 48 ; le vote qui
revient le range dans la pilule.

Console attendue : aucun « [LOBBY] ResultatsMatch » ; `ReplicatedStorage:GetAttribute("Scores")` contient `"b":`.

## 8. Réglages (`M.REGLAGES` en tête du module)

`DUREE` 16 s (fermeture auto), `OUVERTURE_MAX` 25 s, `LARGEUR`/`HAUTEUR` 880×420, `HAUT_LIBRE` 236 / `BAS_LIBRE` 232
(bande libre sur PC entre le vote et PLAY), `LIGNES_MAX` 8, `CACHE_MAX` 40.

## 9. Points d'attention / limites

- Vérifié dans Studio (Edit, lecture seule, rien de parenté) : **tout le module compile** (`loadstring`), et la
  construction du panneau avec le VRAI Style.lua passe sur 3 cas (8 combattants avec toi 2e + gains + 2X ; 2 bots à
  0 kill sans série ni map ; 12 lignes qui défilent jusqu'à toi 11e + égalité) : 0 erreur, 0 avertissement.
  **Pas testé en Play** (pas le droit) : animations, placement réel, bustes 3D, ouverture / fermeture auto. Les erreurs
  du module sont attrapées et préfixées « [LOBBY] ResultatsMatch » dans la sortie.
- Sans J1, le joueur du lobby aurait les DEUX écrans : l'ancien (ArenaHUD, DisplayOrder 1) dépasserait autour du
  nouveau pendant 10 s. J1 est à installer avec le module.
- Bots arrivés en cours de match (jamais passés au lobby) : silhouette jusqu'à leur retour au lobby (~quelques s).
- Joueurs encore dans le match au moment de la fin, hors 2 premiers : photo Roblox (pas de buste 3D).
- La précision / les tirs à la tête ne sont pas suivis par le serveur : pas affichés (il faudrait un vrai chantier
  serveur, hors « plus petit ajout »).
