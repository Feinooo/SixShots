# Compte rendu de l'agent DÔME (LOBBY v5)

**Ce qui est fait.** Tout le haut du lobby (au-dessus de z = 20) refait en « salon d'hiver » : un bandeau vitré tout
autour sur le haut des murs (on voit dehors), une couronne (dessous en bois clair, bord champagne, 2 filets de lumière
chaude), une grande coupole de verre ronde portée par une résille de losanges graphite qui se resserre vers l'oculus,
une lanterne de verre au sommet, une sculpture de lumière (halo fixe + 2 anneaux qui tournent lentement en sens
contraires + cristal de glace qui pivote), 6 grappes de globes givrés lumineux, de la neige posée dehors. Ciel maison
« heure bleue » : aurore au-dessus du portail PLAY, lueur pêche au sud-ouest, étoiles, montagnes enneigées.
Le lobby est FERMÉ : 14 boîtes invisibles dans l'épaisseur des murs (z 19,5 -> 58) + un couvercle (z 55 -> 58) ;
60 000 rayons tirés de l'intérieur : 0 fuite. Aucun visuel n'a de collision (personne ne monte sur une nervure).
Budget : 23 644 triangles, 14 MeshParts (le plus gros 5 760), 6 lumières, 5 émetteurs de neige (~710 flocons au plus).

**Fichiers** (`blender/lobby/v5_dome/`) : `LV5_Dome.fbx`, `dome_donnees.json`, `ciel/Ciel_{Ft,Bk,Lf,Rt,Up,Dn}.png`
+ `ciel/ciel.json`, `textures/flocon.png`, `verifs.txt`, `LV5_Dome.blend`, scripts `dome.py` + `ciel.py`, rendus
`rendus/plafond.png`, `plafond_zenith.png`, `plafond_bord.png`, `exterieur.png`, `ensemble.png` (avec la planche de
LOBBY 3D), `ciel.png`, `ciel_controle.png`. Journal : `docs/lobby_v5/dome/JOURNAL.md`. Aucun patch, aucun texte affiché.

**À téléverser par le pilote** : `LV5_Dome.fbx` (14 MeshParts, noms exacts), les 6 faces du ciel (Images), `flocon.png`.
Le dessous de la couronne (`Dome_Bois`) prend la SurfaceAppearance `LV5_bois_couleur` de LOBBY 3D (UV en studs / 4).

**À brancher (agent MONDE / NOËL)** : objets + familles + propriétés, 15 collisions, marqueurs, anims : `dome_donnees.json`.
Ciel et éclairage du lobby : `ciel/ciel.json` (côté client, au lobby seulement, rendu en match comme aujourd'hui).
Neige qui tombe dehors : `effets` du JSON (1 Part invisible par marqueur `Marqueur_Dome_Neige_*` + ParticleEmitter,
coupé en match). Les lampes = marqueurs `Lumiere_Toit_1..6` (Portee 24, Eclat 0,9) : Lumiere.lua les allume déjà
(et la cascade du retour de match) ; `Puits_Lumiere` gardé sous la sculpture. Pivots : `Marqueur_Pivot_Dome_*`.

**Choix faits seul** : 6 lampes au lieu de 12 (budget <= 6, Lumiere.lua s'adapte au nombre) ; verre et givre sans ombre
portée (la salle reste claire, les nervures dessinent la résille au sol) ; soleil haut (ClockTime 14,6) caché pour une
salle lumineuse sous un ciel de crépuscule (variante « soirée » dans ciel.json) ; collision à r >= 45,2 partout (gabarit
du sapin) ; montagnes et lueur peintes dans le ciel (pas de terrain).

**À vérifier en jeu (Play)** :
1. Au centre, face au portail PLAY : l'aurore est au-dessus de lui, la lueur pêche derrière à gauche ; pas de couture
   entre les faces du ciel (sinon `Sky.SkyboxOrientation`, voir ciel.json).
2. Le verre à Transparency 0,70 laisse voir le ciel (si trop laiteux : 0,75) ; rien ne scintille (tri des transparents).
3. Les anneaux et le cristal tournent (lentement) ; les globes et filets ne bavent pas trop (Bloom 0,4).
4. Lobby fermé : saut + glissade le long des murs et dans les coins, persos géants : personne ne sort par le haut.
5. Neige : visible par le bandeau vitré et au-dessus de la lanterne, jamais DANS la salle ; coupée en match.
6. Perfs sur téléphone (14 MeshParts, ~710 particules : au besoin moitié du débit sur mobile).
