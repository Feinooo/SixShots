# Contrat des tirs : un son de tir par skin (2027-01-02)

Le user : « lorsqu'on tire, cela fait pratiquement tout le temps le même son, tu ne fais pas d'effort ; je veux que le son du tir soit en fonction du skin », et c'est **valable pour tous les prochains skins**.

**Ce qui n'allait pas** : presque tous les skins jouent la même détonation à plein volume, et leur signature est posée 8 dB dessous, donc on ne l'entend pas.

## La nouvelle règle

- Chaque skin a `Tir_<Id>.wav`, un **tir complet à lui seul** : attaque, corps, signature, queue. Écouté seul, on dit « c'est un coup de feu » **et** « c'est celui-là ».
- Le jeu ajoute dessous une vraie détonation enregistrée (sous licence, choisie par le pilote, différente selon la famille), 6 dB plus bas, pour le grain. Ne compte pas sur elle : ton fichier doit suffire.
- 44,1 kHz, 16 bits, mono, 0,45 à 1,10 s. Crête -1,0 dBFS. **Même force perçue pour tous** : sonie pondérée K sur les 300 premières ms égale à ±0,8 dB (équité : aucun skin plus discret ni plus fort).
- Attaque franche : la crête tombe avant 12 ms, rien avant 0,000. Le tir part 1 fois toutes les 0,3 à 0,5 s, cent fois par partie : la queue passe 20 dB sous la crête avant 0,45 s, aucun son aigu qui perce (2,5 à 5 kHz tenu plus de 0,12 s), rien qui siffle au-dessus de 10 kHz.
- Punch : de l'énergie entre 60 et 180 Hz pour **tous**, même les plus magiques ; l'écart entre crête et sonie ne descend pas sous 9 dB.
- Jamais deux skins proches : matrice de distance (bandes de Bark dans le temps, par exemple) ; pour chaque skin, son plus proche voisin et l'écart ; les trop proches se refont. La distance doit venir du **timbre et de la forme dans le temps**, pas seulement de la hauteur.
- Tout est fait maison (synthèse numpy), rien de téléchargé, rien qui rappelle un autre jeu ni une mélodie.

## Ce qui ne change pas

RGX (`130651228916674`) et Water Gun : aimés du user, on garde. Leur niveau sert de repère. Les adversaires gardent un tir commun à tous (équité), ce n'est pas ton affaire.
