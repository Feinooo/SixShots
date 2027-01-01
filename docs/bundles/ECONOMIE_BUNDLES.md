# BUNDLES : comment on les obtient, les chances, la date (2027-01-01)

Un bundle = un Sheriff **et** le couteau qui va avec : même nom, même rareté, même date, mêmes caisses, mêmes 4 couleurs.

| Bundle | Rareté | Sheriff | Couteau |
|---|---|---|---|
| **BIG CATCH** | EPIC | `BigCatch` | `K_BigCatch` |
| **WINGBEAT** | LEGENDARY | `Wingbeat` | `K_Monarch` |
| **LAST TRAIN** | MYTHIC | `LastTrain` | `K_LastTrain` |

QUICKDRAW (RARE) reste un couteau seul. HOLLYQUILL reste à part : un seul objet, qui donne les deux armes.

## Deux objets, pas un

Le Sheriff et le couteau sont **deux objets du catalogue**, reliés par le champ `paire` du Sheriff (`LobbyCommun.lua`).

- Une caisse en donne **un seul à la fois**. C'est dit partout : la liste des chances écrit « SHERIFF » ou « KNIFE » à côté du nom, jamais « BUNDLE ».
- Chacun se vend, s'échange et s'offre tout seul, au prix de sa rareté (aucune règle nouvelle).
- Les menus font le lien : l'inventaire montre l'autre moitié à côté du nom (un clic y va), « 1/2 » ou « 2/2 », et EQUIP BOTH quand on a les deux ; la vitrine passe de
  l'un à l'autre ; l'ouverture d'une caisse écrit « WINGBEAT BUNDLE 1/2 », puis « BUNDLE COMPLETE! » quand la deuxième moitié tombe.

Pourquoi : les couteaux étaient déjà prévus comme des objets à part, et une caisse qui donnerait deux armes d'un coup vaudrait le double de ses voisines de la même rareté.

## Les chances

Règle du jeu inchangée : la part d'une rareté se partage entre ses objets. **La part de chaque rareté ne bouge pas**, RGX et HOLLYQUILL non plus.
Calcul complet et contrôles : `calculs/calculs_bundles.py` -> `calculs/resultats.txt` (128 mélanges de dates, tirages de 2 millions d'ouvertures).

Chance de **chaque moitié**, sans luck / avec luck x2 (en %) :

| | OUTLAW | BOUNTY | LEGEND VAULT | CHRISTMAS | CHRISTMAS X2 |
|---|---|---|---|---|---|
| BIG CATCH (EPIC) | 0,91 / 0,91 | 3,27 / 3,27 | 5,64 / 2,18 | 5,71 / 2,33 | 3,27 / 3,27 |
| WINGBEAT (LEGENDARY) | - | 1,8 / 3,6 | 4 / 8 | 5 / 10 | 2 / 4 |
| LAST TRAIN (MYTHIC) | - | 0,36 / 0,71 | 1,33 / 2,67 | 1 / 2 | 0,36 / 0,71 |

- STARTER : aucun (elle peut donner une OUTLAW ou une BOUNTY). FIRST SHOT (la première caisse, offerte) : aucun, pour qu'elle donne toujours un skin déjà sorti.
- **Avant la date, ce sont exactement les chances d'aujourd'hui**, affichées et tirées.
- Revente de tout, par quelqu'un qui possède déjà tout : au pire 42,9 % du prix de la caisse. Personne ne gagne de pièces en ouvrant des caisses.

## La date : une seule ligne

`LobbyCommun.lua`, `SORTIE_BUNDLES` : **vendredi 8 janvier 2027, 17 h UTC (18 h à Paris)**, pour les 4 couteaux, les 3 Sheriffs, les camouflages et toutes leurs couleurs.
Avant : invisibles partout (menus, caisses, boutique, échanges, cadeaux de l'admin), rien n'est téléchargé chez les joueurs ; seul le OWNER les voit. À l'heure dite, les serveurs
ouverts les sortent tout seuls. Pour les sortir plus tôt : changer cette ligne et publier.

## Ce qui n'est pas décidé

**Un pack payant** (le Sheriff et le couteau ensemble, contre des Robux) : pas fait, c'est au user de dire s'il en veut et à quel prix. Le code s'y prête (un produit de type « pack » avec les deux objets, sans hasard).
