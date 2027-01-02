# SKINS V2 : raretés et chances (2027-01-02)

Demande du user : SWITCHBACK (couteau papillon en acier) est LEGENDARY, ANDROMEDA (karambit galaxie) est MYTHIC. Ils remplacent WINGBEAT (LEGENDARY) et BIG CATCH (EPIC), jamais sortis.

| Bundle | Rareté | Sheriff | Couteau | Caisses |
|---|---|---|---|---|
| **SWITCHBACK** | LEGENDARY | `Switchback` | `K_Switchback` | BOUNTY, LEGEND VAULT, CHRISTMAS |
| **ANDROMEDA** | MYTHIC | `Andromeda` | `K_Andromeda` | BOUNTY, LEGEND VAULT, CHRISTMAS |
| **LAST TRAIN** | MYTHIC | `LastTrain` | `K_LastTrain` | inchangé |

La part de chaque rareté ne bouge pas (règle du jeu, [ECONOMIE_BUNDLES.md](../bundles/ECONOMIE_BUNDLES.md)). Il n'y a plus de bundle EPIC : les EPIC gardent exactement leurs chances d'aujourd'hui, partout.

Chance de **chaque moitié**, sans luck / avec luck x2 (en %), calculée et vérifiée par `calculs/calculs_v2.py` (tirages de 2 millions d'ouvertures, 21 contrôles bons) :

| | BOUNTY | LEGEND VAULT | CHRISTMAS | CHRISTMAS X2 |
|---|---|---|---|---|
| SWITCHBACK (LEGENDARY) | 1,8 / 3,6 | 4 / 8 | 5 / 10 | 2 / 4 |
| ANDROMEDA, LAST TRAIN (MYTHIC) | 0,28 / 0,56 | 1 / 2 | 0,78 / 1,56 | 0,28 / 0,56 |

Un MYTHIC précis devient un peu plus rare, parce qu'ils sont deux de plus à se partager la même part (4 entrées de bundle au lieu de 2). Revente de tout, au pire : 43,1 % du prix de la caisse.

La date ne change pas : `LobbyCommun.SORTIE_BUNDLES`, vendredi 8 janvier 2027 à 18 h (Paris).
