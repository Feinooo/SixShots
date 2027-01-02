# Journal : sons des skins v3 (BLACKTHORN, ANDROMEDA recalé)

Consigne : docs/skins_v2/CONSIGNES_AGENTS.md, docs/skins_v3/DIRECTION_ARTISTIQUE.md §3. Rien n'est écouté : tout est mesuré par les scripts, et les images (.png) sont regardées.

## Relancer (python.exe de Blender 5.3, `-I -B`), dans cet ordre
1. `blackthorn/blackthorn_sons.py` et `andromeda/andromeda_sons.py` (15 s chacun) : relisent les contacts.json des gestes, refont .wav, .png, SONS.md, contacts.json
2. `tir/tir_blackthorn.py` (le tir), `tir/couches.py` (essai sous une détonation fabriquée, écrit reglages_tir.json)
3. `verifier.py` : format, durées, fins, moments à jour ; écrit SONS.md (le tableau de tout) et A_ENVOYER.txt

## État (2027-01-02, 9 h 25)
- [x] `tir/` : dix règles du contrat, voisin le plus proche à 7,7
- [x] `andromeda/` couteau et Sheriff : sur les DURÉES FIGÉES des deux
- [x] `blackthorn/` couteau : sur les DURÉES FIGÉES ; PLANTED et ROPED IN : sur les INSTANTS FIGÉS
- [x] `blackthorn/` Sheriff : sur les DURÉES FIGÉES aussi. Si un geste change encore, `verifier.py` le dit : relancer les trois étapes du dessus (les gestes sont relus ; recharge et kills sont dans INSTANTS)
- [x] SONS.md (tableau de tout), A_ENVOYER.txt, reglages_tir.json

## Les instants des kills de BLACKTHORN (secondes après le kill), accordés aux gestes
Couteau (KT_Kill_1..5) : marteau 0,140 (puis 0,195 aux rangs 3, 4 et 5, puis 0,270 au 5) ; meule 0,150-0,265 / 0,150-0,320 / 0,205-0,390 / 0,205-0,470 / 0,280-0,570 ; au 5 la forge ronfle de 0,28 à 1,08.
  Pendant une COUPE, les étincelles du module courent de 0,46 à 1,01 s, le son part au kill : il est donc en avance sur elles. Laissé comme ça (le kill doit répondre tout de suite).
Sheriff (ST_Kill_1..5) : coup à 0,000 ; marteau 0,080 (rang 3), 0,075 (4), 0,075 et 0,150 (5) ; meule jusqu'à 0,175 / 0,215 / 0,265 / 0,325 / 0,395 ; la baïonnette se recouche, clac, à 0,20 / 0,24 / 0,29 / 0,35 / 0,42 ; au 5 la forge de 0,03 à 1,08.
Recharge (ST_Recharge, 2,00 s) : loquet 0,10 ; douilles 0,360 0,402 0,449 0,497 0,551 0,600 ; cartouches 0,80 à 1,30 ; FERMÉ 1,36 ; baïonnette ouverte 1,50, recouchée 1,70 ; chien 1,80.

## Décisions
- Les timbres d'ANDROMEDA viennent du script v2, chargé sans le modifier ; ne changent que la réverbération (0,24 s au lieu de 0,9), l'extinction des cales et le grave de la cale.
- Le son de kill commun du couteau (volume 1,5) fait déjà +0,6 dBFS à lui seul à 0,050 s. Les marteaux du couteau partent à 0,140 pour ne rien ajouter à cette crête : le total ne dépasse jamais +0,6.
- KT_Kill_4, ST_Kill_1, ST_Kill_5, KT_Finisher et ST_Finisher sont écrits à l'envers (signe) : leurs crêtes ne s'ajoutent plus à celles des sons joués en même temps. Ça ne s'entend pas.
  Si un kill ou un finisher est refait, relire la table « Kill et finisher ensemble » de SONS.md.
- ST_Finisher n'a pas d'impact à 0,000 : il est déjà dans ST_Kill, les deux s'empilaient (+4 dB).
- KT_Prise, KT_Tour, KT_Dents : sons isolés que les modules de la v2 n'utilisent pas ; envoyés seulement si un contacts.json les demande.
- Détonation du tir : 9119297238 (gros revolver), rendue par LAST TRAIN.

- Chez le Sheriff BLACKTHORN, contacts.json appelle LAME / lame la baïonnette ; chez le couteau, lame = la lame jaillit. La traduction est dans `_sheriff()` de blackthorn_sons.py.

## Pièges
- Une note longue coupée par la durée de sa couche fait un clic (trouvé dans ST_Kill_4) : la couche dure maintenant autant que la note.
- Un contact sous la queue d'un autre n'est pas retrouvé par le détecteur : raccourcir la queue d'avant, pas le pousser.
- Un son plus sec paraît plus grave : baisser le grave des cales en même temps que la réverbération.

## Reste à faire (pas par cet atelier)
- Écouter. Envoyer les 39 fichiers de A_ENVOYER.txt, poser les identifiants et les volumes de SONS.md, brancher le tir (fin de SONS.md).
- Vérifier le tir avec la vraie détonation : ici elle a été remplacée par un coup de feu fabriqué.
