# Contrat des sons : Sheriff « CURSED TREASURE » (id `Pirate`)

À lire d'abord : `docs/pirate/DIRECTION_ARTISTIQUE.md` (§6 gestes, §7 univers sonore, §8 finisher), l'ANNEXE (§5 Sons) et la section M du prompt
(`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_retours_pirate.md`). Livraison modèle : `audio/moustique/` et
`docs/moustique/CONTRAT_SONS.md` : **ses §1 (outils, niveaux), §4 (livraison) et §5 (auto-critique) s'appliquent ici** (dossier `audio/pirate/`, script
`pirate_sons.py`, préfixe `PI_`), sauf le test « moustique agaçant ». Tous les sons sont **faits maison** (synthèse numpy), aucun
enregistrement, aucune mélodie connue. **Personne d'autre que le pilote ne touche au code, à Studio ni à git.**

## 1. Couleurs sonores

- **Pièce d'or** : tintement **rond, chaud et mat** (partiels inharmoniques graves, 900-3 800 Hz, amorti en 0,15-0,45 s), une vraie masse ; jamais le
  « ding » aigu d'une caisse enregistreuse ni celui des pièces du jeu (lis `SONS.piece*` dans `src/StarterPlayerScripts/ArenaJeu.client.lua`, à ne pas imiter).
- **Mécanique de capitaine** : clics de platine à silex, lourds, huilés, en deux temps ; **fonte** qui résonne court ; **bois de coque** qui craque
  (grincement grave 90-400 Hz, granulaire, bref) ; **volet de sabord** (petit choc de bois + charnière).
- **Malédiction** : souffle grave venu d'une cale (60-220 Hz, bruit filtré, respiration), scintillement turquoise discret (verre soufflé, 1-3 kHz, très bas niveau).
- Ré dorien grave (ré, mi, fa, sol, la, si, do). Le 5e kill et le couvercle du coffre se posent sur ré - la.
- **Jamais** : mer ou vent en continu, mouette, accordéon, violon, chant, rire, voix, cloche, chœur, basse de dubstep. Rien qui ressemble au
  Kraken (sonar, bulles), au Requiem (cloche) ou au Reckoning (maillet, orgue).
- Aucun son ne masque des pas : pas de couche tenue de plus de 0,6 s entre 100 et 500 Hz à fort niveau hors du finisher.

## 2. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS (secondes ; à ±10 ms)

| Fichier | Durée | Moments |
|---|---|---|
| `PI_Tir_Couche.wav` | 0,70 | 0,000 coup de poudre ancien : silex qui claque + grave court de petit canon ; 0,03-0,35 queue de fonte et de bois ; se pose **sous** une détonation (≈ -8 dB) |
| `PI_Tir_Meca.wav` | 0,20 | 0,000 mécanique lourde ; 0,120 le chien se réarme (deux temps) |
| `PI_Vide.wav` | 0,32 | 0,000 le silex tombe à sec ; 0,05 étincelle maigre |
| `PI_Sortie.wav` | 0,85 | 0,00-0,34 cuir et métal qui montent ; 0,40 calée en main (choc plein, bois + fonte) ; 0,44-0,70 le silex prend, l'énergie file ; 0,50 chien armé |
| `PI_Recharge.wav` | 2,00 | 0,10 loquet, le barillet bascule ; 0,36-0,60 six douilles noircies tombent et se défont en poussière ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 une pièce d'or entre dans une chambre (un degré plus haut à chaque fois) ; 1,36 CLAC, le barillet se referme ; 1,50-1,72 le silex se ranime ; 1,80 chien armé ; 1,88 choc sourd de coque : prêt |
| `PI_Inspect.wav` | 4,60 | 0,00-0,40 on lève l'arme ; 0,45-1,05 le barillet fait un tour, 6 crans qui ralentissent, une pièce tinte à chacun ; 1,20 / 1,30 / 1,40 / 1,50 / 1,60 cinq volets de sabord s'ouvrent ; 1,20-1,75 l'énergie remonte ; **1,95 une pièce saute** (chiquenaude claire) ; 1,95-2,60 elle tourne en l'air (battement qui accélère puis ralentit) ; **2,65 elle touche le canon** et devient poussière ; 3,00-3,55 un tour autour du doigt (souffle rond, un cran au milieu) ; 3,55 retour dans la paume ; 3,70-4,05 souffle de la malédiction ; 4,05 les cinq volets claquent ensemble ; 4,25 calée |
| `PI_Attente_Piece.wav` | 2,40 | 0,30-1,50 une pièce roule sur le métal (de près à loin, irrégulière) ; 1,55 elle hésite et bascule ; 1,70 poussière ; 2,05 calée |
| `PI_Attente_Navire.wav` | 2,60 | 0,40-1,50 la coque craque (deux ou trois grincements espacés) ; 0,70 / 1,05 deux volets battent ; 1,30 / 1,45 le silex crépite ; 1,50-2,00 l'énergie passe ; 2,30 calée |
| `PI_Kill_1.wav` … `PI_Kill_5.wav` | 0,7 / 0,8 / 1,0 / 1,3 / 2,2 | 0,000 = le kill, attaque franche. 1 : une pièce, lourde. 2 : deux pièces + un volet qui s'ouvre. 3 : trois pièces qui montent, craquement bref, premier souffle. 4 : poignée de pièces, volets, grave de coque. 5 : **LE TRÉSOR** : bordée (grave de canon miniature à 0,00 et 0,12), cascade de pièces (0,15-1,1), accord ré - la, souffle qui se retire : le plus fort et le plus riche. Chacun se reconnaît seul, l'intensité monte vraiment |
| `PI_Finisher.wav` | 3,00 | « THE CAPTAIN'S DUE » : 0,00 le doublon claque et tinte ; 0,08-0,75 l'or gagne le corps (métal qui se tend, étincelles) ; 0,40-0,85 une aiguille qui tourne puis s'arrête (petits crans) ; 0,70-1,10 le coffre s'ouvre (bois, ferrures), souffle du Capitaine ; 1,30-1,58 le poing se ferme, la statue se fissure ; **1,60 elle éclate en pièces** ; 1,60-2,10 pluie de pièces qui tombent dans le coffre ; 2,12-2,19 presque le silence ; **2,20 le couvercle CLAQUE** (bois massif, fer, grave ré - la) + serrure à 2,28 ; 2,30-3,00 poussière d'or qui s'éteint |

Pas de deuxième finisher : le skin est LEGENDARY. Livre les 14 `.wav`, leurs `.png`, `SONS.md`, `COMPTE_RENDU.md`, `JOURNAL.md`.
