# COMPTE RENDU — « kill fantôme » (2026-12-19)

Clip du user : `C:\Medal\Clips\Roblox\MedalTVRoblox20261219015353437.mp4`. Il dure 30,12 s, en 1280×720 à environ 58 images/s.
La piste audio 1 est « RobloxPlayerBeta » : c'est le vrai jeu en ligne, pas Studio.
Images et sons extraits : `C:\Users\User\Documents\SixShots_fichiers_prives\fin_de_partie_v2\kill_fantome\` (hors dépôt).

## 1. En bref

- **Ce qui s'est passé** : à 19,23 s, en l'air après un saut de baril, le user tire de loin (environ 100 studs) sur le bot
  **xAriax60**. Le tir est **au bord extrême de la silhouette**, côté droit, contre l'angle d'une cabane.
  - Son écran annonce un kill : croix de kill rouge, « 100 », son de kill, ligne « Éliminé xAriax60 x14 ».
  - Le serveur, lui, **refuse le tir** : 0 dégât, pas de finisher, pas de +1, et le bot repart avec toute sa vie.
- **Cause** : depuis le 2026-12-18, le client joue le kill au coup quand `S.killProbable` est vrai. Mais ce test regarde
  seulement la **vie** de la cible, jamais **si le tir sera accepté** par `verifierTir`.
  - Le client accepte les coups au bord grâce à ses marges : passe 2, marges des membres, enveloppes, et un test de
    visibilité « point d'entrée OU centre ».
  - Le serveur, lui, demande que le point de la VRAIE pièce le plus proche de la ligne de tir soit visible, dans SA pose.
  - Classement : **(a)**. Le client prédit un kill que le serveur refuse selon ses règles. Ce refus vient d'un désaccord
    entre client et serveur sur un tir au bord, désaccord qui existait déjà avant le 18 (on voyait alors un « touché
    sans dégâts »). La prédiction en a fait un « kill fantôme ».
  - Ce n'est ni le lag (aller-retour d'environ 50 ms), ni le bouclier, ni une cible déjà morte.
- **Correctif** (PATCH.md) :
  1. Le kill ne part d'avance que si le coup est **SÛR** : `S.coupSur` refait côté client les contrôles du serveur.
     Sinon le touché reste instantané et le kill arrive avec la réponse du serveur.
  2. Le serveur **répond tout de suite « refusé »** à un tir ou un coup de couteau refusé.
  3. Le client **défait aussitôt** un kill joué d'avance : il coupe le son et retire la ligne « Eliminated ».

## 2. Ce qui se passe vraiment dans le clip

> Le user situe le moment « 3 à 5 s avant la fin ». En réalité le kill fantôme est à **19,23 s**, soit environ **10,9 s avant
> la fin**. J'ai vérifié les 6 dernières secondes image par image : elles ne contiennent que de vrais kills (23,93 s,
> 24,93 s, 28,98 s), chacun avec son finisher, son +1 et sa ligne au fil des kills.

Contexte : map de plage (SANDBAR), chrono à 1:10. Le joueur est feino_placard, avec le Sheriff HOLLYQUILL et 65 kills
(1er). Toutes les victimes sont des bots.

| Instant (s) | Image (dossier privé) | Ce qu'on voit / entend |
|---|---|---|
| ~18,2 | `images_18_23/g_0013` et suivantes, `planches/chute_*` | Coup de couteau sur un baril : il explose, le user est **propulsé très haut** (saut de baril). |
| 18,5–18,75 | `g_0030`… | Il ressort le Sheriff en l'air. Munitions **3/6** (`zoom/munitions_18_6.jpg`). |
| 19,02–19,22 | `g_0061`–`g_0073`, `zoom/viseur_19_17.jpg` | Il retombe vite. xAriax60 est à **environ 100 studs** (bot d'environ 25 px de haut en 720p, FOV 80). Le bot est debout devant la façade rayée d'une cabane, **son côté droit contre l'angle d'une cabane corail/rouge**. Contour **rouge**, donc pas protégé (le bouclier donne un contour bleu). Barre de vie **pleine**. Le viseur est **environ 12 à 15 px à droite (et un peu au-dessus)** du centre du bot, soit environ 1,5°, donc à peu près **2,5 studs du centre** : au bord du bras droit, marges comprises. |
| **19,233** | `g_0074`, `zoom/tir_19_12.jpg` | **Tir** : munitions 3 -> 2. **Croix de KILL rouge** au viseur, chiffre « **100** » (corps ou membre). |
| 19,28 (audio) | `all_audio.wav` | **Son de kill** : attaque forte (environ -14 dB) et queue d'environ 1 s. Même signature que les vrais kills à 23,98, 24,99 et 29,00 s. Un tir normal fait environ -19 dB et reste court. (L'audio du clip a environ 50 ms de retard sur l'image.) |
| ~19,25 | `zoom/ligne_elimine.jpg` | Ligne « **Éliminé xAriax60** » avec la flamme **x14** en bas au milieu : c'est `S.predireElimination`. |
| 19,55–20,5 | `g_0091`–`g_0146`, `zoom/z_19.*` | xAriax60 **court toujours, vie pleine**. Pas de finisher, rien au fil des kills en haut à droite, compteur toujours à **65**. |
| ~20,25 -> 20,45 | `g_0131`–`g_0143` | La ligne « Éliminé » s'efface au bout de **1 s**. C'est la minuterie « pas de confirmation » : max(1, 3 × ping + 0,5), donc ping < environ 170 ms. **Aucun « tué » n'est revenu du serveur.** |
| 20,70 et 21,18 | `zoom/tirs_20_6.jpg` | Deux tirs de près sur xAriax60 : **ratés** (pas de croix). Munitions 2 -> 1 -> **0**. |
| **21,233** | `zoom/recharge_21_1.jpg` | « **RECHARGEMENT** » s'affiche **50 ms** après le 0 (voir § 3). |
| 23,93 | `images/f_0086`… | Vrai kill sur xAriax60 (corps, 100) avec finisher. |
| 24,93 | `f_0144`… | Headshot 667 sur Theo14 : finisher, ligne au fil des kills, 66 -> 67. Badge de série **x15** : la série a bien été corrigée après le faux kill (x13 -> x14 faux -> retour à x13 -> x14 -> x15). |
| 26,9–27,2 | `planches/p_*` | Couteau puis saut sur un baril, retour au gun. Pas de kill. |
| 28,43 / 28,98 | `f_0348` / `f_0380` | Un tir raté sur frog_452, puis headshot qui tue frog_452 avec finisher (67 -> 68). |

## 3. La cause dans le code

### Ce qui est prouvé par le clip

1. **Le serveur a reçu ce tir et l'a COMPTÉ.**
   - Côté client, les munitions passent 3 -> 2 -> 1 -> 0 (tirs à 19,23, 20,70 et 21,18). « RECHARGEMENT » s'affiche
     50 ms après le 0.
   - Or « RECHARGEMENT » ne vient que de l'attribut serveur `Recharge` (ArenaJeu, gestion des attributs Balles/Recharge),
     posé par `lancerRecharge` quand `e.balles <= 0` (ArenaServer, fin de `R.Tir`).
   - Le serveur a donc décompté **3** tirs, dont celui de 19,23 s. Ce tir a passé les retours silencieux de `R.Tir` :
     départ du tir à moins de 24 studs de la tête, balles, cadence.
   - Au passage, ça donne un aller-retour d'environ **50 ms** : le lag n'y est pour rien.
2. **Le serveur n'a infligé AUCUN dégât** : barre de vie pleine juste après, pas de finisher, pas de +1, rien au fil des kills.
3. **Le serveur n'a pas répondu « tué »** : la ligne « Éliminé » part à la fin de sa minuterie (1 s).
4. **Raisons exclues** :
   - cible protégée : contour rouge, pas de bouclier ;
   - cible déjà morte : aucune mort de xAriax60 au fil des kills de 12 à 20 s ;
   - cible invincible : c'est un bot ;
   - fin du chrono : il reste 1:10.
   Donc `infliger` n'a pas dit non : le tir a été refusé dans **`verifierTir`**. Le serveur l'écrit dans sa sortie :
   `[Tir] refusé pour feino_placard -> <raison> (ping N ms)`.

### Pourquoi le client a cru tuer

Dans `ArenaJeu.client.lua`, `afficherToucheLocal` calcule :

```lua
local tue = S.killProbable(touche.modele, S.degatsArme(touche.zone, "Sheriff"))
```

`S.killProbable` vérifie seulement ceci :
- la cible est vivante ;
- elle n'a pas de ForceField `ArenaProtection` ;
- elle n'est pas `Invincible` ;
- on n'est pas à la fin du chrono ;
- PV − dégâts <= 0.

Sur une cible à 100 PV, **tout** touché au corps (100) ou à la tête (667) passe donc pour « sûr ».
**Rien ne vérifie que le TOUCHÉ lui-même sera accepté par `verifierTir`.** Le compte rendu du 18 rangeait le
« tir refusé » parmi les cas rares. Les tirs au bord, de loin, ne le sont pas.

Le touché est décidé par `testerTir`, qui est volontairement large :
- tête +0,34 stud ;
- enveloppes torse 3,15 × 2,55 et bassin 2,45 × 1,65 ;
- membres +0,28 ;
- **passe 2** +0,22 si la passe 1 rate ;
- une boîte touchée compte si **le point d'entrée OU** le centre projeté de la vraie pièce est visible.

Le serveur (`verifierTir`) gonfle la pièce de 3,2 studs, ce qui couvre le lag. En revanche il exige :
- que **le point de la VRAIE pièce le plus proche de la ligne (centre projeté)** soit visible depuis l'œil, dans
  **sa** pose (historique à 30 Hz) ;
- et que la pièce ne soit pas « enfoncée dans un mur » avec le cœur du perso caché.

Sur SANDBAR, les rayons ne touchent pas les murs qu'on voit. Ils touchent **255 boîtes invisibles « Collisions »**. Les
55 meshes visibles sont en `CanQuery = false` (vérifié dans Studio en lecture seule). Ces boîtes ne suivent pas les
murs au millimètre.

### Raisons possibles du refus, de la plus probable à la moins probable

1. **« cible derrière un mur : …ArenaCartes…Col_… »**. Le coup est au bord droit, sur le bras collé à l'angle de la
   cabane. Pour le client, le point d'entrée était visible. Pour le serveur, le point de la vraie pièce le plus proche
   de la ligne de tir est caché par la boîte de collision de l'angle. C'est exactement l'écart entre `visible()`
   (client) et la règle du serveur.
2. **« pièce enfoncée dans un mur, perso caché derrière »** : un bras R15 qui rentre dans la boîte de la cabane.
   Peu probable, car le cœur du bot était visible.
3. **« ligne de tir à X studs … ; 2e chance refusée »** : écart de plus de 3,2 studs entre la pose vue par le client et
   l'historique du serveur, sur toute la fenêtre de -0,55 à +0,35 s. Très peu probable avec 50 ms d'aller-retour.
4. **« mur : … »** : le dernier rayon le long de la ligne. Le client teste la même ligne, donc peu probable.
5. **« cible invalide »** : pièce inconnue du serveur. Je n'ai trouvé aucune pièce créée côté client dans les bots.

**Pour trancher**, il faut la ligne `[Tir] refusé pour …` de la sortie du serveur. Celle du serveur du clip est perdue,
puisque le serveur est fermé. En jeu publié, c'est la console F9, onglet **Server**, juste après un kill fantôme
(propriétaire ou admin). Dans Studio, c'est la fenêtre Sortie (voir § 5).

Quelle que soit la raison, **le correctif ci-dessous couvre les 5 cas**. Les cas 1, 2 et 4 sont repérés à l'avance par
le client. Les cas 3 et 5 sont défaits dès la réponse du serveur, sauf le cas 5 où la pièce n'existe pas côté serveur :
pas de réponse possible, on retombe sur l'ancienne minuterie.

### Verdict (a), (b) ou (c)

**(a) en premier** : le client annonce un kill que le serveur refuse selon ses règles. Le tir était à la limite de la
silhouette, à environ 100 studs, contre un mur.

Il y a aussi une part de **(b) qui existait déjà** : client et serveur ne jugent pas un tir au bord de la même façon. Le
client montre « touché » là où le serveur dit non. Avant le 18, ce même tir aurait donné une croix blanche, « 100 » et le
son de touché, sans dégâts. Depuis le 18, il donne en plus le son et la ligne de kill.

Ce n'est **pas** un problème de compensation de latence.

## 4. Le correctif (PATCH.md : 8 changements client, 9 serveur)

Règles respectées :
- kills toujours instantanés quand ils sont sûrs ;
- aucun changement de gameplay : touché, dégâts, portée, couteau, finishers et `verifierTir` restent identiques ;
- aucun nouveau texte affiché ;
- aucun nouveau `local` au niveau du fichier.

1. **Client, `S.coupSur(touche)`**. Le kill part d'avance seulement si toutes ces conditions sont réunies :
   - le touché vient de la **passe 1** (pas de tolérance de bord) ;
   - la cible n'est **pas en glissade** : `PosesPersos` la dessine couchée chez nous, alors qu'elle est debout pour le
     serveur ;
   - le tireur **ne file pas** : vitesse × (ping + 0,1) + écart tête/caméra <= 18 studs. Au-delà, le serveur peut jeter
     le tir sans rien dire (règle des 24 studs) ;
   - la ligne de tir traverse la **VRAIE silhouette**, sans marge ni enveloppe, avant tout mur ;
   - le contrôle de visibilité du serveur, refait côté client à l'identique : point de la vraie pièce testée le plus
     proche de la ligne, avec le même seuil ;
   - le contrôle « pièce enfoncée dans un mur + cœur caché », refait côté client à l'identique.

   Si une condition manque, **le tir reste instantané** : croix, son de touché, chiffre. Le kill arrive avec `RE.Touche`
   un aller-retour plus tard (50 à 200 ms), par le chemin qui existait avant le 18. Si le serveur refuse, il n'y a pas
   de kill, juste la croix.
2. **Serveur, réponse « refusé »** : `RE.Touche(false, false, 0, nil, arme, modèle visé, heure du coup)`.
   - Pour le Sheriff : tous les retours de `R.Tir` après la vérification de la manche, un refus de `verifierTir` ou
     `infliger` qui renvoie faux (protection, cible morte, invincible, chrono fini).
   - Pour le couteau : le contrôle de `R.CouteauTouche`, inchangé, est rangé dans une fonction ; tout « return » vaut
     refus.
   - Rien n'est envoyé pour un tir dans le vide. Le message ne part qu'au tireur.
3. **Client, défaire tout de suite** : `RE.Touche` avec 0 dégât appelle `S.refuserKill`. L'heure du coup permet de ne
   pas défaire un kill plus récent par erreur. `S.annulerKill` fait alors trois choses :
   - remet la série ;
   - coupe la **queue du son de kill** en 0,08 s (les sons lancés au coup sont relevés par `S.sonsLances`) ;
   - **retire la ligne « Eliminated »**.

   `S.annulerKill` sert aussi au cas « touché, pas tué » qui existait déjà.

**Pour le son**, voici ce qui est possible :
- avec 1, le kill n'est plus annoncé sur les coups douteux : c'est ce qui supprime vraiment le son orphelin ;
- avec 2 et 3, si le serveur refuse quand même un coup « sûr » (cible tuée par un autre au même instant, pose très
  différente), on entend seulement le **début** du son (1 aller-retour, environ 50 à 200 ms) puis il s'éteint, et la
  ligne disparaît.

Un son déjà joué ne peut pas être « dé-entendu ». Le seul moyen d'éviter ce début de son serait d'attendre le serveur,
ce qui va contre la règle des kills instantanés.

**Ce que le user verra** :
- Les kills normaux sont identiques à aujourd'hui (son, croix rouge, ligne au coup).
- Les kills douteux arrivent 50 à 200 ms après la croix : tir au bord de la silhouette, contre un mur, sur une cible qui
  glisse, ou en plein saut de baril.
- Les tirs que le serveur refuse ne montrent plus de kill.

**Ce qui reste (hors de ce patch, décision du user)** : un tir au bord peut toujours afficher une croix de **touché**
sans dégâts, comme avant le 18. Pour l'éviter, il faudrait toucher au gameplay. Deux pistes :
- élargir la visibilité côté serveur (accepter aussi le point d'entrée, comme le client) ;
- ou serrer les marges du client.

## 5. Reproduire et vérifier dans Studio

**Réseau simulé** (utile pour bien entendre les écarts) : ouvrir la barre du Device Simulator, puis le menu **Network**,
puis **Bad Connection (3G)**. Ce réglage donne :
- entrée : 150 ms ± 70 ;
- sortie : 180 ms ± 90 ;
- environ 330 ms d'aller-retour.

On peut aussi le faire dans la barre de commande :

```lua
settings().Network.InboundNetworkMinDelayMs = 150
settings().Network.OutboundNetworkMinDelayMs = 180
```

Ce réglage reste actif tant qu'on ne le change pas : **le remettre à 0 (« Current Device ») après**.

Pendant tous les tests, garder la fenêtre **Sortie** ouverte, vue **Serveur**. Chaque `[Tir] refusé pour …` donne la
raison du refus.

**T1 — non-régression, kill instantané.** Lancer Play, une partie avec bots (choix de map avec F2), sans réseau simulé.
Tirer au centre du corps ou de la tête d'un bot à 20–60 studs.
- Avant et après : croix rouge, son de kill et ligne « Eliminated » **au coup**, puis finisher et +1.
- Rien ne doit changer.

**T2 — annulation, test sûr à 100 %.** C'est le même mécanisme que le kill fantôme, mais forcé.
1. Lancer Play en 3G. Ouvrir le panneau admin (**F2**), rubrique **OUTILS DE TEST**, cliquer **MANNEQUIN PROTÉGÉ**. Le
   mannequin est invulnérable pour le serveur.
2. Dans la vue **Client**, barre de commande, enlever son bouclier **chez le client seulement** :
   ```lua
   for _, m in ipairs(workspace.ArenaBots:GetChildren()) do
       local ff = m:FindFirstChild("ArenaProtection")
       if ff then ff:Destroy() end
   end
   ```
   Le contour passe au rouge : le client croit le mannequin touchable.
3. Lui tirer dans le corps.
   - **Avant** : croix de kill rouge et **son de kill entier** (environ 1 s), mannequin intact. C'est le kill fantôme.
   - **Après** : croix de kill rouge, le son de kill démarre puis **s'éteint environ 0,3 s plus tard** (dès la réponse
     du serveur), mannequin intact.
   - Le kill suivant sur un vrai bot doit avoir le bon son de série, ni monté ni descendu d'un cran.
   - La sortie serveur reste muette, car ce refus vient d'`infliger`.
   - Le mannequin n'a pas de ligne « Eliminated », c'est voulu. On voit la ligne disparaître tout de suite sur T3 et T4.
4. Pour finir : panneau admin, **RETIRER LES MANNEQUINS**.

**T3 — tireur qui file.** En 3G, faire un saut de baril (couteau sur un baril proche) et tirer sur un bot pendant le vol.
- **Avant** : un kill fantôme est possible (son, croix rouge et ligne pendant environ 1,5 s, alors que le bot est
  vivant), dès que le serveur jette le tir sans rien écrire (règle des 24 studs).
- **Après** : croix de **touché** seulement pendant le vol rapide, sans son ni ligne de kill. Si le serveur accepte le
  tir, le kill arrive un aller-retour plus tard.

**T4 — le cas du clip.** Sur **SANDBAR**, se placer à 80–100 studs des cabanes (de préférence en hauteur). Viser des bots
qui longent les murs, **juste au bord** de leur silhouette, côté mur.
- Chaque `[Tir] refusé pour … -> cible derrière un mur : …` dans la sortie correspond à un tir au bord refusé.
- **Avant** : une partie de ces tirs jouent le son et la ligne « Eliminated ».
- **Après** : aucun tir refusé ne joue de kill. Les kills qui comptent arrivent soit au coup, soit un aller-retour plus
  tard.

**T5 — cible qui glisse.** Tuer un bot pendant sa glissade : le kill arrive environ un aller-retour après la croix au lieu
d'arriver au coup. C'est voulu, la cible y est dessinée couchée chez nous seulement.

**En jeu publié**, après la mise en ligne : en cas de nouveau kill fantôme, ouvrir tout de suite **F9 → Developer Console
→ Server** et chercher `[Tir] refusé`.

Vérifications déjà faites par moi, sans rien écrire dans Studio ni dans `src/` :
- les 17 ancres sont présentes une seule fois dans la copie de travail (script Python) **et** dans les sources de Studio ;
- les deux scripts patchés **compilent** : `loadstring` sur une copie en mémoire des sources de Studio, avec une somme de
  contrôle qui prouve que c'est bien le texte de PATCH.md.

## 6. Risques et points ouverts

- Il y aura un peu moins de kills « au coup » : bords de silhouette, entre les jambes, cibles qui glissent, tireur en
  plein saut de baril (vitesse au-delà d'environ 120 studs/s à 50 ms de ping, ou 50 studs/s à 250 ms). Dans ces cas, le
  kill arrive un aller-retour plus tard. C'est le prix d'un kill annoncé qui est un vrai kill.
- Un tir peut viser une pièce qui n'existe pas sur le serveur (`partie` = nil). Le serveur ne peut alors pas répondre et
  on retombe sur l'ancienne minuterie de 1 s. Je n'ai trouvé aucun cas de ce genre dans le jeu.
- Les sons de kill de skins lancés **en différé**, ou ailleurs que dans SoundService, ne seraient pas coupés. Aujourd'hui,
  tous sont posés dans SoundService au moment même (jouerSon, AnimsSkins et modules des skins vérifiés).
- Le couteau n'a pas de « coup sûr » : sa prédiction reste celle du 18. Seuls la réponse « refusé » et l'annulation propre
  ont été ajoutées.
- Un tricheur qui inonde le serveur de faux tirs recevrait autant de réponses « refusé » : elles ne vont qu'à lui et ne
  font rien d'autre.
- Les sources de Studio diffèrent un peu du dépôt (travail en cours). Les ancres valent pour les deux au 2026-12-19.

## Fichiers

- `docs/fin_de_partie_v2/kill_fantome/PATCH.md` : le correctif (ancres exactes).
- `docs/fin_de_partie_v2/kill_fantome/JOURNAL.md` : les étapes.
- Preuves (hors dépôt) dans `C:\Users\User\Documents\SixShots_fichiers_prives\fin_de_partie_v2\kill_fantome\` :
  - `zoom/viseur_19_17.jpg` : viseur, bot et angle de la cabane ;
  - `zoom/ligne_elimine.jpg`, `zoom/munitions_18_6.jpg`, `zoom/recharge_21_1.jpg` ;
  - `images_18_23/` : toutes les images de 18,0 à 22,6 s ;
  - `all_audio.wav` ;
  - `outils/verifier_patch.py` et `outils/verif_studio.luau` : vérification des ancres et de la compilation.
