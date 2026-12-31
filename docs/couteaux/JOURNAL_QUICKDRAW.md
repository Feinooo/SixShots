# JOURNAL : QUICKDRAW (couteau automatique, RARE), modèle, textures et gestes

Dossier : `blender/couteaux/quickdraw/`. Contrat : `CONTRAT_COMMUN.md` + `LECONS_VAGUE_1.md` ; commande : `DIRECTION_ARTISTIQUE.md` §0 et §3.
Rien touché dans `src/`, Studio, git, la mémoire, le Blender ouvert du user, ni dans `monarch/` (lu et copié seulement).

## OÙ J'EN SUIS

- [x] Lectures (contrat, leçons, DA, Couteaux.lua, ArenaJeu : jouerSon, geste, coup, inspecter ; papillon : modèle, peinture, rendus, gestes, contrôles)
- [x] Modèle, textures, FBX, fiche, `verification.txt` : tout OK, 3 140 triangles
- [x] Rendus, 3 tours d'autocritique à la taille du jeu, planche, icône
- [x] Gestes : module, simulateur, contrôles, vrai code du moteur
- [x] Dernier passage de `controle.txt` (« À VOIR : rien ») et 3e tour sur les planches finales (`gestes/planches/`)
- [x] FINI de mon côté. Reste au pilote : pose dans Roblox, essai en jeu, écoute des sons

Relancer : `blender -b --factory-startup -P build_quickdraw.py` (`-- modele` ou `-- textures` pour une moitié), puis `rendre_quickdraw.py`.
Gestes : `gestes.py` écrit le module et contacts.json (python de Blender suffit), `simuler.py -- controle` (environ 5 min),
`blender -b --factory-startup -P simuler.py -- planches [scènes]`. On règle les gestes dans `choregraphie.py`, jamais dans le .lua.

## Contrainte reçue du pilote en cours de route (vue en jeu sur le papillon)

La lame = UN SEUL maillage soudé et fermé, « Teinte_Lame » (plat + biseaux), 0 arête ouverte ; donc pas de `Poli_*`. Partout ailleurs, deux pièces
qui se touchent s'enfoncent d'au moins 0,02 ou sont soudées. Contrôle dans `verification.txt`.

## Décisions

- Manche à section OCTOGONALE aplatie, comme le canon d'un vieux revolver : trois pans attrapent la lumière. Nez plus étroit d'un cran à la bouche.
- Lame un peu plus haute que la DA (0,188 au lieu de 0,170), gorge creusée au milieu : clair / foncé / clair, elle se lit à 30 px.
- Poussoir : course 0,20 au lieu de 0,24 (à 0,24 il rentrait dans le poing, qui commence à y = -0,45). Il glisse dans une rainure de 0,024.

## Ce que le moteur impose (en plus du journal du papillon)

- Tirage au hasard : corrigé par le pilote dans le moteur. Écrire `{ ids = { ... }, hasard = true, volume = 0.76, fondu = 0 }` ; aucun contournement dans le module.
- Un son de geste à qui il reste plus de 0,25 s est coupé en 0,07 s si le geste est interrompu (moteur, rien à faire ici).

## Modèle : les trois tours (images à la taille du jeu)

1. Gravures trop larges et trop blanches, bleu électrique, poussoir clair qui faisait un petit fantôme souriant -> traits fins, palette refaite, poussoir
   en chien de revolver, acier plus sombre.
2. Sous le ciel de GRIDLOCK, dégradé d'application de téléphone -> bronze et violet sourd entre l'or et le bleu, bords léchés par la flamme.
3. À l'ombre, violet et bleu éteints ; piqûre de lumière au bout de la gorge -> couleurs montées d'environ 12 %, métal 0,88, deux stations de plus à la gorge.

Pièges : un bouchon à points alignés perd des triangles (24 arêtes ouvertes) -> bouchons en échelle de quadrilatères. Le creux sous l'éperon du
poussoir n'est pas une fente : le test cherche de vrais trous fermés dans la silhouette.

## Gestes : les tours

1. Inspection creuse au milieu ; à la coupe, on voyait la lame rentrer.
2. Présentation près de l'oeil, double clic-clac final ; coupe : elle rentre cachée par le bras (0,56), rejaillit à 0,665.
3. Sur les chiffres et les planches de coupure : inspection abaissée et décalée (le couteau passait à 42 px du réticule), tour du coup 2 étalé, et
   surtout les coupures. Le fondu de 0,08 s du moteur faisait ressortir la lame comme un tiroir, et V, V, V faisait tourner le couteau à l'envers.
   `M.offsets` : coup -> lame dehors et couteau droit en 0,034 s, tenus jusqu'à la fin du fondu ; V -> lame gardée rentrée, le tour se finit
   dans le même sens à vitesse constante.

`simuler.py` (`offsets_module`) recopie `M.offsets` ligne pour ligne : changer les deux ensemble. `verif_moteur.py` vérifie qu'ils disent la même chose.

## Limites connues

- Coup lancé pendant que la lame est rentrée : elle est dehors 33 ms après (deux images). La touche du coup 1 commence à 0 : ces deux images-là, elle
  sort encore. Le touché se calcule avec la lame fantôme du Classic, il n'est pas changé.
- Quand le couteau passe devant le poing (inspection, 0,167 et 0,700), le bout du talon affleure sur l'avant-bras pendant une image.
- Jamais vu dans Roblox ; sons calés au chiffre, jamais écoutés avec l'image.
