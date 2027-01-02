# Sheriff BLACKTHORN (EPIC) : compte rendu du modèle

1. **Livré** : `Sheriff_Blackthorn.fbx`, `Blackthorn_{Couleur,Metal,Rugosite,Normale}.png` (2048), `Blackthorn_Emissif.png` et `_Emissif_Gris.png` (biseau seul), `Blackthorn_Icone.png` (1024, transparent), `Blackthorn_Sheriff.blend`, `fiche.json`, `triangles.txt`, `couleurs/`, `rendus/`, tous les scripts.
2. **Chiffres** : 13 704 triangles, 14 pièces, la plus lourde 4 412 (Corps_Carcasse). Maillages : 0 erreur.
3. **Mécanique** : `Baionnette`, point (0 ; -184 ; 29,5) mm, axe (-1, 0, 0), course 0 à 185,6 degrés ; rejouée tous les 5 degrés depuis le FBX relu : 0 contact, plus petit jeu 0,45 mm. Barillet, grue, chien, détente : 0 contact.
4. **Visée** : ligne à Z 90, rien au-dessus de 85,4 hors guidon et hausse, 9,0 mm entre les oreilles, grain de laiton au guidon. Garde au bras : 16,1 mm.
5. **Dessin** : canon = la lame du Bowie (plat noirci, gorge, biseau clair, dents) autour d'un vrai tube percé ; garde du couteau = plaque en travers et pontet ; crosse = deux plaquettes de micarta, deux boulons, pommeau à bec. Marque au barillet à six trous sur les deux flancs.
6. **Émission** : le biseau rougit du rouge sombre à l'orange ; vue allumée dans `rendus/braise.png` et `vue_jeu_braise.png`. Éteinte au repos : c'est au jeu de l'allumer.
7. **Couleurs** : Sandstorm, Redwood, NightPatrol (`_Couleur` seule), Snowblind (`_Couleur` + `_Metal`). Teintes lues dans `../couteau/palettes_blackthorn.py`, fiches égales à celles du couteau.
8. **Paire** : mêmes teintes, oui, sauf la carcasse, un peu plus claire que la garde du couteau (choix : à l'ombre, c'était un trou noir). Même atelier sans lire le nom, oui. Le moins cher des deux : le Sheriff, d'un rien, à cause des grandes faces unies de sa carcasse.
9. **Moins réussi** : en vue du jeu, le biseau est vu de biais, donc bien moins clair que sur le couteau ; la carcasse reste la partie la plus sombre à l'ombre (34 sur 255, fond 112) ; de très près, la toile fait un peu d'écailles au dos des plaquettes ; sur Redwood, le bois garde la rugosité mate du micarta.
10. **Pas vérifié** : rien n'a été essayé dans Roblox (lumière, force de l'émission). Rendus en EEVEE 16 échantillons, icônes en Cycles 40.
