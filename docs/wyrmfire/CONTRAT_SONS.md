# Contrat des sons : Sheriff « WYRMFIRE » (le revolver dragon)

À lire avec `docs/wyrmfire/DIRECTION_ARTISTIQUE.md` (§0 la règle d'or, §4 univers sonore). Tous les sons sont **faits
maison** (synthèse numpy, aucun enregistrement, aucun son extrait d'un clip, d'un jeu ou d'un artiste). La détonation
du tir, elle, est un son sous licence du Creator Store choisi par le pilote : tu fais la **couche de feu** qui se
pose dessus.

Le pilote fait les uploads, le code et les tests en jeu. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Outils existants (à réutiliser, sans les modifier)

- `audio/watergun_sons.py` : boîte à outils (synthèse, réverbération, mastering, écriture WAV + PNG enveloppe /
  spectrogramme). `audio/basique_sons.py`, `audio/couteau_baril_sons.py` et `audio/hollyquill/hollyquill_sons.py`
  montrent comment l'importer et faire des timbres crédibles (attaque de bruit très courte, modes inharmoniques
  amortis, « masse » grave). Lis-les pour la TECHNIQUE ; le Wyrmfire ne doit RIEN reprendre du caractère du
  Hollyquill (pas de grelots, de carillon, de boîte à musique, de glockenspiel, de neige, de glace).
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I <script>`.
- Références de niveau (crête, RMS) : `audio/watergun/WG_*.wav`, `audio/basique/*.wav`, `audio/hollyquill/HQ_*.wav`
  (mêmes rôles : sortie, recharge, inspection, kills, finisher). Mesure-les et vise le même niveau (±1,5 dB) rôle par
  rôle, en restant **un poil sous le Hollyquill** pour les kills et les finishers (le bundle de Noël reste au-dessus) ;
  le palier des 5 kills et le finisher spécial un peu au-dessus de tes autres sons (+1 à +2 dB), jamais saturés
  (crête ≤ -1 dBFS).
- Rien qui siffle au-dessus de ~10 kHz (Roblox compresse) ; attaques nettes (lisibles en jeu). Le feu = bruit filtré
  qui gronde (bas-médium) + crépitements (petits clics aléatoires) ; le dragon = grave (40-180 Hz) avec formants, sous
  -harmoniques et un peu de rugosité ; la forge = modes inharmoniques métalliques ; la vapeur = bruit large qui siffle
  doucement (coupé au-dessus de 9 kHz).

## 2. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS

Les moments sont en secondes depuis le début de l'action en jeu : le code des animations est écrit sur ces moments,
chaque bruit doit tomber pile dessus (mesure les transitoires dans `SONS.md`, à ±10 ms).

| Fichier | Durée | Moments |
|---|---|---|
| `WF_Tir_Couche.wav` | ~0,9 s | 0,000 : couche de feu du coup de feu : « FWOOMP » d'embrasement (souffle grave qui s'ouvre) + crépitement de braises qui retombe + petite queue de grognement ; doit rester SOUS une détonation (≈ -8 dB sous une détonation normalisée) mais donner le caractère |
| `WF_Tir_Meca.wav` | ~0,20 s | 0,000 : le chien s'abat + le barillet indexe (mécanique lourde, sèche) ; 0,110 : la mâchoire se referme (claquement os / métal) |
| `WF_Vide.wav` | ~0,35 s | 0,000 : tir à vide (clic sec) ; 0,03-0,30 : la gueule crachote (petit « pff » étouffé + 2-3 braises qui pètent) |
| `WF_Sortie.wav` | 0,85 s | 0,00-0,26 le dragon se réveille : inspiration grave qui monte + raclement d'écailles ; 0,28 il FRAPPE : « fwoomp » de flammes + rugissement court (sommet 0,30) ; 0,40 il se cale dans la main : CLAC de mâchoire + claque de la crosse ; 0,48 chien armé (clic) ; 0,50-0,80 la lave chauffe (crépitement qui gonfle puis retombe en petit sifflement) |
| `WF_Recharge.wav` | 2,00 s | 0,10 loquet + le barillet bascule (clic + glissé métallique) ; 0,36 la tige pousse les douilles (cliquetis de laiton) + sifflement de vapeur (douilles brûlantes) ; 0,40-0,75 les 6 douilles tombent (tintements légers, chacune avec un petit grésillement) ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 une cartouche rentre (clic net + petit « tic » de braise, qui montent sur une gamme sombre) ; 1,36 le barillet se referme (CLAC) ; 1,46 la gueule s'ouvre (grincement de mâchoire) ; 1,48-1,72 le dragon EXPIRE la chaleur : grand jet de vapeur (sifflement qui part fort et retombe) + grognement grave ; 1,74 la gueule se referme (clac doux) ; 1,80 chien armé (clic) ; 1,86 « prêt » : grondement grave discret + crépitement |
| `WF_Inspect.wav` | 3,40 s | 0,00-0,30 on lève l'arme et on tourne la tête du dragon vers soi (souffle + écailles) ; 0,40 les yeux s'allument (deux petits « fff » d'embrasement + début de grognement) ; 0,55 la gueule s'ouvre lentement (grincement de mâchoire, 0,55-0,80) ; 0,70-1,30 le dragon EXPIRE : fumée + petite flamme (long souffle chaud qui gronde) ; 1,40 la gueule claque (CLAC) ; 1,60-1,85 on tourne l'arme pour montrer le flanc (souffle) ; 2,00 et 2,35 deux BATTEMENTS de cœur (THUMP-thump grave, la lave pulse : crépitement qui gonfle à chaque battement) ; 2,70-2,85 coup de poignet vers le bas pour secouer les braises (souffle + gerbe d'étincelles qui crépite à 2,80) ; 3,05 retour en main (clac) + petite traîne de braises |
| `WF_Attente_Fume.wav` | 1,60 s | geste d'attente « le dragon fume » : 0,10-0,60 inspiration grave qui monte ; 0,70-1,30 fumée par les naseaux (expiration douce, souffle + 2-3 braises qui pètent) ; 1,40 petit grognement de fin |
| `WF_Attente_Croc.wav` | 1,20 s | geste d'attente « le dragon claque des mâchoires » : 0,25 CLAC n°1 + étincelles ; 0,55 CLAC n°2 (plus fort) + étincelles ; 0,60-1,00 grognement court qui retombe |
| `WF_Kill_1.wav` … `WF_Kill_5.wav` | 0,7 / 0,8 / 1,0 / 1,2 / 1,8 s | 0,000 = le kill. Série qui MONTE comme une forge qui s'emballe : 1 = un coup d'enclume brillant + gerbe de braises ; 2 = deux coups (enclume + tambour grave) ; 3 = trois coups + souffle de feu ; 4 = quatre coups qui accélèrent (tambours de guerre) + grognement + rugissement de flammes ; 5 = **WYRM** : rugissement de dragon + gong + grande explosion de feu + tambour, le plus fort. Chaque son doit se reconnaître seul (au-delà de 5, le jeu rejoue le 5 un peu plus aigu) |
| `WF_Finisher.wav` | 2,60 s | « INCINÉRATION » : 0,00 embrasement (fwoomp + grésillement) ; 0,05-0,80 le feu court sur tout le corps (rugissement de flammes qui monte) ; 0,85 le corps se fige en charbon (craquement sec de pierre / charbon) ; 0,85-1,45 fentes de lave qui crépitent, petits « tic » de métal qui refroidit, grondement grave ; 1,50 il S'EFFONDRE en cendres (craquement friable + coup sourd + souffle) ; 1,50-2,60 les braises s'envolent (crépitement qui s'éteint, vent léger) |
| `WF_Finisher_Special.wav` | 3,60 s | « WYRM'S MAW » (5 kills et plus) : 0,00 le sol se fend (BOUM grave + roche qui craque) ; 0,00-0,50 la lave bouillonne en cercle (grondement + bulles) ; 0,50-1,10 la tête de feu jaillit du sol (rugissement de flammes qui monte + débris de roche) ; 1,20 / 1,40 / 1,60 trois coups de tambour de guerre ; 1,80 RUGISSEMENT du dragon (le sommet) ; 2,25 CHOMP : les mâchoires se referment (énorme claquement + boum) ; 2,40 la tête éclate en colonne de feu (explosion de flammes) ; 2,40-3,60 le feu retombe, pluie de cendres (crépitement + vent qui s'éteignent) |

## 3. Ce que tu livres (dans `audio/wyrmfire/`, et nulle part ailleurs)

1. `wyrmfire_sons.py` : génère tout (`python -I wyrmfire_sons.py [noms...]`), une graine par élément ;
2. les `.wav` ci-dessus + un `.png` par son (enveloppe + spectrogramme, comme les outils existants) ;
3. `SONS.md` : pour chaque son, durée, instants MESURÉS des transitoires (comparés aux moments demandés), crête, RMS,
   et la référence de niveau utilisée ;
4. `COMPTE_RENDU.md` (15 lignes max) : intention, comment chaque son a été construit, ce qui a été corrigé.

## 4. Auto-critique (au moins 2 itérations)

Tu ne peux pas écouter : juge sur les mesures et les spectrogrammes. Vérifie : moments à ±10 ms, niveaux par
rapport aux références, pas de clic numérique en début / fin (fondus), pas de sifflement aigu, une attaque nette sur
chaque événement, la série de kills qui monte vraiment (crête, RMS, richesse spectrale), le tir pas « jouet », le
rugissement crédible (pas un bourdonnement de moteur), le feu qui gronde (pas un simple bruit blanc).
Ne modifie aucun fichier hors de `audio/wyrmfire/`. Pas de Studio, pas d'upload, pas de `git`.
