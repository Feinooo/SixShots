# Journal : un tir par revolver

Mission du 2027-01-02 (cahier des charges : docs/skins_v2/CONTRAT_TIRS.md). État : **livré, jamais écouté**.

## Où en est-on
- 44 tirs (le cahier en annonce 38, sa liste en contient 44 ; tous sont faits). SWITCHBACK et ANDROMEDA sont à un autre agent, RGX et Water Gun n'ont pas été touchés.
- Les 44 passent le contrôle du contrat (MESURES.md). Plus proche voisin : 5,2 au minimum, 5,6 en médiane.
- Fichiers de cette mission : moteur.py, tirs_sons.py, mesures.py, images.py, Tir_*.wav, Tir_*.png, MESURES.md, NOTES.md, matrice_distance.png, planche_spectres.png. `vers_luau.py` est au pilote, je ne l'ai pas modifié.

## Relancer
    PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
    "$PY" -I -B audio/tirs/tirs_sons.py            # toute la série : 32 s PC calme, 46 à 73 s quand d'autres calculs tournent
    "$PY" -I -B audio/tirs/tirs_sons.py Ronin      # un seul (environ 5 s)
    "$PY" -I -B audio/tirs/mesures.py              # contrôle, MESURES.md, matrice, planche (environ 1 minute)
Le hasard est fixé : deux lancements donnent exactement les mêmes fichiers.

## Retoucher un tir
Dans sa fonction : une ligne par couche, `p(son, instant, dB perçus, "nom")`. Puis `p.vise` (% d'énergie sous 180 Hz, % au-dessus de 1,4 kHz), `p.coup` (de combien l'attaque domine la suite, 4 dB par défaut), `p.creux` (la boue à 330 Hz), `p.sonie`. La finition (`finir`) cherche seule l'appui de l'attaque et la saturation ; relancer ensuite mesures.py.
Signes d'un tir trop maigre à l'impression : attaque sous -12 ou saturation au-dessus de +12. Ajouter alors une `detente` plutôt que monter la saturation.

## Décisions
- Sonie -14,0 LUFS sur 300 ms et non les -12,3 du Water Gun : il reste 13 dB entre la crête et le niveau moyen, donc du punch. Sept tirs pleins de silences sont à -14,6 (le contrat permet 0,8 dB d'écart).
- Le pilote joue dessous une vraie détonation et parfois une vraie matière : la signature (hauteur, mécanique, rythme, évolution) passe avant le bruit de poudre.
- La distance entre deux tirs laisse glisser l'un des deux de 3 bandes de Bark : deux sons identiques à des hauteurs différentes comptent comme proches. Repère : le même tir avec un autre hasard est à 2,6.
- Seuil « rien au-dessus de 10 kHz » fixé par moi à -30 dB (le Water Gun, aimé, est à -23).

## Les tours d'autocritique
1. Premier jet : trop sombre, attaques écrasées (jusqu'à +18 dB de saturation). Attaque et corps séparés, sonie visée abaissée.
2. Claquement et gaz plus présents. Solaris et Astral avaient une note seule (« bip ») : refaits.
3. Couleur visée par skin (`vise`). Contrôle presque partout bon, mais des sons trop parents : Seraph / Dawnlotus 4,9, Frontier / Solaris 5,9 (ancienne échelle).
4. 17 fonctions réécrites (Service, Frontier, Marshal, Sovereign, Solaris, Nebula, Tempest, Inferno, Eclipse, Seraph, Specter, Kitsune, Frostwyrm, Gaia, Requiem, Reckoning, Wyrmfire).
5. Vu sur les formes d'onde : plusieurs étaient des souffles et non des tirs (la suite plus forte que le coup). Mesure « coup » ajoutée, `detente` sous 19 signatures. Distance rendue moins sensible au hasard du bruit, donc plus sévère : minimum 4,0.
6. Les voisins écartés par le RYTHME plus que par le timbre (maillet, pans de verre, koto, bouffées, échos de vallée et de crypte). Une boucle cassée dans Reckoning réparée. Minimum 4,3.
7. Ironclad, Aegis, Nebula, Kitsune, LastTrain, Frostwyrm, Glacier repris. Le rugissement de Wyrmfire hachait comme un hélicoptère : battement adouci. Minimum 5,0.
8. Chasse au dessin animé : glissades trop pures d'Aegis et de Nebula, bulles de Mosquito et de Kraken qui sifflaient en montant, flamme de Kitsune. Minimum 5,2.

## Pièges
- Python lancé avec `-I` ne voit pas le dossier du script : chaque fichier l'ajoute lui-même.
- OpenImageIO de ce Blender n'écrit pas de texte : images.py a sa propre petite police et son écriture PNG.
- La recherche de sonie travaille sur 340 ms seulement : l'extinction de la queue doit y être reportée (variable `queue`), sinon les sons longs finissent jusqu'à 1 dB trop bas.
- Inferno et Frontier changent beaucoup d'un tirage à l'autre (4,4 et 5,7) : leur distance aux autres est moins sûre.

## Reste à faire
- Écouter. Les plus incertains : Specter (voix de synthèse), Nebula, Kitsune et Vortex (souffles qui glissent), Mosquito (bulles), Zenith (écho qui accélère).
- Régler les deux couches réelles à l'oreille : propositions dans NOTES.md, non installées.
- Sur téléphone, Eclipse (-18,1), Kraken (-17,8) et Pirate (-16,9) perdent le plus.
