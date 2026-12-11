# Contrat des sons : bundle « HOLLYQUILL » (Sheriff + couteau)

À lire avec `docs/hollyquill/DIRECTION_ARTISTIQUE.md` (§4 univers sonore). Tous les sons sont **faits maison**
(synthèse numpy, aucun enregistrement, aucun son extrait d'un clip, d'un jeu ou d'un artiste). La détonation du tir,
elle, sera un son sous licence du Creator Store choisi par le pilote : tu fais la **couche d'hiver** qui se pose
dessus.

Le pilote fait les uploads, le code et les tests en jeu. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Outils existants (à réutiliser, sans les modifier)

- `audio/watergun_sons.py` : boîte à outils (synthèse, réverbération, mastering, écriture WAV + PNG enveloppe /
  spectrogramme). `audio/basique_sons.py` et `audio/couteau_baril_sons.py` montrent comment l'importer et faire des
  timbres crédibles (attaque de bruit très courte, modes inharmoniques amortis, « masse » grave). Lis-les.
- Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I <script>`.
- Références de niveau (crête, RMS) : les fichiers existants `audio/watergun/WG_*.wav` et `audio/basique/*.wav`
  (mêmes rôles : sortie, recharge, inspection, kills, finisher). Mesure-les et vise le même niveau (±1,5 dB) rôle par
  rôle ; le palier des 5 kills et le finisher spécial un peu au-dessus (+1 à +2 dB), jamais saturés (crête ≤ -1 dBFS).
- Rien qui siffle au-dessus de ~10 kHz (Roblox compresse) ; les attaques doivent être nettes (lisibles en jeu).

## 2. Les fichiers (44,1 kHz, 16 bits, mono) et leurs MOMENTS

Les moments sont en secondes depuis le début de l'action en jeu : le code des animations est écrit sur ces moments,
chaque bruit doit tomber pile dessus (mesure les transitoires dans `SONS.md`, à ±10 ms).

### Sheriff

| Fichier | Durée | Moments |
|---|---|---|
| `HQ_Tir_Couche.wav` | ~0,8 s | 0,000 : couche d'hiver du coup de feu (craquement de glace sec + souffle de neige poudreuse + petit scintillement de grelots qui retombe) ; doit rester SOUS une détonation (≈ -8 dB sous une détonation normalisée) mais donner le caractère |
| `HQ_Tir_Meca.wav` | ~0,15 s | 0,000 : le chien s'abat + le barillet indexe (mécanique précise, un poil cristalline) |
| `HQ_Vide.wav` | ~0,3 s | 0,000 : tir à vide (clic sec + minuscule tintement) |
| `HQ_Sortie.wav` | 0,80 s | 0,00 départ (froissement de piquants + souffle) ; 0,22 sommet du tour (whoosh) ; 0,34 l'arme se cale dans la main (clac franc + grelots) ; 0,40 chien armé (clic) ; 0,44 / 0,48 / 0,52 / 0,56 / 0,60 / 0,64 les 6 ampoules s'allument (6 petites notes de glockenspiel qui montent) ; 0,42-0,62 les piquants se hérissent (froissement) |
| `HQ_Recharge.wav` | 2,00 s | 0,10 loquet + le barillet bascule (clic + glissé métallique) ; 0,36 la tige pousse les douilles (cliquetis de laiton) + froissement ; 0,40-0,75 les douilles tombent (tintements légers, petits bruits mats dans la neige à 0,62 et 0,70) ; 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 une cartouche rentre (clic net + une note de boîte à musique, qui montent : do ré mi sol la do) ; 1,36 le barillet se referme (CLAC + grelots) ; 1,50-1,70 secousse des piquants (froissement, neige qui tombe) ; 1,72 chien armé (clic) ; 1,80 scintillement « prêt » discret |
| `HQ_Inspect.wav` | 3,60 s | 0,00-0,30 on lève l'arme (souffle) ; 0,45-0,95 les crêtes se hérissent en vague + les ampoules scintillent (froissement qui monte + arpège cristallin) ; 1,05-1,65 le pouce fait tourner le barillet « pomme de pin » (~12 cliquets de bois, qui ralentissent) ; 1,85-2,10 bascule sur l'autre flanc (souffle) ; 2,35 petite secousse : la neige tombe des piquants (bouffée de neige + grelots) ; 2,95-3,20 tour pour revenir en main (souffle) ; 3,28 calé (clac + tintement) ; 3,30-3,45 les piquants se recouchent (froissement doux) |
| `HQ_Attente_Ebroue.wav` | 1,60 s | geste d'attente « le hérisson s'ébroue » : 0,10-0,60 tremblement (froissement vibrant) ; 0,35 grelots ; 0,70 bouffée de neige douce ; 1,20 petit clic de fin |
| `HQ_Attente_Barillet.wav` | 1,40 s | geste d'attente : 0,12-0,95 le barillet tourne (~10 cliquets de bois qui ralentissent) ; 1,05 arrêt (clic + petite cloche) |
| `HQ_Kill_1.wav` … `HQ_Kill_5.wav` | 0,7 / 0,8 / 1,0 / 1,2 / 1,7 s | 0,000 = le kill. Série qui MONTE comme un carillon : 1 = un tintement clair + piquants ; 2 = deux notes ; 3 = trois notes + grelots ; 4 = arpège de 4 notes + grelots + petit coup grave ; 5 = grand accord de fête (cloches + grelots secoués + scintillement + coup grave), le plus fort. Chaque son doit se reconnaître seul (au-delà de 5, le jeu rejoue le 5 un peu plus aigu) |
| `HQ_Finisher.wav` | 2,60 s | finisher normal : 0,00 le corps gèle (craquement de glace + coup cristallin) ; 0,10-0,80 il se roule en boule de piquants (crissement de gel + froissement qui monte) ; 0,80-1,45 la boule tourne, ses lumières clignotent (motif de boîte à musique, 5-6 notes) ; 1,50 POP : la boule éclate (accord de cloches brillant + souffle de neige + paillettes) ; 1,50-2,60 neige et paillettes qui retombent (scintillement qui s'éteint) |
| `HQ_Finisher_Special.wav` | 3,60 s | palier « YULE STORM » (5 kills et plus) : 0,00 éclair de givre (craquement + coup grave doux) ; 0,15-1,20 un sapin de piquants jaillit en spirale (whoosh qui monte + grelots en crescendo) ; 1,20-2,05 une guirlande monte le long de la spirale (arpège montant de 8 notes) ; 2,10 l'étoile s'allume au sommet (grand accord scintillant) ; 2,45 le sapin éclate en tempête de neige (boum + glace qui se brise + grappe de cloches) ; 2,45-3,60 tourbillon de neige (vent + scintillements qui s'éteignent) |

### Couteau

| Fichier | Durée | Moments |
|---|---|---|
| `HQK_Sortie.wav` | 0,65 s | 0,00 souffle givré (la main monte) ; 0,12 « shing » glacé (la lame apparaît) ; 0,16-0,36 le couteau fait un tour dans la main (whoosh, sommet 0,26) ; 0,38 rattrapé (clac + grelot du pommeau) ; 0,50 petit tic |
| `HQK_Inspect.wav` | 1,80 s | 0,02 swish (le couteau roule dans les doigts) ; 0,30-0,75 un éclat de givre court le long de la lame (glissando cristallin scintillant) ; 0,85 swish (l'autre flanc) ; 1,30 swish (tour) ; 1,60 rattrapé (clic + grelot) |
| `HQK_Attente.wav` | 1,20 s | 0,20-0,80 roulé dans les doigts (souffle doux) ; 0,85 le grelot tinte |
| `HQK_Swish_1.wav`, `HQK_Swish_2.wav` | ~0,45 s | le coup fend l'air : sommet du whoosh à 0,04 s (le jeu le lance au milieu du geste), avec une fine traînée de givre ; deux variantes proches (coup 1, coup 2) ; aussi doux que les swishs actuels (le user les veut « smooth ») |
| `HQK_Kill.wav` | ~1,0 s | 0,000 : kill au couteau propre au bundle : la lame tranche (souffle court) + craquement de glace + petite signature de grelots qui claque. Court, net, satisfaisant |
| `HQK_Finisher.wav` | 3,50 s | finisher du couteau « la boîte à surprise » (moments = BS dans FinisherHollyquill) : 0,00 gel ; 0,44-0,54 la lame laisse un ruban (swish + satin) ; 0,54-0,98 il s'enroule ; 0,905 / 0,96 / 1,015 / 1,07 les 4 parois claquent ; 1,24 le couvercle tombe (coup sourd + grelots) ; 1,28-1,86 la boîte tremble (cognements, manivelle de boîte à musique qui s'emballe, piquants qui percent, sauts à 1,64 / 1,84) ; 1,90 POP (bouchon + ressort doré + accord) ; 2,30 / 2,37 clin d'oeil ; 2,50-2,74 il se roule en boule ; 2,76 ÉCLAT ; -> 3,50 neige |
| `HQK_Finisher_Special.wav` | 3,50 s | le même à 5 kills et plus (boîte dorée) : étoile au couvercle, accord de l'étoile au POP, éclat plus gros |

## 3. Ce que tu livres (dans `audio/hollyquill/`, et nulle part ailleurs)

1. `hollyquill_sons.py` : génère tout (`python -I hollyquill_sons.py [noms...]`), une graine par élément ;
2. les `.wav` ci-dessus + un `.png` par son (enveloppe + spectrogramme, comme les outils existants) ;
3. `SONS.md` : pour chaque son, durée, instants MESURÉS des transitoires (comparés aux moments demandés), crête, RMS,
   et la référence de niveau utilisée ;
4. `COMPTE_RENDU.md` (15 lignes max) : intention, comment chaque son a été construit, ce qui a été corrigé.

## 4. Auto-critique (au moins 2 itérations)

Tu ne peux pas écouter : juge sur les mesures et les spectrogrammes. Vérifie : moments à ±10 ms, niveaux par
rapport aux références, pas de clic numérique en début / fin (fondus), pas de sifflement aigu, une attaque nette sur
chaque événement, la série de kills qui monte vraiment (crête, RMS, richesse spectrale), le tir pas « jouet ».
Ne modifie aucun fichier hors de `audio/hollyquill/`. Pas de Studio, pas d'upload, pas de `git`.
