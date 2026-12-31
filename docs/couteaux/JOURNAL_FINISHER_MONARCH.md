# Journal : finisher BUTTERFLY EFFECT (couteau WINGBEAT, id interne Monarch)

Dossier de livraison : `docs/couteaux/finishers/monarch/`. Rien d'autre n'est touché (ni `src/`, ni Studio, ni git, ni mémoire, ni le Blender ouvert).

## Où j'en suis
- [x] Lu : contrat, DA §0.4 et §1.6, AJOUTER_UN_COUTEAU §5, Couteaux, Finishers.client, OutilsPremium, FinisherPirate, FinisherCouteau, FinisherHollyquill (couteau), en-têtes des autres.
- [x] Papillon : `papillon.py` -> `Monarch_Effets.fbx` (630 triangles, 5 pièces, 3 repères), regardé de dos, de profil, replié : un vrai monarque.
- [x] Textures : `textures.py` -> `MN_Ecaille.png` (planche 4 x 4), `MN_Souffle.png` (1re version à liserés : ça faisait un oeil, refaite en lueur douce)
- [x] `FinisherMonarch.lua`, première version complète
- [x] Banc d'essai `etude/banc.py` (moteur.lua, scenes.lua, situations.lua) : le VRAI module et le VRAI OutilsPremium tournent hors de Roblox (LuaJIT d'OBS),
  337 situations (dont 300 tirées au hasard), contrôle « rien derrière un mur » à chaque image, modèle absent, panne au démarrage. Tout passe.
- [x] Images du déroulé (`etude/etude.py`) : 5 planches et `film.mp4` (30 images/s), après 4 tours de retouches
- [x] `NOTES.md`
- [ ] Essai dans Studio par le pilote (liste dans NOTES.md §6), puis retouches

## Relancer
- Banc : python de Blender, `-I etude/banc.py <dossier de travail> [--avec-ids]` (écrit les .json du déroulé dans ce dossier)
- Images : `blender -b --factory-startup -P etude/etude.py -- <scene.json> <sortie> pres|loin|cote|gros [temps|tout] [largeur]`

## Retouches après avoir regardé les images
- Croissants : bandes douces à plat, presque invisibles -> vrais arcs, un seul Beam chacun (deux couches superposées dépassaient 45 %) ; les deux
  derniers restent DERRIÈRE la victime, sinon son corps les cache au tueur.
- Papillon : les ailes ouvertes s'enfonçaient dans les cheveux -> plus dressé, plus haut, plus en avant.
- Écailles plus claires ; plus d'écaille isolée près du papillon (l'hôte est déplacé en fin d'image : il n'émet qu'à l'image suivante).
- Près d'un mur : cheveux qui disparaissaient avant la tête, bras qui passaient au travers quand la victime est de biais (trouvé par le tirage au hasard).

## Décisions
- Interface : celle de `lancerPremium` (Finishers.client.lua) : `demarrer(modele, impact, posTueur, serie, dossier, charge)` rend `{ t0, vitesse, maj, fin, dossier, modele }`, ou nil ;
  `eclat(serie)`. Base commune `OutilsPremium` (O.finisher, O.image, O.voile...), comme FinisherPirate.
- Chez le tireur, le corps reçu est une COPIE figée (mort prédite) dont les AnimationConstraint et Motor6D ont pu être retirés : les articulations se lisent
  sur les repères `...RigAttachment` d'abord, Motor6D ensuite.
- Le corps n'est pas coupé : on pose nous-mêmes les membres (comme la coupe commune), sur le corps reçu, sans faire de copie de plus.
- Papillon en 5 maillages (corps, 2 cadres noirs, 2 vitraux orange en néon) : moins de pièces que des blocs (une vingtaine) et un vrai monarque.
  Vitraux et cadres en gris de sommet, teintés par le code : une couleur à 10 Robux marchera sans repeindre.
- Croissants d'air = 3 Beam face caméra (seul usage des Beam déjà vérifié dans ce jeu). Texture SYMÉTRIQUE (u <-> v) : l'orientation d'une image sur un Beam
  n'est pas écrite dans la doc officielle, elle n'a donc pas d'importance ici.
- Écailles = 1 seul émetteur de particules (planche animée 4 x 4), pas 50 pièces.

## Pièges
- Banc : un mur d'un stud d'épaisseur cache les vraies profondeurs (0,5 au plus) ; les murs d'essai font 6 studs.
- Les finishers de couteaux ne sont PAS chargés d'avance par Finishers.client (seuls ceux de SkinsPremium le sont) : à signaler au pilote.
