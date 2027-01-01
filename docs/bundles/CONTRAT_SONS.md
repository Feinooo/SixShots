# Contrat des sons : les 3 Sheriffs des bundles

Un agent par Sheriff. À lire d'abord : [DIRECTION_ARTISTIQUE.md](DIRECTION_ARTISTIQUE.md) (§0, ta partie : gestes, finisher, sons), puis `docs/moustique/CONTRAT_SONS.md` : **ses §1 (outils, niveaux), §4
(livraison) et §5 (auto-critique) s'appliquent ici**, sauf le test « moustique agaçant ».

- **Le Sheriff est de la même famille que le couteau** : pars de ses sons et de son script (`audio/couteaux/<monarch | bigcatch | lasttrain>/*_sons.py` et `SONS.md`). Mêmes bois, mêmes métaux, mêmes notes. Un joueur qui a
  la paire doit entendre un seul atelier.
- Tout est **fait maison** (synthèse numpy). Aucun enregistrement, aucune mélodie connue, rien qui rappelle un autre jeu.
- La détonation du tir est un son sous licence déjà dans le jeu, choisi par le pilote : tu fais la **couche** qui se pose dessous (≈ -8 dB) et la mécanique. Le tir doit garder du punch, et ne jamais fatiguer : on l'entend cent fois par partie.
- **Aucun bruit tenu** qui couvrirait des pas : rien de plus de 0,6 s entre 100 et 500 Hz à fort niveau hors du finisher.
- Le pilote fait les envois, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS (secondes ; à ±10 ms)

Dossiers : `audio/bundles/wingbeat/` (`SW_`), `audio/bundles/bigcatch/` (`SB_`), `audio/bundles/lasttrain/` (`SL_`).

### Communs aux trois (mêmes moments, couleurs différentes)

| Fichier | Durée | Moments |
|---|---|---|
| `xx_Tir_Couche` | 0,60 | 0,000 attaque franche ; la signature du skin dans les 120 premières ms ; queue courte et grave, rien après 0,45 |
| `xx_Tir_Meca` | 0,20 | 0,000 mécanique ; 0,120 le chien se réarme |
| `xx_Vide` | 0,32 | 0,000 clic sec ; 0,05 à 0,15 un rien qui rappelle le skin |
| `xx_Sortie` | 0,85 | voir la table des gestes ; **0,40 calée en main**, le moment fort ; 0,588 chien armé |
| `xx_Recharge` | 2,00 | 0,10 loquet, le barillet bascule ; 0,36 à 0,60 six douilles ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 six cartouches ; **1,36 le barillet se referme** ; 1,80 chien armé |

### WINGBEAT (`SW_`)

- `SW_Tir_Couche` : le battement d'ailes de l'arme : un « flap » sec et soyeux (bruit 1,5 à 5 kHz, 60 ms) sur un petit coup de bois grave.
- `SW_Sortie` : 0,16 et 0,28 deux petits battements ; **0,40 CLAC d'ouverture** (celui du couteau) ; 0,47 à 0,62 froissement.
- `SW_Recharge` : 0,10 froissement des ailes qui se lèvent ; 0,80 à 1,30 une note de bois et de verre par cartouche (ré, mi, fa dièse, la, si, ré) ; 1,40 à 1,60 un battement lent.
- `SW_Inspect` (4,60) : 0,20 on lève ; 0,55 à 1,05 les ailes montent (soie) ; 1,05 clac feutré : fermées ; 1,20 et 1,38 deux frémissements ; **1,60 CLAC clair**, elles s'ouvrent, accord de verre très doux ; 1,95 et 2,35 deux
  battements lents ; 2,60 à 3,20 souffle du tour, 3,20 paume ; 3,45 à 3,80 six crans du barillet qui ralentissent ; **4,00 clac feutré** ; 4,30 calée.
- `SW_Attente_Visite` (2,40) : 0,30 à 0,90 trois battements minuscules qui approchent ; 0,95 il se pose ; 1,20 l'arme répond, plus grave ; 1,45 il bat une fois ; 1,70 à 2,00 il s'en va.
- `SW_Attente_Soleil` (2,20) : 0,20 à 0,90 soie lente ; 1,50 à 1,90 elle se referme, tic.
- `SW_Kill_1` à `_5` (0,6 / 0,7 / 0,8 / 1,0 / 1,6) : 0,000 = le kill. Les notes du couteau (1 à 5 notes qui montent), chacune sur un battement. La 5e : toutes les notes, un grand « flap » et un accord qui s'ouvre.
- `SW_Finisher` (2,80) : METAMORPHOSIS : 0,08 à 0,50 fil de soie qui s'enroule (frottement qui monte) ; **0,30, 0,42, 0,54 trois CLACs** d'émail et de métal, de plus en plus graves ; 0,54 à 1,05 presque le silence ; **0,80 et 0,92 « toc toc »** de dedans, mat ; **1,05 la coque se
  fend** (émail, clair) ; 1,10 à 1,55 éclats qui tombent en poussière ; **1,38 FLAP** ; 1,80 et 1,97 deux battements maladroits ; **2,12 un battement énorme**, grave et rond ; 2,15 à 2,40 souffle qui monte ; 2,40 écailles qui tintent jusqu'à 2,80.

### BIG CATCH (`SB_`)

- `SB_Tir_Couche` : le « **pop** » creux et rond d'un leurre de surface (180 à 420 Hz qui montent, 45 ms), puis la mâchoire de bois verni qui se referme à 0,09.
- `SB_Sortie` : 0,05 à 0,36 frétillement (trois petits battements humides, sans excès) ; **0,40 la mâchoire claque** ; 0,46 nageoires.
- `SB_Recharge` : un clic de moulinet par cartouche ; **1,36 tout se referme**, bois et acier ensemble ; 1,45 à 1,70 le moulinet file et ralentit.
- `SB_Inspect` (4,40) : 0,20 on lève ; 0,45 à 1,60 il nage : trois glissements d'eau très légers ; **2,05 et 2,25 clac, clac** ; 2,45 à 3,10 souffle du tour, l'anneau qui glisse ; 3,10 arrêt net ; 3,25 à 3,75 moulinet qui ralentit ; 4,05 calée.
- `SB_Attente_Bulle` (2,00) : 0,30 la gueule s'ouvre ; **0,95 « ploc »**. `SB_Attente_Sursaut` (1,60) : 0,60 à 0,90 trois secousses de bois sec.
- `SB_Kill_1` à `_5` (0,5 / 0,5 / 0,6 / 0,7 / 1,1) : plus simples que ceux d'un LEGENDARY : un « pop » et 1 à 5 clics de moulinet qui montent ; le 5e finit par un « ploc » plein.
- `SB_Finisher` (2,00) : GULP : 0,00 à 0,40 l'eau s'ouvre (cercles, graves ronds) ; **0,45 il jaillit** (gerbe) ; **0,70 CLAC** de bois géant, creux ; 0,82 et 0,95 deux petits coups sourds du dedans ; **1,10 PLOC** énorme et rond, gouttes jusqu'à 1,45 ; 1,50 bulle qui monte ; **1,70 elle
  éclate** : un petit rot comique, très court.

### LAST TRAIN (`SL_`)

- `SL_Tir_Couche` : un « tchouf » très court sous un coup de fonte (120 Hz, tintement à 640 Hz). Lourd, sec.
- `SL_Sortie` : 0,05 à 0,38 roues qui cliquettent ; **0,40 choc de fonte** ; 0,42 bouffée ; 0,50 à 0,66 frein doux.
- `SL_Recharge` : 0,36 à 0,60 douilles lourdes ; 0,80 à 1,30 six **pelletées** de charbon courtes, chacune attise le feu un peu plus ; **1,36 CLAC** de porte de foyer ; 1,42 et 1,60 deux « tchouf ».
- `SL_Inspect` (4,80) : 0,20 on lève ; 0,50 rails qui chantent à peine ; **0,70, 1,00, 1,24, 1,42, 1,57 cinq « tchouf »** ; 1,57 à 2,20 régime, roulement léger et rythmé ; 2,20 à 2,60 frein (sous 3 kHz) ; 2,80 à 3,40 souffle du tour ; 3,40 paume ; 3,65 levier, 3,70 à 3,90 jet de vapeur ; 4,35 calée.
- `SL_Attente_Soupape` (1,80) : 0,30 à 0,90 tension (métal qui chante à peine) ; **0,90 pschit** de 0,18 s ; 1,15 retombée. `SL_Attente_Gare` (2,40) : **0,45 une note de cloche de gare**, lointaine ; 1,20 et 1,55 deux crans de roue.
- `SL_Kill_1` à `_5` (0,5 / 0,6 / 0,7 / 0,9 / 1,8) : 1 à 4 « tchouf » rapides, de plus en plus aigus ; le 5e : les mêmes, un coup de fonte énorme et le **sifflet** (587 et 740 Hz), court et proche.
- `SL_Finisher` (2,30) : ONE WAY TICKET : **0,18, 0,32, 0,46 trois « tac »** de distributeur, de plus en plus hauts ; **0,62 le coup de tampon** (gros, mat, papier et bois) ; 1,05 à 1,20 ressort de la pince ; **1,25 CLAC** de pince de contrôleur, net, métallique, plaisant ; 1,28 confettis ; 1,40 cloche,
  une note ; 1,45 à 1,95 un train invisible passe (souffle et rythme, de gauche à droite en intensité) ; fin 2,30.
- `SL_Finisher_Special` (3,90) : NIGHT EXPRESS : 0,25 à 0,95 rails qui montent en chantant, une traverse de bois après l'autre, de plus en plus aiguës ; 0,90 à 1,35 le **sifflet** au loin puis plus près ; 1,10 à 2,00 la locomotive monte en tournant (« tchouf » réguliers, de plus en plus rapides, doux) ;
  **2,00 « ding ding »**, à bord ; 2,00 à 3,10 elle s'éloigne vers le ciel, de plus en plus fine ; silence ; **3,15 une seule note de verre** : l'étoile ; fin 3,90.

## Ce que tu livres

Les `.wav`, un `.png` par son, le script `*_sons.py` (relançable, un son à la fois), `SONS.md` (moments MESURÉS face aux moments demandés, crête, RMS, niveau de référence), `contacts.json`
(`{ "SW_Sortie": [0.16, 0.28, 0.40, 0.588], ... }` : les instants forts de chaque son, mesurés), `COMPTE_RENDU.md` (15 lignes au plus), `JOURNAL.md`. N'écris que dans ton dossier. Rien de payant, rien de téléchargé.
Une génération complète doit rester sous une minute : lance les sons en parallèle.
