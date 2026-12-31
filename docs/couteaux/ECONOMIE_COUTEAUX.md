# COUTEAUX : économie, sécurité, dates et carte du code (agent Économie, 2026-12-31)

Rien n'a été modifié dans `src/`. Rien n'a été essayé dans Studio : tout ce qui suit vient de la **lecture du code** et du
**calcul**. Quand je suppose, c'est écrit « supposé ».

- Le code lu = la version publiée v821 (commit `116f9fd`) + les changements que le pilote est en train de faire (`Couteaux.lua`,
  `ArenaServer`, `AnimsSkins`, `ArenaJeu`, `Finishers`, `Vitrine`). Dans ces fichiers-là les numéros de ligne bougent encore :
  fie-toi au **nom de la fonction**. `LobbyCommun`, `Economie`, `Echanges`, `AdminLobby` et les autres écrans n'ont pas bougé.
- Abréviations : **C** = `src/ReplicatedStorage/LobbyCommun.lua`, **E** = `src/ServerScriptService/Economie.lua`,
  **AS** = `src/ServerScriptService/ArenaServer.server.lua`, **Et** = `src/StarterPlayerScripts/ClientLobby/Etat.lua`. Les autres
  écrans sont dans `src/StarterPlayerScripts/ClientLobby/`.
- Il n'y a **aucun objet de type « couteau » dans le catalogue aujourd'hui** : le code le prévoit partout, mais ce chemin n'a
  jamais servi en vrai. À tester comme du neuf.

## 0. L'essentiel

1. Les chances sont bonnes et simples : on ajoute chaque couteau à la liste de sa rareté, rien d'autre ne bouge (partie 1).
2. **Aujourd'hui, rien ne connaît de date par objet.** Un couteau écrit dans le catalogue et présent en 3D sort tout de suite des
   caisses. Il faut une « photo des sorties » côté serveur, changée en un seul endroit (partie 5).
3. **Une couleur de couteau à 10 R$ s'équipe sans le couteau** (E 293-299 ne vérifie pas la base) : LAST TRAIN à 10 R$.
4. **Revenir à la v821 efface les doublons des couteaux et la marque « lié »** (E 476 et 479). Un petit champ de secours suffit.
5. Les camouflages ont le même identifiant de base que le Sheriff « Service » : deux règles centrales évitent tous les mélanges.

---

## 1. Les chances, avant et après

**Script** : `docs/couteaux/calculs/calculs_couteaux.py` (lit les vraies tables de `LobbyCommun.lua`, refait `C.chances` ligne pour
ligne). **Sortie complète** : `docs/couteaux/calculs/resultats.txt`. À relancer après le code du pilote : si les couteaux sont dans
le catalogue, il contrôle ceux-là (bonne rareté, bonnes caisses), quels que soient leurs identifiants.

```
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I docs/couteaux/calculs/calculs_couteaux.py
```

### Où va chaque couteau

| Caisse | Ajouts | Pourquoi |
|---|---|---|
| STARTER | rien | elle n'a que des skins UNCOMMON ; elle peut donner une OUTLAW ou une BOUNTY, donc un couteau par ricochet |
| OUTLAW | BIG CATCH, QUICKDRAW | pas de MONARCH : la place LEGENDARY reste à Gaia |
| BOUNTY | les 4 | |
| LEGEND VAULT | LAST TRAIN, MONARCH, BIG CATCH | pas de RARE dans cette caisse |
| CHRISTMAS | LAST TRAIN, MONARCH, BIG CATCH | plus vendue après Noël, mais celles du passe et du stock s'ouvrent encore (C 390-391) |
| CHRISTMAS X2 | les 4 | pareil |
| FIRST SHOT | **rien** | que des Sheriffs |

### Les 4 couteaux (avant : 0 % partout), sans luck / avec luck x2

| | OUTLAW | BOUNTY | LEGEND VAULT | CHRISTMAS | CHRISTMAS X2 |
|---|---|---|---|---|---|
| QUICKDRAW (RARE) | 3,5556 / 3,5556 | 5,3333 / 3,5556 | - | - | 5,4556 / 3,8 |
| BIG CATCH (EPIC) | 1 / 1 | 3,6 / 3,6 | 6,2 / 2,4 | 6,28 / 2,56 | 3,6 / 3,6 |
| MONARCH (LEGENDARY) | - | 2,25 / 4,5 | 5 / 10 | 6 / 12 | 2,4 / 4,8 |
| LAST TRAIN (MYTHIC) | - | 0,4167 / 0,8333 | 1,6 / 3,2 | 1,1667 / 2,3333 | 0,4167 / 0,8333 |

La luck fait **baisser** le QUICKDRAW (BOUNTY) et le BIG CATCH (VAULT, CHRISTMAS) : la rareté la plus commune paie toujours. C'est
déjà le cas des Sheriffs.

### Tous les autres objets, avant -> après (chaque ligne = la chance de CHACUN)

| Caisse | Objets | Sans luck | Luck x2 |
|---|---|---|---|
| **STARTER** (inchangée) | BOUNTY CRATE | 0,5 | 1 |
| | OUTLAW CRATE | 3,5 | 3,5 |
| | 600 pièces ; 1 500 XP | 6 | 6 |
| | Glacier, Venom, Sakura, Cobalt, Viper, Nebula, Aegis ; 750 XP | 8 | 8 |
| | 100 pièces ; 300 XP | 10 | 9,75 |
| **OUTLAW** | Gaia ; BOUNTY CRATE | 1 -> 1 | 2 -> 2 |
| | les 9 Sheriffs EPIC | 1,1111 -> 1 | 1,1111 -> 1 |
| | les 8 Sheriffs RARE | 4 -> 3,5556 | 4 -> 3,5556 |
| | les 7 Sheriffs UNCOMMON | 8 -> 8 | 7,7143 -> 7,7143 |
| **BOUNTY** | Mosquito, Requiem, Dawnlotus, Reckoning ; LEGEND VAULT | 0,5 -> 0,4167 | 1 -> 0,8333 |
| | **RGX Cyber** | **4,5 -> 4,5** | 9 -> 9 |
| | Gaia, Water Gun, Cursed Treasure | 3 -> 2,25 | 6 -> 4,5 |
| | les 9 Sheriffs EPIC | 4 -> 3,6 | 4 -> 3,6 |
| | les 8 Sheriffs RARE | 6 -> 5,3333 | 4 -> 3,5556 |
| **LEGEND VAULT** | les 4 Sheriffs MYTHIC | 2 -> 1,6 | 4 -> 3,2 |
| | **RGX Cyber** | **10 -> 10** | 20 -> 20 |
| | Gaia, Water Gun, Cursed Treasure | 6,6667 -> 5 | 13,3333 -> 10 |
| | les 9 Sheriffs EPIC | 6,8889 -> 6,2 | 2,6667 -> 2,4 |
| **CHRISTMAS** | **HOLLYQUILL** | **0,2 -> 0,2** | 0,4 -> 0,4 |
| | les 4 Sheriffs MYTHIC ; LEGEND VAULT | 1,4 -> 1,1667 | 2,8 -> 2,3333 |
| | Gaia, Water Gun, Cursed Treasure ; BOUNTY CRATE | 7,5 -> 6 | 15 -> 12 |
| | les 9 Sheriffs EPIC | 6,9778 -> 6,28 | 2,8444 -> 2,56 |
| **CHRISTMAS X2** | **HOLLYQUILL** | **0,4 -> 0,4** | 0,8 -> 0,8 |
| | les 4 Sheriffs MYTHIC ; LEGEND VAULT | 0,5 -> 0,4167 | 1 -> 0,8333 |
| | Gaia, Water Gun, Cursed Treasure ; BOUNTY CRATE | 3 -> 2,4 | 6 -> 4,8 |
| | les 9 Sheriffs EPIC | 4 -> 3,6 | 4 -> 3,6 |
| | les 8 Sheriffs RARE | 6,1375 -> 5,4556 | 4,275 -> 3,8 |
| **FIRST SHOT** (inchangée) | les 9 Sheriffs EPIC | 11,1111 | 11,1111 |

(FIRST SHOT : chances d'un compte qui n'a aucun de ces 9 skins ; `sansDoublon` enlève ceux qu'il a déjà, E 1136-1143.)

### Part de chaque rareté : identique avant et après

| Caisse | luck | LIMITED | MYTHIC | LEGENDARY | EPIC | RARE | UNCOMMON | COMMON |
|---|---|---|---|---|---|---|---|---|
| STARTER | x1 / x2 | | | 0,5 / 1 | 3,5 / 3,5 | 12 / 12 | 64 / 64 | 20 / 19,5 |
| OUTLAW | x1 / x2 | | | 2 / 4 | 10 / 10 | 32 / 32 | 56 / 54 | |
| BOUNTY | x1 / x2 | | 2,5 / 5 | 13,5 / 27 | 36 / 36 | 48 / 32 | | |
| VAULT | x1 / x2 | | 8 / 16 | 30 / 60 | 62 / 24 | | | |
| CHRISTMAS | x1 / x2 | 0,2 / 0,4 | 7 / 14 | 30 / 60 | 62,8 / 25,6 | | | |
| CHRISTMAS X2 | x1 / x2 | 0,4 / 0,8 | 2,5 / 5 | 12 / 24 | 36 / 36 | 49,1 / 34,2 | | |
| FIRST SHOT | x1 / x2 | | | | 100 / 100 | | | |

### Contrôles faits par le script (tous bons)

- 672 cas : les 7 caisses x les 16 mélanges de dates possibles (0 à 4 couteaux sortis) x luck 1 / 1,5 / 2 x HOLLYQUILL épuisé ou non.
  Toujours 100 %, jamais de part négative, la part de chaque rareté ne bouge pas, RGX et HOLLYQUILL gardent leur chance, un couteau
  pas sorti a 0 %, un MYTHIC reste plus rare qu'un LEGENDARY.
- 28 millions d'ouvertures simulées : pire écart 2,77 écarts-types (normal : moins de 4,5).
- Essai du script lui-même : sur une copie du catalogue avec les couteaux écrits, il trouve les mêmes chances ; sur une copie avec
  BIG CATCH glissé dans `EPIQUES`, il crie bien (FIRST SHOT touchée).
- **Conséquence utile : traiter un couteau pas encore sorti comme « indisponible » redonne EXACTEMENT les chances d'aujourd'hui.**
  Pas besoin de deux tables de caisses.

**Piège à éviter** : ne pas ajouter `BIG CATCH` à la liste `EPIQUES` (C 322) : la FIRST SHOT CRATE l'utilise (C 381). Faire des listes
à part, et ne jamais mettre deux fois le même identifiant dans une caisse (il compterait deux fois).

---

## 2. Doublons et SKIN SHOP

Tout est lu dans `C.RARETES` (C 53-81) par la rareté : **aucun prix à écrire**.

| Couteau | Vente d'un doublon | SKIN SHOP | Sheriffs de la même rareté |
|---|---|---|---|
| QUICKDRAW | 400 | 2 000 | pareil |
| BIG CATCH | 1 000 | 5 000 | pareil |
| MONARCH | 2 500 | 12 000 | pareil |
| LAST TRAIN | 5 000 | 25 000 | pareil |
| camouflage, couleur | ne se vend pas (C 1076) | jamais en pièces | reçu en trop = 450 pièces (E 1584) |

- Le SKIN SHOP (E 1924-1941) accepte tout objet de source `caisse` : les couteaux y entrent seuls. L'exemplaire acheté là est
  **lié** (E 1936), et `nombreLies` (E 158-161) marche pour un couteau seul : ni vente ni échange. Bon.
- Acheter puis revendre rend 20 % du prix... et c'est même impossible, puisque l'exemplaire est lié.

**Revendre ne rapporte jamais plus que la caisse** : pièces rendues par caisse, en moyenne, à un joueur qui possède DÉJÀ TOUT (le pire
cas : tout est doublon, les caisses gagnées dedans sont ouvertes et revendues aussi).

| Caisse | Prix | Avant, sans luck | Après, sans luck | Avant, x2 | Après, x2 |
|---|---|---|---|---|---|
| OUTLAW | 1 250 | 346,98 (27,8 %) | 347,01 (27,8 %) | 386,77 (30,9 %) | 386,85 (30,9 %) |
| BOUNTY | 3 250 | 998,35 (30,7 %) | 1 001,04 (30,8 %) | 1 388,40 (42,7 %) | 1 392,50 (42,8 %) |
| LEGEND VAULT | 8 000 | 1 770 (22,1 %) | 1 770 (22,1 %) | 2 540 (31,8 %) | 2 540 (31,8 %) |
| CHRISTMAS | 12 500 | 1 570,16 (12,6 %) | 1 600,38 (12,8 %) | 2 220,38 (17,8 %) | 2 265,70 (18,1 %) |

- La revente monte d'un rien (+0,36 point du prix au plus) : une caisse gagnée dans une caisse vaut moins qu'un skin de sa rareté, et
  sa part baisse un peu. Le pire cas reste **42,8 %**.
- C'est vrai **en moyenne**. Une seule ouverture peut rendre plus que le prix (Gaia en double dans l'OUTLAW : 2 500 pour 1 250). C'est
  déjà comme ça aujourd'hui. Sur 20 000 joueurs simulés, plus personne ne rentre dans ses frais à partir de 50 caisses.

---

## 3. Les abus possibles

« À ajouter » renvoie aux fonctions proposées en partie 5 : `E.sorti(id)` = sorti pour tout le monde ; `E.visible(joueur, id)` = sorti,
ou bien c'est le OWNER.

### 3.1 Avant la date

| Abus | Ce que fait le code aujourd'hui (lu) | À ajouter |
|---|---|---|
| L'obtenir dans une caisse | `E.indispo` (E 1132-1150) ne bloque que « pas installé » et « HOLLYQUILL épuisé » : le couteau sort dès la publication | `if not E.sorti(id) then return true end`, **pour tout le monde, OWNER compris** |
| L'acheter au SKIN SHOP | `A.AcheterDirect` (E 1924-1941) : aucune date ; un client modifié d'un pays restreint l'achète avec des pièces | refuser si `not E.sorti(id)` |
| Acheter une couleur ou un camouflage | `A.AcheterCouleur` (E 1945-1963) : aucune date | refuser si `not E.visible(joueur, id)` |
| Ouvrir lui-même la fenêtre d'achat Roblox | un client modifié peut ouvrir la fenêtre d'achat de n'importe quel produit du jeu (supposé : la documentation ne dit pas le contraire) ; le reçu arrive à `appliquerProduit` (E 1576-1585) qui **donne sans vérifier ni la date ni la base** | voir 3.2 |
| L'équiper | `peutEquiperCouteau` (E 293-299) : aucune date | `if not E.visible(joueur, id) then return false end`, **avant** le test « testeur » |
| L'échanger | `lireOffre` (`Echanges.lua` 95-134) : `C.echangeable` ne connaît pas de date | juste après la ligne 105 : `if not E.sorti(id)` -> refus. `lireOffre` est relue à la fin de l'échange (220-221) : bon |
| Le vendre | `A.VendreDoublon` (E 1977-1992) | refuser si `not E.sorti(id)` |
| Un admin nommé | `estTesteur` (E 94-99) : avec `TOUT_DEBLOQUE`, **chaque admin nommé équipe tout** ; `DEF.objet` (`AdminLobby.lua` 338-346) donne n'importe quel objet à n'importe qui, même absent | `E.visible` règle le premier. Dans `DEF.objet.valider` : refuser si `not E.sorti(id)`, sauf le OWNER pour lui-même |
| Le voir chez le OWNER | `profilJoueur` (`Echanges.lua` 275-285) montre `d.couteau` et toute la collection aux autres | cacher ce qui n'est pas `E.sorti` (couteau -> Classic) |
| Le voir dans les menus | `Et.installe` (Et 96-101) cache ce qui est dans `manquants` : c'est **le bon levier**, déjà lu par tous les menus | liste `avenir` à côté de `manquants` (partie 5) |

**Ce qu'on ne peut pas empêcher** : les noms, les modèles et les textures sont dans ReplicatedStorage. Quelqu'un qui fouille le jeu les
verra dès qu'une version qui les contient est publiée. Il ne pourra rien obtenir. Les cacher vraiment = garder les modèles dans
ServerStorage jusqu'à la date, mais alors l'écran du OWNER ne les a pas non plus. Je conseille d'accepter.

### 3.2 Tricheur, achats

| Abus | Aujourd'hui | À ajouter |
|---|---|---|
| **Couleur de couteau sans le couteau** (la plus grave) | Sheriff : la base est vérifiée (E 290). **Couteau : non** (E 293-299). Une couleur du LAST TRAIN achetée 10 R$ par la fenêtre directe, ou reçue en échange, s'équipe : l'apparence MYTHIC pour 10 R$ | dans `peutEquiperCouteau` : si `o.type == "couteau"` et `o.base`, exiger la base (`C.possedeBase`), sinon `return false, "base"` ; dans `A.Equiper` (E 1755-1757) redonner le message « Get X first » |
| Achat reçu **sans la base** | donné quand même (E 1577-1582, choix assumé : on ne vole jamais un achat) ; pas équipable sans la base | garder. Correct dès que la ligne du dessus est faite |
| Achat reçu **avant la date** | donné | le donner **aussi**, mais il reste invisible et pas équipable jusqu'à la date (`E.visible`), et écrire un `warn`. Mieux que 450 pièces : personne ne perd rien, et rien n'est obtenu avant l'heure |
| Achat hors du jeu | Roblox peut montrer les produits **« Listed »** sur la page du jeu (documentation « Developer products » lue le 2026-12-31 : c'est au choix, « Unlisted » ne sort jamais du jeu) | créer les 16 produits en **Unlisted** et les y laisser |
| Produit trouvable avant l'heure | les ID sont dans le module partagé, lisible par un client | le mécanisme existe : `publierGlobal` envoie `ids` (E 757) et `Et` les recopie (Et 34-38). On peut mettre `0` dans le catalogue, garder les 16 ID côté serveur et ne les publier qu'à la date. Bonus, pas une protection à lui seul |
| Remotes appelées trop vite, « NaN », mauvais types | `E.tropVite` (E 2214) ; `A.OuvrirLot` refuse NaN (E 1820) ; les identifiants inconnus sont refusés | rien |
| Comptes à la chaîne | le skin de la FIRST SHOT est lié ; mais une STARTER ou une OUTLAW gratuite peut donner un QUICKDRAW échangeable, et `PARTIES_MIN = 0` depuis le 2026-12-30 (C 1045, choix du user) | rien de neuf : pareil pour les 8 Sheriffs RARE. Si ça devient un trafic, remettre un nombre à C 1045 |
| VPN vers un pays à SKIN SHOP | exemplaire lié (E 1935-1936) | rien |

### 3.3 Camouflage du Classic et Sheriff « Service » : le même identifiant

`C.COUTEAU_CLASSIC = "Service"` (C 260), et `"Service"` est aussi un Sheriff de départ. Si un camouflage porte `base = "Service"` sans
précaution :

1. **La plupart des joueurs ne peuvent ni l'acheter ni l'équiper.** `possede("Service")` parle du *Sheriff* ; celui qui choisit un
   autre Sheriff de départ le perd (E 1772-1773). Endroits touchés : C 239, Et 93 et 237, `Inventaire` 364 et 422, `BoutiquePages`
   542 et 641, `LobbyBoutique3D` 260.
2. **Les camouflages apparaissent comme couleurs du Sheriff Service** : `C.COULEURS["Service"]` (C 203-209) est lu par `C.gammeDe`
   (C 226), `Inventaire.famille` (329-339), `PretChargement` (233, 470), `BoutiquePages.familles` (466-491).
3. S'ils passent par `PalettesCouleurs` : `AS` 366-374 fabrique un faux Sheriff « Service » à leur nom, et C 186-188 change la pastille
   du Sheriff Service.

**Correction conseillée (2 règles dans `LobbyCommun`, tout le reste en découle)** :

```lua
-- 1) la base d'un camouflage = le Classic, que TOUT LE MONDE a
function C.possedeBase(possede, o)
	if o.type == "couteau" and o.base == C.COUTEAU_CLASSIC then return true end
	return possede(o.base) == true
end
-- 2) les couleurs d'un couteau ont leur propre famille, jamais mélangée à celle d'un Sheriff
function C.cleFamille(genre, base) return genre == "couteau" and base == C.COUTEAU_CLASSIC and "K:" .. base or base end
```

`C.COULEURS` se range alors avec `C.cleFamille(o.type, o.base)` (C 204-209), et `C.couleursDe` / `C.gammeDe` prennent un genre en
2e valeur. **L'oubli est sans danger** : un écran pas encore adapté ne montre simplement pas les camouflages, au lieu de les montrer sur
le Sheriff. Les 8 endroits du point 1 passent à `C.possedeBase`. Donner aussi aux camouflages `source = "couleur"` (jamais en caisse,
jamais vendus) et `rarete = "COMMON"` comme le Service.

L'inverse (une couleur de Sheriff sur le Classic) n'arrive pas : `AS.donnerArmes` ne recolore le couteau que si la **base de la couleur
du Sheriff** est l'identifiant du couteau équipé (ligne 5419), et aucun Sheriff n'a `Service` pour base.

### 3.4 Échanges et reventes des camouflages et des couleurs

- **Vente** : impossible (C 1076, `source == "couleur"`). Bon.
- **Échange** : permis pour toute couleur dont la base ne vient pas du passe (C 1063-1070). Une couleur de couteau et un camouflage
  passent donc **sans rien changer**, avec les règles des autres couleurs : c'est ce que le user a demandé.
- Une couleur reçue en échange sans le couteau est gardée mais ne s'équipe pas... seulement **si** la correction 3.2 est faite.
- Un client ne peut pas se tromper de partie : `C.partieExiste("S", couteau)` est faux (C 1056-1061), donc `S:K_...` est refusé.

### 3.5 Retour à la v821 : ce qu'elle fait d'un couteau inconnu

La v821 lit la sauvegarde, la « nettoie » dans `E.migrer` (E 447-...), puis **réécrit la table entière** (E 422-442). Ce qu'elle efface
est donc perdu à la première sauvegarde.

| Donnée | À la lecture par la v821 | Après sa sauvegarde |
|---|---|---|
| `d.skins[couteau]` (possédé) | gardé : le ménage des inconnus ne tourne que si `versionSkins < 3` (E 537-542), déjà fait pour tout compte passé par la nouvelle version | **gardé** |
| `d.skins[couleur ou camouflage]` | pareil | **gardé** |
| **`d.doublons[couteau]`** | **effacé** (E 476 : `C.OBJET[id] and ... or nil`) | **PERDU** |
| **`d.lies[couteau]`** | **effacé** (E 479) | **PERDU** : au retour, un couteau acheté au SKIN SHOP devient échangeable et vendable |
| `d.couteau` (équipé) | remis au Classic (E 576) | perdu, sans gravité : il le rééquipe |
| `d.lames` | effacé (E 487) | ne concerne pas un couteau seul (il est dans `skins` / `doublons`) |
| `d.numeros` | gardé (E 488-498) | gardé (aucun couteau numéroté) |
| `d.recus` (achats faits) | gardé | gardé : jamais redonné |
| un champ nouveau, inconnu de la v821 | gardé tel quel (`AS.charger` 3357-3406 garde la même table) | **gardé**, sauf remise à zéro par un admin (`AdminLobby` 834-859 efface l'inconnu : c'est voulu) |

À l'écran de la v821, le couteau n'existe pas (tout boucle sur `C.OBJETS`, E 699 et 249) : ni équipable, ni vendable, ni échangeable.

Deux autres pertes possibles pendant ce temps :
- **un achat en cours** : le produit est inconnu -> `NotProcessedYet` (E 1659-1663). La documentation de Roblox dit que c'est réessayé à
  la prochaine arrivée du joueur ; je n'ai pas trouvé pendant combien de temps ni si l'argent est rendu ;
- **un cadeau d'admin hors ligne** d'un couteau : la v821 le note reçu (`adminRecus`), ne donne rien, et **vide la boîte**
  (`AdminLobby` 1534-1577). Perdu. Ne pas envoyer de couteau hors ligne tant qu'un retour en arrière est possible.

**Correction conseillée** : un champ de secours que la v821 ne connaît pas.

```lua
-- dans E.ecrireDonnees, juste avant `return d` : la copie des doublons et des liens des couteaux
d.secoursCouteaux = { dbl = {...}, lies = {...} }   -- seulement les objets de type « couteau », avec un nombre > 0
-- dans E.migrer, AVANT la ligne 476 :
for id, n in pairs(d.secoursCouteaux and d.secoursCouteaux.dbl or {}) do
	if d.skins[id] == true and entier(d.doublons[id]) < entier(n) then d.doublons[id] = n end
end
-- pareil pour lies
```

Pourquoi c'est sûr : la nouvelle version réécrit la copie à chaque sauvegarde, donc elle est toujours égale au vrai compte ; et la v821
ne peut ni vendre, ni échanger, ni retirer un couteau qu'elle ne connaît pas. La seule différence possible est la perte. (Le test
`d.skins[id] == true` évite de rendre quelque chose à un compte à qui on a tout retiré.) À tester en simulant : profil avec 3 LAST TRAIN
dont 1 lié -> nettoyage de la v821 -> nouvelle version -> 3 dont 1 lié.

---

## 4. La carte du code

Colonnes : **marche** = déjà bon pour un « couteau seul » ; **manque** = à corriger. Les lignes en **gras** supposent
« un skin = un Sheriff ».

### 4.1 Catalogue et règles (`LobbyCommun.lua`)

| Où | Marche | Manque -> correction |
|---|---|---|
| Objets, C 108-179 | le type « couteau » existe (C 92-93, 176-178) | ajouter les 4 couteaux : `type = "couteau"`, `source = "caisse"`, + les champs que le pilote lit déjà dans AS 1032-1050 (`modele`, `profil`, `textures`). **Ordre** : dans le menu CRATES, « TOP PRIZE » montre le 1er skin de la meilleure rareté dans l'ordre du catalogue (`Caisses` 767-774) : placer LAST TRAIN là où on veut qu'il soit |
| Camouflages | - | 4 objets écrits à la main : `type = "couteau"`, `base = "Service"`, `source = "couleur"`, `rarete = "COMMON"`, `produit`, `teinte`, `modele`, `textures`. Pas dans `PalettesCouleurs` (3.3) |
| **Palettes, C 189-195** | rareté, produit, pastille | **`type = "sheriff"` écrit en dur (C 192)** -> `type = b.type` |
| `C.COULEURS`, `couleursDe`, `gammeDe`, C 203-231 | bon pour les 12 couleurs | camouflages : 3.3 |
| `peutAcheterCouleur`, C 235-241 | bon pour les 12 couleurs | `C.possedeBase` (C 239) |
| `nomCouteau` C 978-982, `partiePrincipale`, `partieExiste`, `echangeable`, `prixVente` C 1050-1079 | oui | rien |
| Listes et caisses, C 320-382 | `entrees()` accepte plusieurs listes | listes séparées `COUTEAUX_RARES`, `_EPIQUES`, `_LEGENDAIRES`, `_MYTHIQUES`, ajoutées aux 5 caisses de la partie 1. Ne pas toucher `EPIQUES` |
| Dates | rien | `C.SORTIES` et `C.dateSortie` (partie 5) |
| **Produits des couleurs, C 866-874** | clé, prix, ID | texte **« revolver »** (C 870) -> `(b.type == "couteau" and "knife" or "revolver")`. Camouflages : à la main, sans « You need the ... first » (tout le monde a le Classic). Les textes du RGX (C 839-845) sont justes |

`PalettesCouleurs.lua` est **fabriqué** par `blender/couleurs/vers_luau.py` : les 12 couleurs passent par `docs/couleurs/palettes.json`,
`produits.json`, `textures.json`, et `M.BASES` (pastille de la base) est dans le script (vers la ligne 15).

### 4.2 Serveur

| Où | Marche | Manque -> correction |
|---|---|---|
| **`E.installe`, E 103-124** | un couteau avec son modèle `Knife_<id>` | **une couleur de couteau n'a pas de modèle à elle** (montée à la demande) : elle serait « pas installée » pour toujours, donc invisible et jamais livrable. Branche couteau : `Knife_<Couleurs.base(id)>`, et si c'est une couleur, `SkinsSA.<id>.Lame` ; si `o.textures`, `SkinsSA.<textures>`. **Ne jamais mettre la date ici** : la réponse est gardée pour toujours (`dispoCache`) |
| **`E.couteauModele`, E 317-323** | couteaux, camouflages | couleur de couteau : `FindFirstChild("Knife_" .. id)` échoue -> **Classic sans rien dire** -> chercher `Knife_<Couleurs.base(id)>` |
| **`peutEquiperCouteau`, E 293-299** | possession | base et date (3.1, 3.2) |
| `couteauxPossedes`, E 266-275 | oui | filtrer par `E.visible` (sinon un admin nommé reçoit la liste) |
| `E.collection` 247, `ajouterUn` 187, `nombre` 148, `donnerObjet` 940, `decorerArmes` 325 | oui | rien |
| `E.indispo` 1132, `cotes` 1151, `tirer` 1169, `ouvrir` 1192 | oui | date et « photo » (partie 5) |
| Équipement cassé : `verifierEquipement` 303-314 | oui | rien (il suit `peutEquiperCouteau`) |
| `AcheterDirect` 1924, `AcheterCouleur` 1945, `VendreDoublon` 1977 | oui | date |
| Contrôle au démarrage, E 2297-2325 | contrôle RGX, HOLLYQUILL, sources | ajouter : chaque objet « couteau » de caisse a une date ; la FIRST SHOT n'a que des Sheriffs ; aucun identifiant en double dans une caisse |
| `AS` 1032-1050 (couteaux seuls) | **déjà refait par le pilote** (`modele`, `profil`, `textures`, SurfaceAppearance « Couteau ») | rien |
| `AS` 366-374 (fiche des couleurs) | sauté si la base n'est pas un Sheriff | rien, tant que les camouflages ne sont pas dans les palettes |
| `AS.donnerArmes` 5406-5424, `cloneArme` 1052-1057 | oui (`CouleursSkins.modele("Knife", ...)`) | vient avec `couteauModele` |
| `AS.lancerFinisher` 5190-5210 | **déjà branché** sur `Couteaux.nomFinisher` | rien |
| Bots, `AS` 5567 | ne prennent que des Sheriffs basiques, couteau Classic | rien |
| Kills à vie, `C.familleKills` C 245 | Sheriff seulement | rien (les couteaux n'ont pas de compteur) |
| `Echanges.lua` : `profilBot` 288, `CHAMPS` 136 | oui | rien (dates : 3.1) |
| `AdminLobby.lua` : `DEF.objet` 338, `retirer` 370, fiches 1062 | oui | date ; `A.ouvrir` 1234-1258 passe par `E.ouvrir`, donc suit la date tout seul |

### 4.3 Couleurs et préchargement

| Où | Marche | Manque -> correction |
|---|---|---|
| `CouleursSkins.modele`, ligne 371 | oui | `if genre ~= "Knife" or p.lame` : **la palette d'une couleur de couteau doit avoir `lame = <id de texture>`**, sinon elle garde l'apparence de base |
| `CouleursSkins.habiller` 304-348 | une texture pour tout le couteau (`SkinsSA.<id>.Lame`), pièces unies par `p.couteau`, couleur d'attente par l'attribut `K_<pièce>` du dossier | rien, si les fichiers suivent ces noms |
| `ANCRES` 58-98 | - | une entrée par couteau, sinon les effets et le finisher gardent les teintes de base (`X.teinte` renvoie la couleur inchangée) |
| **`EFFETS` et `X.veiller`, 398-433** | - | **ne regarde que `eqS` (411) et suppose un Sheriff** ; pour un couteau il préparerait `AnimsEpic` / `FinisherEpic` (inutile, sans casse) -> lire aussi `eqK`, et prendre les modules dans `Couteaux.FICHES[profil]` |
| `X.VITRINE` 228-244 | clé `<id>_Couteau` | **`X.vitrine(id, couteau)` cherche `<id>_Couteau`** : écrire les clés ainsi pour les 12 couleurs |
| `X.IMAGES` 202-212 | - | seulement si un finisher a des particules peintes en dur |
| **`PretChargement.famille`, 225-234** | - | **`P.demander("Sheriff", ...)` en dur** -> genre selon `C.OBJET[x].type` ; famille du Classic : `C.cleFamille` |
| `chaqueArme` 444-452 | oui | rien |
| **`suivreProfil`, 469-471** | l'arme équipée, l'inventaire | **ligne 470 : couleurs demandées en « Sheriff »** -> genre selon le type |
| `suivreJoueur` 482-491 | Sheriffs des autres | les couteaux des autres ne sont pas préchargés (attribut `Skin` = Sheriff). Facultatif : publier un attribut « Couteau » |
| **`toutLeReste`, 498-506** | tout le catalogue | **avant la date, tout le monde téléchargerait les couteaux** -> sauter ce qui est « à venir », sauf OWNER ; à la date, les demander (ordre 5) car `listeComplete` empêche un 2e passage |

### 4.4 Écrans

| Écran | Marche | Manque -> correction |
|---|---|---|
| `Etat.lua` | `possedeCouteau` 123, `acheter` 274 | `equipable` 93 et `etatCouleur` 237 -> `C.possedeBase` ; `installe` 96, `indispo` 215 -> date ; `produitVisible` 268 suit `installe` |
| `Inventaire.lua` | onglet KNIFE, cartes, SELL, EQUIP ; `construireIds` 466-514 **range déjà les camouflages sous la carte du Classic** | `famille(id)` 329 -> `famille(id, genre)` ; `infoCouleur` 364 et `equipable` 422 -> `C.possedeBase` ; `commentObtenir` 573-639 : texte propre au camouflage (il dirait celui du Sheriff Service) ; 1236 : `Pret.famille` |
| **`Vitrine.lua`** | type « couteau », finisher (`nomFinisher` 246, fait par le pilote) | **`armeObjet` 145 renvoie « sheriff » pour TOUTE couleur** (lu à 1178, 1180, 1193, 1284, 1311) : une couleur de couteau serait cherchée, achetée et équipée comme un Sheriff -> `local o = C.OBJET[id]` puis `if o and o.type == "couteau" then return "couteau" end` en premier. `Pret.famille` seulement pour un Sheriff (1819, 1872) |
| `Caisses.lua` | chances, vitrine, `ligneObjet` 554-630 | dates (partie 5) ; écrire « KNIFE » sur la ligne d'un couteau : on ne sait pas sinon que QUICKDRAW est un couteau |
| `Ouverture.lua`, `OuvertureScene.lua` | révélation, EQUIP | rien (dates : partie 5) |
| `Boutique.lua` | SKIN SHOP 1299-1382, cartes 217, 429, 493, 1144 | `meilleureRarete` 1205 ne lit que la rareté : juste avant comme après |
| **`BoutiqueDeco.D.arme3D` 607-615** | - | **`opts.genre or "Sheriff"`** -> déduire du catalogue : `opts.genre or (C.OBJET[id] and C.OBJET[id].type == "couteau" and "Knife") or "Sheriff"`. **Une seule ligne corrige les 6 appels** de `BoutiquePages` (627, 666, 1315, 1330, 1357, 1377) |
| **`BoutiquePages.lua`** (page COLORS) | cartes, achat | `pastille` 497 : « sheriff » en dur ; `familles` 466 et `carteBase` 641 : le Classic est « à lui » pour tous ; 542 -> `C.possedeBase` ; `commentAvoir` 157 et 723 (« eqS » seul) ; 631 « + KNIFE » |
| **`LobbyBoutique3D.lua`** (écran du lobby) | - | **« Sheriff » en dur** (173, 387, 661-666, 785-788, 809-810) : le 3D d'une couleur de couteau n'arriverait jamais -> genre selon le type ; 260 -> `C.possedeBase` |
| `Style.lua` | `decrireCarte` 1003, `vitrine` 1495 | `apercuArme` 935 : la protection « métal noir » ne vaut que pour `"Sheriff"` ; une lame en métal **peut** sortir noire dans les petites vues (supposé, à regarder) |
| `Monde.lua` | socle du couteau 888-909, 993-1022 | rien (la collection murale ne montre que des Sheriffs, voulu) |
| `Echanges.lua` (client) | cartes, profils | `disponibles` 547-575 : cacher ce qui n'est pas sorti |
| `Admin.lua` (client, en français) | listes, aperçus | `sourceTexte` 285-315 : texte des couleurs de couteau |
| `ArenaJeu` `majCarteArme`, `Passe`, `Hud`, `Quetes`, `ChoixDepart` | oui, ou Sheriff exprès | rien |

**Icônes** : chaque produit à 10 R$ a une icône Roblox (`blender/couleurs/icones_produits.py` les fabrique pour les Sheriffs ; je n'ai
pas vérifié qu'il sait cadrer un couteau).

---

## 5. Ouvrir à l'heure dite, sans republier

### Comment c'est fait aujourd'hui (lu)

- **Fin de Noël** : la date est dans C 392-404. Le serveur vérifie toutes les 30 s et republie `LobbyGlobal` (E 2342-2351) ; les menus
  suivent par `Et.surChange`. Les refus, eux, lisent l'heure en direct (E 1126, 1499, 1929). Donc **jusqu'à 30 s d'écart** entre ce que
  dit l'écran et ce que fait le serveur. Sans gravité pour Noël (les chances ne changent pas), **pas acceptable pour des chances**.
- **Classé** : la date est publiée une fois (`classeOuverture`, E 759) et chaque écran compare avec l'heure du serveur
  (`workspace:GetServerTimeNow()`) : `Hud` 562, `Classe` 127-138, `Monde` 292-298. Le serveur vérifie de son côté. Les admins passent
  avant (`adm`, E 723). Test Studio : attribut `OuvertureClasseTest` (E 676-679, 2150-2154).
- **Le meilleur modèle existant : la saison.** `E.surveillerSaison` (E 1474-1487), dans la boucle d'une seconde (E 2277-2294), change
  l'état et republie pour tout le monde dans la même seconde.

### Ce que je conseille : une photo des sorties, changée en UN endroit

Le tirage, l'affichage et les refus lisent **la même photo**, jamais l'heure. Tant que la photo ne change pas, rien ne change ; quand
elle change, tout change ensemble.

```lua
-- LobbyCommun : le réglage du user (heure UNIVERSELLE, UTC). Une couleur suit son couteau ; les 4 camouflages ont leur ligne.
C.SORTIES = {
	K_Quickdraw = { annee = 2027, mois = 1, jour = 8, heure = 17 },
	-- K_BigCatch, K_Monarch, K_LastTrain : pareil
	CAMOS = { annee = 2027, mois = 1, jour = 8, heure = 17 },
}
-- heure unix ; nil = pas de date (tous les objets d'aujourd'hui) ; un couteau SANS date ne sort jamais (oubli ou faute de frappe)
function C.dateSortie(id)
	local o = id ~= nil and C.OBJET[id] or nil
	local s = o and C.SORTIES[o.sortie or o.base or o.id]        -- camouflages : sortie = "CAMOS"
	if s then return DateTime.fromUniversalTime(s.annee, s.mois, s.jour, s.heure or 0, s.minute or 0, 0).UnixTimestamp end
	return o and o.type == "couteau" and math.huge or nil
end
```

```lua
-- Economie
E.sortis, E.epoque = {}, 0
function E.surveillerSorties()
	local t, photo, change = E.heureSorties(), {}, false          -- os.time(), + un décalage de test dans Studio
	for _, o in ipairs(C.OBJETS) do
		local q = C.dateSortie(o.id)
		if q and t >= q then photo[o.id] = true end
		if photo[o.id] ~= E.sortis[o.id] then change = true end
	end
	if not change then return end
	E.sortis, E.epoque = photo, E.epoque + 1                       -- rien n'attend entre cette ligne et la suivante
	E.publierGlobal()                                              -- LobbyGlobal : avenir = { ids pas sortis }, ep = E.epoque
	for _, j in ipairs(Players:GetPlayers()) do if ctx.donnees[j] then ctx.publier(j) end end
end
function E.sorti(id) return C.dateSortie(id) == nil or E.sortis[id] == true end
function E.voitAvance(j) return ctx.CONFIG.ADMIN.role(j) == "OWNER" and j:GetAttribute("VueNormale") ~= true end
function E.visible(j, id) return E.sorti(id) or E.voitAvance(j) end
```

Appels : une fois au démarrage, **avant** le premier `E.publierGlobal()` (E 2352) et avant l'arrivée des joueurs ; puis en premier dans
la boucle d'une seconde (E 2279), dans un `pcall` pour ne pas casser la boucle. Chaque serveur utilise sa propre heure `os.time()`.
Retard maximal : environ une seconde.

### Côté écran

- `Et.aVenir(id)` : l'identifiant est dans `Et.global.avenir`. Si `avenir` n'est pas encore arrivé, comparer
  `C.dateSortie(id)` à `GetServerTimeNow()` : dans le doute, on cache.
- `Et.installe(id)` : faux si `Et.aVenir(id)`, sauf si `Et.etat.av == true` (vue OWNER, publiée par le serveur dans `E.publier`).
  Tous les menus suivent, car ils passent déjà par là.
- `Et.indispo()` : vrai si `Et.aVenir(id)`, **même pour le OWNER** : ses chances affichées sont celles de tout le monde.
- `E.publier` : `inv` et `nb` filtrés par `E.visible` (un achat arrivé en avance reste caché).
- Écrans déjà ouverts à la date : `Caisses` (Et.surChange, 1525-1544) recharge ses chances quand les HOLLYQUILL s'épuisent : même geste
  quand `Et.global.ep` change (`cotes = {}`, puis `chargerCotes(selection, true)`). `Boutique.ficheAchat` (772-850) garde les chances
  chargées à l'ouverture : la fermer et la rouvrir. La fiche LUCK ne compte que par rareté : rien ne bouge.

### La caisse ouverte à la seconde du changement

Le cas : le joueur lit les anciennes chances, la date passe, il clique.

1. `E.cotes` (E 1151-1167) ajoute `ep = E.epoque` à **chaque ligne** qu'elle renvoie (pas de nouveau format : les 2 lecteurs, `Caisses`
   458 et `Boutique` 842, ne cassent pas).
2. L'écran garde ce `ep` avec les chances qu'il montre et l'envoie en dernier dans `Ouvrir` et `OuvrirLot`. Appels à changer :
   `Caisses` 1026 ; `Ouverture` 1445, 1517, 1968, 1979, 1986, 1995. Le plus simple : une fonction `Et.ouvrir(...)` qui l'ajoute.
3. Le serveur, au tout début de `A.Ouvrir` (E 1792) et `A.OuvrirLot` (E 1815), **avant de prendre les pièces** :
   `if ep ~= nil and ep ~= E.epoque then return false, "The odds just changed. Take a look and open again!" end`.
   L'écran recharge les chances. Personne n'a rien payé.
4. `OPEN 5` et le nouveau tirage après un HOLLYQUILL pris entre-temps (E 1213-1217) peuvent **attendre** la sauvegarde
   (`reserverExemplaire`). La photo est donc prise une fois au début (`local photo = E.sortis`) et passée à `E.ouvrir`, `tirer` et
   `E.indispo` : les 5 caisses ont les mêmes chances.
5. **Caisse achetée en Robux** : `traiterRecu` l'ouvre tout de suite (E 1681), avec les chances du moment du reçu, alors que le joueur a
   payé en lisant les anciennes. On ne peut pas refuser un paiement, mais on peut **ne pas l'ouvrir** : `A.Cotes` note
   `E.cotesVues[joueur][caisse] = E.epoque` ; au reçu, si cette note existe et n'est plus l'époque actuelle, la caisse reste dans son
   stock (elle y est déjà, E 1551-1552) et on ajoute la ligne `{ t = "caisse", id = ..., n = 1 }` pour que l'écran THANK YOU la montre.
   Il l'ouvre ensuite en voyant les nouvelles chances. (Aujourd'hui une caisse achetée n'envoie aucune ligne : `Boutique` 1766-1776 ;
   l'affichage de cette ligne est à vérifier en test.)
6. Les chances de la LEGEND VAULT ou de la BOUNTY gagnées **dans** une caisse : elles s'ouvrent plus tard, avec leur propre écran. Rien
   à faire.

### La vue OWNER

- `role(joueur) == "OWNER"` (AS 456-465), **pas** `estAdmin`. `estTesteur` lui laisse déjà tout équiper ; `E.visible` lève la date pour
  lui seul. « Voir comme un joueur normal » (`VueNormale`) recache tout : pratique pour vérifier.
- Dans Studio, un joueur de test est « ADMIN », pas « OWNER » (AS 464), sauf attribut `TestRole = "owner"` (AS 458-460).
- Dans le vrai jeu, les autres **verront** le couteau qu'il a en main : c'est ce qu'il demande (« dans le vrai jeu »), mais il faut le
  lui dire.

### Tests à faire dans Studio

Décalage de l'heure par un attribut (comme `OuvertureClasseTest`), puis : joueur normal avant la date (aucune trace dans aucun menu,
chances identiques à aujourd'hui) ; chaque action (Equiper, AcheterDirect, AcheterCouleur, VendreDoublon, échange, reçu)
appelée à la main avec un `K_...` ; date qui passe avec le menu CRATES ouvert, la fiche
d'achat ouverte, un OPEN 5 en cours, la page COLORS ouverte, un échange ouvert ; un seul couteau sorti sur quatre ; OWNER puis
`VueNormale` ; un serveur démarré après la date.

---

## 6. L'étiquette NEW, sans déranger un nouveau joueur

**Quand la montrer** : le couteau est sorti depuis moins de 14 jours, le joueur n'a pas encore regardé, **et** il n'est pas nouveau. Le
serveur publie un seul drapeau dans `Lobby` : `nv = true` si `d.premiereCaisse` et `d.parties >= 3` (3 : ses matchs 2 et 3 sont encore
des matchs d'accueil). Un nouveau joueur ne voit donc rien de plus, ni en match ni au lobby.

| Où | Comment | Quand ça part |
|---|---|---|
| Inventaire, onglet KNIFE | `U.barre.badge(2, "NEW")`, comme la pastille de CRATES (`Inventaire` 1535, `Style` 532-546) | dès qu'il ouvre l'onglet |
| Inventaire, carte du couteau | petite étiquette sur la carte | quand il la sélectionne |
| Menu CRATES, OUTLAW / BOUNTY / VAULT | sur la vignette (`Caisses` 1190-1204). Attention : le prix est en haut à droite, le compteur en haut à gauche -> en **bas** | quand il a vu les chances de cette caisse |
| Boutique, carte d'une caisse | `D.puce` au milieu du haut, déjà utilisée par la caisse de Noël (`Boutique` 1222-1224) | après 14 jours |
| Boutique, rubrique COLORS | la pastille `neuve` existe déjà (`Boutique` 62-71, 1475-1483) | déjà géré, pour la session |

- **Ce qu'il a vu se sauvegarde** : un seul champ, `d.nouveauxVus = <date de la dernière sortie vue>`. La v821 l'ignore et le garde.
- **Pas** de fenêtre automatique, de message, de son, ni de pastille sur le HUD en match. Je déconseille aussi la pastille sur le bouton
  INVENTORY du lobby pour commencer.
- `LobbyBoutique3D` 265 écrit déjà « NEW! » sur **toutes** les couleurs : les 16 nouvelles l'auront sans rien faire.

---

## 7. À décider

1. **Admins nommés avant la date** : je conseille rien pour eux (le user dit « OWNER »). Aujourd'hui, ils équiperaient tout.
2. **Caisses du OWNER avant la date** : chances publiques, sans couteau (les siennes seraient fausses à l'écran sinon). Il essaie les
   couteaux en les équipant.
3. **Achat reçu avant la date** : donné mais caché jusqu'à l'heure (conseillé), ou 450 pièces.
4. **Champ de secours pour la v821** : oui (conseillé). Sans lui, un retour en arrière efface des doublons pour toujours.
5. **ID des produits publiés seulement à la date** : utile mais facultatif. **Produits « Unlisted »** : oui, à vérifier à la création.
6. **TOP PRIZE** de la BOUNTY et de la VAULT : LAST TRAIN pendant sa sortie, ou on garde le Sheriff actuel ?
7. **Durée de NEW** : 14 jours, et à partir de 3 parties finies (mes propositions).

## 8. Ce que je n'ai pas vérifié

- Rien dans Studio : aucune des corrections proposées n'a été exécutée, le code Luau ci-dessus est un guide, pas un copier-coller.
- L'effet « lame noire » dans les petites vues, l'affichage de la ligne « caisse » dans THANK YOU, le cadrage des icônes de produits.
- Combien de temps Roblox réessaie un achat laissé en attente.
- La page de Roblox sur les objets aléatoires payants n'a pas répondu (404) : je m'appuie sur les règles déjà écrites dans le code
  (C 533-535 et 679-680).
