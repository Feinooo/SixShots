# Compte rendu : sons du Sheriff « WINGBEAT »

1. Livré : 14 sons `SW_*.wav` (mono, 44,1 kHz, 16 bits), une image par son, `wingbeat_sons.py` (refait tout à l'octet près, environ 30 s), `SONS.md`, `contacts.json`.
2. **Personne ne les a écoutés** : réglés par mesures et sur les spectrogrammes, en neuf tours de corrections.
3. Même atelier que le couteau : le CLAC, le clac feutré et le tic sont SES pièces de métal, importées, avec le canon, la carcasse et un reflet de verre dessous ; mêmes notes (ré mi fa# la si).
4. Moments : 62 attaques sur 62 à ±10 ms à l'aveugle (pire 3 ms), 17 battements doux sur 17 (pire 7 ms). Un instant au hasard tomberait juste dans 30 % des cas.
5. Niveaux (sonie du fichier) : tir, mécanique, vide, recharge et finisher à moins de 0,5 dB du Pirate et du Mosquito ; sortie 0,6 dB dessous ; attentes 1,2 dB dessous (un papillon, de la soie).
6. Kills 1 à 5 (sonie des 400 ms les plus fortes) : -12,9 / -11,6 / -10,8 / -10,0 / -8,6, entre le Mosquito et le Pirate ; crête, énergie, surface sonore et centre du spectre montent à chaque rang.
7. Finisher : vrais zéros de 0,655 à 0,797 s, puis « toc toc » ; le battement énorme est 3,6 dB au-dessus du plus fort des autres coups.
8. Pas des joueurs : bande 100-500 Hz masquée 0,14 s au plus hors finisher (limite 0,6 s). Presque rien au-dessus de 8 kHz.
9. **À faire par le pilote** : au rang 5 et plus, couper la piste du kill à 0,60 s (fondu 0,08 s) quand le finisher joue, sinon son accord remplit le silence et couvre « toc toc ».
10. Point faible : l'inspection est 3,6 dB sous les autres en moyenne (elle a de vrais silences). Son CLAC (-12,2 sur 100 ms) est pourtant entre leurs moments les plus forts (-14,3 et -11,9) : ne pas monter le volume.
11. Point faible : le tir est plus clair que celui du Pirate (acuité 1,24 contre 0,99). S'il fatigue : `clair` de 0,78 à 0,60 dans `tir_couche`.
12. Point faible : les notes sont des lames de synthèse ; si elles font « jouet », baisser `brille` et `tenue` dans `kill`.
13. À écouter en premier : `SW_Sortie` (le CLAC), `SW_Inspect` à 1,60 s, `SW_Finisher` en entier, `SW_Kill_1` et `SW_Kill_5`, puis dix tirs d'affilée sous la vraie détonation.
