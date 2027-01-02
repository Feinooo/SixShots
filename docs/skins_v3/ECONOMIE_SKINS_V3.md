# SKINS V3 : raretés, chances, prix (2027-01-02)

Demandes du user : LAST TRAIN supprimé, remplacé par BLACKTHORN (couteau Bowie et son Sheriff, **EPIC**) ; plus jamais de pièces ni
d'XP dans une caisse ; la première caisse donne un EPIC (40 %) ou un RARE (60 %), Sheriff ou couteau, sans dire les chances ; les
bundles s'achètent en Robux.

| Bundle | Rareté | Prix | Produit Roblox | Caisses |
|---|---|---|---|---|
| **ANDROMEDA** | MYTHIC | 249 R$ | 3758726294 | BOUNTY, LEGEND VAULT, CHRISTMAS |
| **SWITCHBACK** | LEGENDARY | 149 R$ | 3758726306 | BOUNTY, LEGEND VAULT, CHRISTMAS |
| **BLACKTHORN** | EPIC | 79 R$ | 3758726321 | OUTLAW, BOUNTY, LEGEND VAULT, CHRISTMAS, FIRST SHOT |

Un bundle acheté = le Sheriff et le couteau, pour toujours, sans hasard. Qui a déjà l'une des deux moitiés en reçoit un deuxième
exemplaire (à échanger ou à revendre) ; qui a les deux ne peut plus l'acheter.

## Chances
La part de chaque rareté ne bouge pas, sauf dans la STARTER CRATE (les 56 % de pièces et d'XP sont devenus des skins). Chance de
**chaque moitié**, sans luck / avec luck x2 (en %), calculée par `calculs/calculs_v3.py` (résultats : `calculs/resultats.txt`) :

| | OUTLAW | BOUNTY | LEGEND VAULT | CHRISTMAS | CHRISTMAS X2 | FIRST SHOT |
|---|---|---|---|---|---|---|
| BLACKTHORN (EPIC) | 0,91 / 0,91 | 3,27 / 3,27 | 5,64 / 2,18 | 5,71 / 2,33 | 3,27 / 3,27 | 3,64 |
| SWITCHBACK (LEGENDARY) | - | 1,8 / 3,6 | 4 / 8 | 5 / 10 | 2 / 4 | - |
| ANDROMEDA (MYTHIC) | - | 0,36 / 0,71 | 1,33 / 2,67 | 1 / 2 | 0,36 / 0,71 | - |

- STARTER CRATE : 84 % UNCOMMON, 12 % RARE, 3,5 % OUTLAW CRATE, 0,5 % BOUNTY CRATE (luck x2 : 83,5 / 12 / 3,5 / 1).
- FIRST SHOT CRATE (la fin du tout premier match) : 40 % EPIC, 60 % RARE, la luck n'y change rien. Aucun pourcentage à l'écran ni
  envoyé au client (`sansPourcent`) : elle n'est jamais en vente, ni en pièces ni en Robux (les chances ne sont obligatoires que pour un objet
  au hasard payé). Le serveur le contrôle à chaque démarrage et prévient dans la console.
- Revente de tout, au pire : 42,9 % du prix de la caisse.

La date ne change pas : `LobbyCommun.SORTIE_BUNDLES`, vendredi 8 janvier 2027 à 18 h (Paris). Avant, seul le OWNER
voit les bundles, dans les caisses, au lobby et dans la boutique.
