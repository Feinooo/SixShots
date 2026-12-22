# Contrat des sons : Sheriff « RECKONING »

À lire avec `docs/reckoning/DIRECTION_ARTISTIQUE.md` (§2 ce qu'il ne faut pas rappeler, §6 univers sonore, §8 finishers).
Tous les sons sont **faits maison** (synthèse numpy, aucun enregistrement, aucun son tiré d'un clip, d'un jeu ou d'un
artiste, aucune mélodie connue, aucun texte chanté). La détonation du tir est un son sous licence choisi par le pilote : tu
fais ce qui se pose dessus. Le pilote fait les envois, le code et les tests. **Personne d'autre ne touche au code, à Studio
ni à git.**

## 1. Outils (à lire et réutiliser, sans les modifier)

- `audio/watergun_sons.py` : boîte à outils (synthèse, réverbération, mastering, écriture WAV + PNG). Voir aussi
  `audio/wyrmfire/wyrmfire_sons.py` ; `audio/requiem/requiem_sons.py` et `audio/epic_v2/` (Seraph) : **à ne pas rappeler**.
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I <script>`.
- Niveaux : mesure les WAV du même rôle dans `audio/wyrmfire`, `audio/watergun`, `audio/requiem` et vise le même niveau rôle
  par rôle (±1,5 dB) ; reste **un poil sous le Hollyquill** pour les kills et les finishers. Crête ≤ -1 dBFS.
- Rien qui siffle au-dessus de ~10 kHz (Roblox compresse), attaques nettes, pas de clic numérique au début ni à la fin.

## 2. Couleurs sonores

- **Maillet** : bois dur sur socle de pierre, sec, court, énorme, avec une salle immense autour (premières réflexions
  nettes, longue queue sombre).
- **Trompettes célestes** : cuivres nobles (harmoniques qui s'ouvrent avec le souffle, légère imprécision d'attaque,
  plusieurs instruments désaccordés de quelques cents). Jamais un klaxon ni un synthé des années 80.
- **Chœur** : voyelles sans paroles (« a », « o »), formants mobiles, 8 à 16 voix désaccordées, vibratos indépendants.
- **Balance** : chaînes fines, plateau de métal qui se pose ou tombe (métal épais, court : surtout pas une cloche).
- **Pierre** qui glisse, **cire** qui craque (sceau brisé : craquement net et fragments), **lumière** (souffle clair, tendu).
- Mode ré dorien, qui s'ouvre en ré majeur sur la sentence. **Jamais** de cloche, glas, carillon, harpe, orgue, clavecin.

## 3. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS (secondes ; à ±10 ms)

| Fichier | Durée | Moments |
|---|---|---|
| `RK_Tir_Couche.wav` | 0,95 | 0,000 : coup de maillet colossal et sec + éclat de lumière + pointe de cuivre très brève ; 0,03 un sceau de cire craque ; queue de salle sombre ; se pose **sous** une détonation (≈ -8 dB) mais donne le caractère |
| `RK_Tir_Meca.wav` | 0,20 | 0,000 mécanique lourde et précise (pierre et métal) ; 0,120 le maillet se réarme |
| `RK_Vide.wav` | 0,35 | 0,000 le maillet frappe à vide : bois sec, étouffé ; 0,08 petite chaîne |
| `RK_Sortie.wav` | 0,85 | 0,00-0,28 l'arme monte (lame qui glisse, étoffe lourde) ; 0,30 / 0,36 les deux plateaux tombent au bout de leurs chaînes ; 0,40 calée en main (choc plein, pierre) ; 0,50 maillet armé ; 0,54-0,70 l'œil s'ouvre (pierre + souffle de lumière) ; 0,62 une trompette lointaine, très courte |
| `RK_Recharge.wav` | 2,00 | 0,10 loquet de pierre, le barillet bascule ; 0,36 les douilles tombent en poussière de marbre (jusqu'à 0,65) ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 un sceau est apposé (coup de cachet net + souffle de cire chaude, de plus en plus assuré) ; 1,36 le barillet se referme (CLAC lourd) ; 1,50-1,72 la balance se remet d'aplomb (chaînes) ; 1,80 maillet armé ; 1,88 souffle de lumière « prêt » |
| `RK_Inspect.wav` | 4,20 | 0,00-0,45 on lève l'arme (étoffe, chaînes) ; 0,55-1,30 la balance oscille de moins en moins (4 tintements de chaîne qui ralentissent) ; 1,40-1,70 l'œil s'ouvre en grand (pierre + accord de chœur doux qui s'ouvre) ; 2,05-2,40 on tourne l'arme ; 2,50-2,90 la lumière court le long de la lame (souffle qui monte, trompettes très douces) ; 3,20 deux petits coups de maillet à 3,20 et 3,38 ; 3,60-3,80 l'œil se ferme ; 3,95 calée en main |
| `RK_Attente_Balance.wav` | 2,20 | 0,30 on incline l'arme : la balance penche (chaînes) ; 0,85 le plateau bute (métal mat) ; 1,30 elle repart de l'autre côté ; 1,75 elle retrouve son aplomb |
| `RK_Attente_Oeil.wav` | 2,40 | 0,25 l'œil s'entrouvre (pierre) ; 0,60 / 1,05 / 1,50 il regarde à gauche, à droite, puis vers nous (3 glissements de pierre très courts) ; 1,50-1,95 un souffle de chœur inquiétant et beau ; 2,05 il se referme (tac) |
| `RK_Kill_1.wav` … `RK_Kill_5.wav` | 0,8 / 0,9 / 1,2 / 1,5 / 2,4 | 0,000 = le kill, attaque franche. 1 : un coup de maillet, la salle se tait. 2 : deux coups (0,00 et 0,14) + la balance tinte. 3 : maillet, plateau qui tombe (0,16), premières trompettes (deux notes). 4 : six sceaux qui se brisent en accélérant (0,10 → 0,62), trompettes (trois notes qui montent), chœur qui enfle. 5 : **LA SENTENCE** : maillet colossal, cuivres et chœur au complet en ré majeur, grave de terre qui tremble : le plus fort et le plus riche. Chacun se reconnaît seul, l'intensité monte vraiment |
| `RK_Finisher.wav` | 3,00 | tableau « THE WEIGHING » du §8 : 0,00 coup sec + souffle de lumière ; 0,15-0,60 la balance sort du sol (pierre, chaînes) ; 0,75 / 1,00 elle penche ; **1,25 le plateau tombe** (choc lourd) ; 1,30-1,55 l'œil s'ouvre ; 1,55-1,75 le maillet tombe (souffle descendant) ; **1,75 SENTENCE** (maillet + cuivres + chœur) ; 1,75-3,00 feuilles d'or qui montent, queue |
| `RK_Finisher_Special.wav` | 4,20 | tableau « DAY OF RECKONING » : 0,00 grondement grave + souffle, le ciel s'ouvre ; 0,30-1,10 le Juge se dresse (pierre colossale, chœur grave) ; sceaux brisés 0,60 / 0,80 / 1,00 / 1,18 / 1,34 / 1,48 (une trompette par sceau, qui monte) ; 1,60-2,05 il lève le maillet (souffle, tension) ; 2,10-2,25 **vrai silence** (≤ -45 dBFS) ; **2,25 SENTENCE** (le plus gros coup du jeu après le Hollyquill, cuivres et chœur en ré majeur) ; 2,30-4,20 queue lumineuse, 3,50-3,80 l'œil de pierre se ferme |

## 4. Livraison (dans `audio/reckoning/`, nulle part ailleurs)

1. `reckoning_sons.py` : génère tout (`python -I reckoning_sons.py [noms...]`), une graine par élément ;
2. les 15 `.wav` + un `.png` chacun (enveloppe et spectrogramme) ;
3. `SONS.md` : durée, instants MESURÉS comparés aux moments demandés, crête, RMS, référence de niveau ;
4. `COMPTE_RENDU.md` (15 lignes max) et `JOURNAL.md` (pour reprendre).

## 5. Auto-critique (au moins 3 tours)

Tu ne peux pas écouter : juge sur les mesures et les spectrogrammes. Moments à ±10 ms, niveaux, fondus, aigus ; la série de
kills monte (crête, RMS, richesse) ; les notes sont justes (mesure les fréquences) ; le maillet n'est pas une grosse
caisse ni une cloche (pas de partiel long isolé), les cuivres ont un vrai souffle, le chœur n'est pas un orgue (vibratos
indépendants, formants) ; le tir garde du punch. Compare tes spectres à ceux du Requiem et du Seraph : on ne doit pas les
confondre. Aucun fichier modifié hors de `audio/reckoning/`. Pas de Studio, pas d'envoi, pas de `git`.
