# Contrat des sons : Sheriff « MOSQUITO »

À lire avec `docs/moustique/DIRECTION_ARTISTIQUE.md` (§3 ce qu'il ne faut pas rappeler, §6 gestes, §7 univers sonore, §8 finishers) et le
§6 de l'annexe du prompt (cahier des charges du user, il fait foi). Tous les sons sont **faits maison** (synthèse numpy, aucun
enregistrement, aucun son tiré d'un clip, d'un jeu ou d'un artiste, aucune mélodie connue). La détonation du tir est un son sous
licence choisi par le pilote : tu fais ce qui se pose dessus. Le pilote fait les envois, le code et les tests. **Personne d'autre ne
touche au code, à Studio ni à git.**

## 1. Outils (à lire et réutiliser, sans les modifier)

- `audio/watergun_sons.py` (boîte à outils : synthèse, réverbération, mastering, écriture WAV + PNG), `audio/dawnlotus/dawnlotus_sons.py`
  et `audio/reckoning/reckoning_sons.py` (mêmes livraisons, même format).
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I <script>`.
- Niveaux : mesure les WAV du même rôle dans `audio/dawnlotus`, `audio/watergun`, `audio/reckoning` et vise le même niveau rôle par
  rôle (±1,5 dB) ; kills et finishers **un poil sous** ceux du Reckoning. Crête ≤ -1 dBFS.
- Rien qui siffle au-dessus de ~10 kHz (Roblox compresse), attaques nettes, pas de clic numérique au début ni à la fin.

## 2. Couleurs sonores

- **Battement d'ailes** : souffle feutré modulé en amplitude à 45-110 Hz, corps grave et soyeux (200-900 Hz), jamais un son tenu et
  pur entre 300 et 800 Hz (le « bzzz » qui agace). Chaque battement dure **moins de 0,5 s**, avec une montée et une chute.
- **Verre** : ampoules fines qui tintent court et mat ; **liquide** : sérum qui monte dans un tube fin (glissando de résonance vers le
  haut), jamais un bruit de bouche, de paille ou de succion.
- **Cœur** : double coup sourd à 45-60 Hz. **Métal** : clics de haute horlogerie, courts, précis. **Aiguille** : lame fine qui glisse.
- **Essaim** : nuée légère, granulaire, espacée (on entend des individus), jamais une ruche.
- Si bémol phrygien (si b, do b, ré b, mi b, fa, sol b, la b). Le 5e kill et les deux éclatements se résolvent sur la quinte si b - fa.
- **Jamais** : bourdonnement continu, cloche, chœur d'église, cuivres, harpe, guitare, basse de dubstep, cri d'insecte réaliste.

## 3. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS (secondes ; à ±10 ms)

| Fichier | Durée | Moments |
|---|---|---|
| `MQ_Tir_Couche.wav` | 0,70 | 0,000 dard qui frappe : claquement sec et fin + impact grave court ; 0,02-0,12 éclat de verre très bref ; 0,05-0,30 froissement d'ailes grave qui retombe ; se pose **sous** une détonation (≈ -8 dB), ne la salit pas |
| `MQ_Tir_Meca.wav` | 0,20 | 0,000 mécanique fine et précise ; 0,120 le chien se réarme |
| `MQ_Vide.wav` | 0,32 | 0,000 clic sec et creux ; 0,06 verre vide qui tinte à peine |
| `MQ_Sortie.wav` | 0,85 | 0,00-0,34 glissement souple qui arrive (air et soie, courbe en S) ; 0,40 calée en main (choc plein, court) ; 0,42-0,66 ailes qui s'ouvrent et se ferment (un seul souffle) ; 0,50 chien armé |
| `MQ_Recharge.wav` | 2,00 | 0,10 loquet fin, le barillet bascule ; 0,36-0,60 les douilles s'évaporent (brume, verre fin) ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 une ampoule se remplit (perle de sérum qui monte + tintement mat, un degré plus haut à chaque fois) ; 1,36 le barillet se referme (CLAC net) ; 1,50-1,72 frisson d'ailes ; 1,80 chien armé ; 1,88 un battement de cœur : prêt |
| `MQ_Inspect.wav` | 4,40 | 0,00-0,40 on lève l'arme (soie, métal) ; 0,45-1,05 le barillet fait un tour : 6 crans doux qui ralentissent, une ampoule tinte à chacun ; 1,20-1,50 **les ailes se déploient** (grand souffle soyeux + accord de verre qui s'ouvre) ; 1,30-3,40 deux ou trois petits passages d'insectes, très légers et espacés ; 2,05 elles se recouchent ; 2,20-2,80 la gorgée remonte le canon (tube de lumière) ; 3,05-3,55 un tour autour du doigt (souffle rond, un cran de métal au milieu) ; 3,55 l'arme revient dans la paume ; 3,75-3,95 dernier frisson ; 4,05 calée |
| `MQ_Attente_Toilette.wav` | 2,30 | 0,35-0,90 pattes qui se frottent (chitine fine, petits grains secs) ; 1,10-1,30 et 1,55-1,80 deux frissons d'ailes ; 2,00 calée |
| `MQ_Attente_Visiteuse.wav` | 2,60 | 0,20-0,85 un insecte approche (très léger, de loin à près) ; 0,90 il se pose (tac de verre) ; 1,20-1,40 il bat des ailes ; 1,45-1,70 l'arme répond, plus grave ; 2,00-2,35 il se dissout en étincelle |
| `MQ_Kill_1.wav` … `MQ_Kill_5.wav` | 0,7 / 0,8 / 1,0 / 1,3 / 2,2 | 0,000 = le kill, attaque franche. 1 : dard + une gorgée brève qui monte. 2 : dard, gorgée plus longue, un frisson d'ailes. 3 : dard, deux tintements, gorgée, premier battement de cœur. 4 : dard, trois tintements qui montent, frisson large, deux battements. 5 : **GORGÉE PLEINE** : dard énorme, montée de sérum, ailes qui s'ouvrent en grand (0,18), cœur puissant (0,45 et 0,62), accord de verre et d'ailes sur si b - fa : le plus fort et le plus riche. Chacun se reconnaît seul, l'intensité monte vraiment |
| `MQ_Finisher.wav` | 2,60 | « LAST BITE » : 0,00 piqûre nette + souffle coupé ; 0,10-0,90 l'essaim arrive en spirale (passages individuels), une douzaine de petits tacs de plus en plus serrés ; 0,90-1,55 ils boivent : sérum qui monte ; cœur à 1,15 et 1,40 ; 1,55-1,65 aspiration, presque le silence ; **1,65 éclatement** (verre, grave court, grand froissement) ; 1,65-2,60 la nuée s'éloigne |
| `MQ_Finisher_Special.wav` | 3,80 | « THE QUEEN » : 0,00-0,55 l'essaim se rassemble (grave qui enfle, soie immense) ; 0,60 / 0,70 / 0,80 / 0,90 / 1,00 / 1,10 ses 6 pattes se posent (pointes de verre et d'acier, lourdes et fines) ; 1,25 l'aiguille de lumière (lame claire) ; 1,40 / 1,75 / 2,10 trois gorgées, chacune plus profonde, un battement de cœur sur chacune ; 2,40-2,55 **vrai silence** (≤ -45 dBFS) ; **2,55 un battement d'ailes** gigantesque et éclatement (quinte si b - fa, grave plein) ; 2,60-3,80 la nuée monte et s'éteint |

## 4. Livraison (dans `audio/moustique/`, nulle part ailleurs)

1. `moustique_sons.py` : génère tout (`python -I moustique_sons.py [noms...]`), une graine par élément ;
2. les 15 `.wav` + un `.png` chacun (enveloppe et spectrogramme) ;
3. `SONS.md` : durée, instants MESURÉS comparés aux moments demandés, crête, RMS, référence de niveau ;
4. `COMPTE_RENDU.md` (15 lignes max) et `JOURNAL.md` (pour reprendre).

## 5. Auto-critique (au moins 3 tours)

Tu ne peux pas écouter : juge sur les mesures et les spectrogrammes. Moments à ±10 ms, niveaux, fondus, aigus ; aucun son tenu plus de
0,5 s entre 300 et 800 Hz qui dépasse le reste de plus de 6 dB (mesure-le : c'est le test « moustique agaçant ») ; la série de kills
monte (crête, RMS, richesse) ; les notes sont justes ; le tir garde du punch. Compare tes spectres à ceux du Dawnlotus, du Requiem et du
Reckoning : on ne doit pas les confondre. Aucun fichier modifié hors de `audio/moustique/`. Pas de Studio, pas d'envoi, pas de `git`.
Lance les générations de plusieurs fichiers en parallèle quand tu peux.
