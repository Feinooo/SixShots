# Journal : sons de ANDROMEDA (couteau KA_, Sheriff SA_)

## État
- [x] atelier commun `audio/skins_v2/switchback/outils_v2.py` (il ne dépend d'aucun autre dossier ; ANDROMEDA l'importe)
- [x] tous les sons dans `andromeda_sons.py`, une table INSTANTS en tête
- [x] tir passé au contrôle de `audio/tirs/mesures.py` (lecture seule)
- [x] finishers calés sur les .lua et les NOTES.md de CONSTELLATION / NEW PLANET (3 h 10) et d'EVENT HORIZON / MILKY WAY (3 h 16)
- [x] KA_Sortie, KA_Inspect, KA_Attente_A, KA_Attente_B, KA_Tour calés sur le contacts.json des gestes (2027-01-02, 3 h 16) ; swishs : instants de lancement dans SONS.md
- [ ] gestes du Sheriff : SA_Inspect et les deux attentes sont une proposition, l'agent des gestes s'y cale

## Reprendre avec ce seul fichier
1. Lire `contacts.json` des gestes, recopier la suite dans la liste GESTES en tête du script (et la durée dans DUREES), relancer les sons touchés par leur nom, puis `--md`.
2. Vérifier la ligne « Moments » de SONS.md : tout doit être à 10 ms près.
3. Un finisher a changé ? Même chose avec les constantes en tête de son .lua.

## Décisions
- Une note de verre a deux vitesses : les deux tiers s'éteignent tout de suite, il reste un fil. Sans ça, dix notes font une nappe qui couvre les pas.
- Le ciel (réverbération) ne renvoie rien sous 500 Hz, et les notes graves (mi b 4) durent moins de 0,15 s : c'est la bande des pas.
- Jamais une note seule qui tient : sa quinte, et sa neuvième aux deux premiers kills (elle ferait « bip »).
- Le salut (ré, sol) est le même dans CONSTELLATION et dans NEW PLANET : c'est elle.
- La planète de la recharge : six timbres différents, une note chacune (mi b fa sol la si b ré).

## Pièges
- Limiteur sur un tir : il écrase le corps et n'atteint jamais la sonie voulue. Saturation douce (`limite=False`).
- Le détecteur d'attaques est aveugle : une attaque qu'il ne trouve pas est couverte par ce qui sonne avant. Raccourcir la queue d'avant marche mieux que monter l'attaque.
- Le python de Blender avec `-I` ignore les variables d'environnement : la sortie est remise en UTF-8 dans le script.
