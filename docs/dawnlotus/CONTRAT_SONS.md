# Contrat des sons : Sheriff « DAWNLOTUS »

À lire avec `docs/dawnlotus/DIRECTION_ARTISTIQUE.md` (§2 ce qu'il ne faut pas rappeler, §6 univers sonore, §8 finishers).
Tous les sons sont **faits maison** (synthèse numpy, aucun enregistrement, aucun son tiré d'un clip, d'un jeu ou d'un
artiste, aucune mélodie connue). La détonation du tir est un son sous licence choisi par le pilote : tu fais ce qui se pose
dessus. Le pilote fait les envois, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Outils (à lire et réutiliser, sans les modifier)

- `audio/watergun_sons.py` : boîte à outils (synthèse, réverbération, mastering, écriture WAV + PNG). Voir aussi
  `audio/wyrmfire/wyrmfire_sons.py`, `audio/requiem/requiem_sons.py`, `audio/epic_v2/` (dont Kitsune et Seraph : **à ne pas
  rappeler**), `audio/hollyquill/`.
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I <script>`.
- Niveaux : mesure les WAV du même rôle dans `audio/wyrmfire`, `audio/watergun`, `audio/requiem` et vise le même niveau rôle
  par rôle (±1,5 dB) ; reste **un poil sous le Hollyquill** pour les kills et les finishers. Crête ≤ -1 dBFS.
- Rien qui siffle au-dessus de ~10 kHz (Roblox compresse), attaques nettes, pas de clic numérique au début ni à la fin.

## 2. Couleurs sonores

Goutte dans une jarre (*suikinkutsu* : attaque liquide, hauteur qui monte un peu, résonance ronde), cordes pincées de
cithare (Karplus-Strong soigné : attaque de plectre, corps en bois, léger glissé), flûte de bambou (souffle + son, vibrato
lent), bol chantant (partiels battants, attaque douce), pétales (froissement soyeux, bande 1,5-6 kHz, jamais du papier sec),
eau (éclaboussures, remous), souffle grave d'éclosion (« whoomp » rond). Pentatonique majeure de ré. **Jamais** de
clochettes, carillon, boîte à musique, harpe, claves de bois japonaises ni gamme Hirajoshi.

## 3. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS (secondes ; à ±10 ms)

| Fichier | Durée | Moments |
|---|---|---|
| `DL_Tir_Couche.wav` | 0,90 | 0,000 : « fwip » de pétales projetés + goutte grave percutante + corde pincée très courte (la) ; queue d'eau légère ; se pose **sous** une détonation (≈ -8 dB) mais donne le caractère |
| `DL_Tir_Meca.wav` | 0,20 | 0,000 chien + index du barillet, mécanique précise et soyeuse ; 0,120 le bouton de la bouche se referme (petit « tup » doux) |
| `DL_Vide.wav` | 0,35 | 0,000 clic sec ; 0,06 une seule goutte triste, étouffée |
| `DL_Sortie.wav` | 0,85 | 0,00-0,28 l'arme sort de l'eau (remous qui monte) ; 0,34 froissement ; 0,40 calée en main (clac doux et plein) ; 0,46 / 0,54 / 0,62 le lotus s'ouvre (3 notes qui montent + pétales) ; 0,50 chien armé (clic) ; queue de goutte |
| `DL_Recharge.wav` | 2,00 | 0,10 loquet, le barillet bascule ; 0,36 les graines tirées s'envolent en pétales (souffle + froissement jusqu'à 0,70) ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 une graine tombe dans son alvéole (goutte + clic net, qui montent dans la gamme) ; 1,36 le barillet se referme (CLAC plein) + bol très léger ; 1,50-1,72 le lotus se referme puis se rouvre (pétales) ; 1,80 chien armé (clic) ; 1,88 petite goutte « prêt » |
| `DL_Inspect.wav` | 4,20 | une **petite musique zen** sur toute la durée (cithare, 8-10 notes espacées, flûte par-dessus à partir de 2,2) ; 0,00-0,45 on lève l'arme (étoffe) ; 0,50-1,10 le lotus s'ouvre, 6 pétales (un froissement + une note toutes les 0,12) ; 1,20 grosse goutte, première onde (bol) ; 1,75 deuxième goutte, plus petite ; 2,15-2,45 on tourne l'arme (souffle) ; 2,60 la bouche s'ouvre ; 2,75-3,20 un souffle emporte des pétales (vent + flûte) ; 3,45-3,70 le lotus se replie ; 3,85 calée en main (clac doux) |
| `DL_Attente_Libellule.wav` | 2,60 | 0,00-0,70 la libellule arrive (vrombissement d'ailes minuscule et doux, qui s'approche) ; 0,70 elle se pose (petite goutte) ; 1,20 / 1,45 deux frémissements d'ailes ; 1,90-2,50 elle repart |
| `DL_Attente_Rosee.wav` | 1,80 | 0,35 et 0,85 la goutte roule (petit glissé liquide) ; 1,20 elle tombe : « ploc » résonant et onde ; 1,30-1,60 les pétales frémissent |
| `DL_Kill_1.wav` … `DL_Kill_5.wav` | 0,8 / 0,9 / 1,1 / 1,3 / 2,2 | 0,000 = le kill, attaque franche. 1 : une goutte profonde + une corde (ré). 2 : deux notes (ré, la) + goutte double. 3 : trois notes (ré, fa#, la) + éclaboussure. 4 : montée rapide de cinq notes + flûte qui s'élance + remous. 5 : **ÉCLOSION** : souffle grave « whoomp », grand arpège qui s'ouvre, bol chantant, flûte, pluie de gouttes : le plus fort et le plus riche. Chacun se reconnaît seul, l'intensité monte vraiment |
| `DL_Finisher.wav` | 2,80 | tableau « MIRROR POND » du §8 : 0,00 ploc grave + souffle ; ondes 0,10 / 0,25 / 0,40 ; 0,35-0,85 les grands pétales montent et se referment (froissement ample, 0,85 « toum » mat) ; 0,85-1,30 suspens (battement 1,05, note tenue qui monte) ; **1,30 ÉCLOSION** (accord + souffle + pétales) ; 1,40 / 1,50 / 1,60 / 1,70 quatre petites gouttes ; 2,30-2,80 l'eau se retire |
| `DL_Finisher_Special.wav` | 3,90 | tableau « KOI ASCENSION » : 0,00 ploc très grave + souffle ; 0,10-0,95 deux remous qui tournent ; 0,95 le bouton est clos ; **1,05 BOND** (double gerbe d'eau, flûte qui monte d'un trait jusqu'à 1,45) ; 1,85 / 1,92 elles replongent ; **2,00 ÉCLOSION D'OR** (accord large, bol grave, souffle, arpège) ; 2,00-3,30 pluie de pétales et de gouttes ; 3,30-3,90 l'eau se retire |

## 4. Livraison (dans `audio/dawnlotus/`, nulle part ailleurs)

1. `dawnlotus_sons.py` : génère tout (`python -I dawnlotus_sons.py [noms...]`), une graine par élément ;
2. les 15 `.wav` + un `.png` chacun (enveloppe et spectrogramme) ;
3. `SONS.md` : durée, instants MESURÉS comparés aux moments demandés, crête, RMS, référence de niveau ;
4. `COMPTE_RENDU.md` (15 lignes max) et `JOURNAL.md` (pour reprendre).

## 5. Auto-critique (au moins 3 tours)

Tu ne peux pas écouter : juge sur les mesures et les spectrogrammes. Moments à ±10 ms, niveaux, fondus, aigus ; la série de
kills monte (crête, RMS, richesse) ; les notes sont justes (mesure les fréquences) ; la corde n'est pas un clavecin
de jouet, la goutte n'est pas un « bip », le froissement n'est pas un simple bruit blanc ; le tir garde du punch. Compare
tes spectres à ceux du Kitsune et du Seraph (`audio/epic_v2`) : on ne doit pas les confondre. Aucun fichier modifié hors de
`audio/dawnlotus/`. Pas de Studio, pas d'envoi, pas de `git`.
