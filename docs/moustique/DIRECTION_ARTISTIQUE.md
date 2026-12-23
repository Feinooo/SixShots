# Skin « MOSQUITO » (MYTHIC depuis le 2026-12-23) : direction artistique (2026-12-23)

Document commun au modèle du revolver, aux objets des finishers, aux sons et au code. Le cahier des charges du user (mot pour
mot) est l'annexe de `C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_vip_couleurs_moustique.md` : **il fait
foi, lis-le en entier d'abord**. Ce document choisit une réponse à ce cahier des charges.

Revolver seul (couteau Classic). Nom affiché **MOSQUITO**, identifiant partout `Mosquito`. Tout est dessiné par nous : aucune
forme, texture, son ni nom repris d'un autre jeu. Les photos de vrais moustiques servent à comprendre l'anatomie ; elles
n'entrent **jamais** dans le dépôt.

## 1. L'idée en une phrase

**Un moustique tigre devenu revolver : une aiguille laquée de nuit qui BOIT à chaque kill.** Sa lumière ne sort pas par le
canon comme chez les autres : elle **remonte** de la pointe de l'aiguille vers le corps de l'arme, qui se gorge, et ses ailes
s'ouvrent peu à peu.

## 2. L'anatomie = l'arme (chaque détail a une raison d'être)

| Sur l'insecte | Sur le Sheriff |
|---|---|
| la trompe, longue et fine, dans son fourreau | le **canon** : fourreau laqué effilé, ouvert sur le dessus, l'**aiguille** de métal sombre poli à l'intérieur, qui dépasse à la bouche |
| les deux palpes, de chaque côté de la trompe | deux lames courtes et courbes de part et d'autre de la bouche, qui s'écartent au tir |
| les deux gros yeux à facettes | deux dômes à facettes hexagonales, un sur chaque flanc, à l'avant de la carcasse, juste devant le barillet |
| le thorax bossu | l'arrière de la carcasse, bombé, **vu de face par le joueur** : 5 plaques (tergites) qui se recouvrent ; entre elles, la lumière |
| l'abdomen qui se gorge | le **barillet** : 6 chambres bien visibles, et sur son pourtour 6 **ampoules** de sérum lumineux, une par balle |
| les ailes longues et étroites, aux nervures fines | deux ailes translucides (une par flanc, en deux feuillets), attachées au-dessus de l'avant du barillet, couchées le long du canon |
| les pattes fines aux genoux hauts, rayées de blanc | 4 pattes repliées le long du dessous du canon, le pontet (une patte recourbée), et le **chien** (la patte arrière relevée) |
| l'abdomen annelé | la crosse : segments qui se recouvrent, rayés, pleine en main |

C'est un **vrai revolver** : canon, carcasse, barillet à 6 chambres percées, chien, détente, pontet, crosse, mire. À 3 m, on dit
« revolver » d'abord, « moustique » une seconde après.

## 3. Ce qui le sépare des autres skins

| Skin | Son terrain à lui | Donc, sur le MOSQUITO |
|---|---|---|
| **RGX Crimson** (le plus gros piège) | noir mat cyber, cage de rails droits, fenêtres de néon rouge alignées, douille orange | **aucune ligne droite de néon**, aucune fenêtre rectangulaire, aucun rail ; courbes, segments, gouttes et nervures ; laque **brillante** ; rayures argentées ; ailes |
| Crimsonite, Obsidian, Specter | blocs anguleux, plaquettes, traits de néon | silhouette bossue et effilée, aucune carcasse en bloc |
| Gaia | ivoire, branches tressées, cristal rouge taillé, veines rouges peintes, ailettes de bois | jamais d'ivoire ni de cristal ; les nervures sont **dans les ailes** (relief), pas peintes sur la carcasse |
| Requiem | gris argent gothique, losanges violets, griffes au bout du canon, linceuls | le violet n'est qu'un **reflet** (irisation, bord des ailes) ; pas de losange, pas de tissu, pas de pointe gothique |
| Reckoning | marbre noir veiné d'or, œil humain, lame, balance | aucun or, aucun marbre ; les yeux sont des dômes à **facettes**, sans pupille |
| Valkyrie | ailettes mécaniques blanches et cyan | ailes **organiques**, translucides, nervurées, longues et fines |
| Seraph (finisher) | deux ailes qui s'ouvrent dans le dos de la victime | jamais d'ailes dans le dos d'une victime |
| Specter (finisher) | corps dissous en rubans d'ombre | jamais de rubans : des **insectes**, un par un lisibles |
| Dawnlotus | fleur sur le flanc qui s'ouvre avec la série, libellule | pas de fleur, rien de rose ; nos insectes sont des moustiques fins, sombres et rouges |

**Signature vue de loin** : noir laqué + **anneaux argentés** (le moustique tigre) + deux ailes fumées + une lueur de grenat.

## 4. Palette (sRGB 0-255)

| Rôle | Couleur | Matière | Part visible |
|---|---|---|---|
| Laque « chitine » | noir profond bleuté (34, 32, 42), reflets d'huile violet (74, 46, 104) et bleu nuit (38, 52, 92) sur les bombés | non métal ou métal ≤ 0,35, rugosité 0,30-0,38 : elle **brille** sans devenir un miroir | 48 % |
| Anneaux « tigre », genoux des pattes | argent lunaire (206, 212, 224) | métal 0,6, rugosité 0,38 | 9 % |
| Aiguille, barillet, détente, mécanique | acier noir poli (96, 98, 112) | métal 0,85, rugosité 0,34 | 15 % |
| Membrane des ailes | fumé translucide (128, 96, 140), pointe et bord grenat (170, 40, 66) | pièce translucide, couleurs de sommet | 15 % |
| Nervures des ailes | bronze rosé sombre (150, 74, 84), le jeu les allume en rouge | relief fin opaque | 3 % |
| Sérum (ampoules, lumière du thorax, yeux) | grenat lumineux : éteint (70, 8, 20), allumé (255, 34, 58), plein feu (255, 96, 92) | néon réglé par le jeu | 8 % |
| Accent violet | (150, 70, 255) : pointe des ailes à 5 kills, lueur des yeux, étincelles | effets seulement | 2 % |

Le sang et le venin restent une **idée** : un sérum lumineux, propre, dans du verre. Jamais d'éclaboussure, de coulure, de plaie
ni de matière visqueuse.

## 5. Ce qui bouge

- **Ampoules** : la balle tirée vide son ampoule (elle s'assombrit). À la recharge elles se remplissent une par une.
- **Thorax** : une bande de lumière de plus par kill de la vie (1 à 5) ; à 5 et plus, il bat lentement, comme un cœur.
- **Ailes** : couchées à 0 kill, elles s'ouvrent d'un cran par kill (jamais au point de gêner la vue : 40° au plus en
  jeu) ; frisson bref à chaque kill ; à 5 et plus elles vibrent par **petites salves**, bord violet. En visée elles se
  recouchent. Grandes ouvertes (75°) seulement à l'inspection.
- **Palpes et aiguille** : au tir, l'aiguille avance de quelques millimètres et les palpes s'écartent ; retour en 0,15 s.
- **Pattes** : elles s'agrippent (quelques degrés) au tir, s'étirent à l'inspection et pendant une attente.
- **La gorgée** (à chaque kill) : une perle de lumière remonte de la bouche du canon jusqu'au thorax.

**Rien ne pend**, sur aucune couleur : pas de charme, de chaîne, de goutte suspendue, de fil. Tout est fixé des deux bouts, ou
tient droit et raide.

## 6. Gestes (codés par le pilote) ; **la main gauche n'apparaît jamais à l'inspection**

- **Sortie (0,85 s)** : l'arme monte en une courbe en S très douce, comme un insecte qui se pose ; calée à 0,40 s ; les
  ailes s'ouvrent et se referment dans un souffle (0,42 → 0,66) ; chien armé à 0,50 s.
- **Inspection (4,40 s)**, main droite seule, l'arme ne quitte jamais la main : flanc gauche vers soi, le barillet fait un
  tour lent et les 6 ampoules s'allument (0,45 → 1,05) ; **les ailes se déploient en grand** (1,20 → 1,50), on incline le
  poignet, la lumière passe au travers ; elles se recouchent (2,05) ; on roule le poignet, le canon défile sur toute sa
  longueur, la gorgée remonte (2,20 → 2,80), flanc droit ; **un seul tour autour de l'index** (3,05 → 3,55), souple ;
  dernier frisson d'ailes (3,75) ; calée (4,05). Trois ou quatre petits moustiques de lumière tournent autour (1,30 →
  3,40) ; l'un se pose sur la bouche du canon, puis s'en va.
- **Attente « toilette » (2,30 s)** : les pattes avant se frottent, les ailes frissonnent deux fois.
- **Attente « visiteuse » (2,60 s)** : un moustique de lumière arrive, se pose sur le canon, les ailes de l'arme lui
  répondent, il se dissout en étincelle.
- **Recharge (2 s)** : le barillet bascule, les 6 douilles s'évaporent en brume sombre ; pointe vers le bas, l'arme **boit** :
  6 perles remontent l'aiguille et remplissent les ampoules une à une ; coup de poignet, le barillet se referme ; frisson.

## 7. Univers sonore

Un insecte **surnaturel et luxueux** : froissements d'ailes graves et feutrés (battement 45 à 110 Hz, jamais le « bzzz » aigu
de 400 à 700 Hz qui agace), verre fin, liquide qui monte dans un tube, cœur sourd, clics de métal précis. **Aucun
bourdonnement continu** : chaque battement d'ailes dure moins de 0,5 s. La détonation reste nette et prioritaire.
Couleur musicale : si bémol phrygien, tendu ; le 5e kill se résout sur une quinte pleine (si bémol, fa).

## 8. Les deux finishers

**Normal, « LAST BITE » (2,60 s)**
- 0,00 : un point de grenat s'allume sur la victime, là où la balle a touché ; le corps se fige.
- 0,10 → 0,90 : une douzaine de moustiques de lumière arrivent en spirale serrée et se posent un à un sur elle (petits tacs) ;
  à chaque pose, une onde grenat court sur le corps, qui devient une **silhouette laquée noire** aux nervures de lumière.
- 0,90 → 1,55 : ils boivent ; la lumière des nervures remonte vers la poitrine et s'y ramasse en une perle qui bat deux fois.
- **1,65** : la silhouette **éclate en une nuée** d'une quarantaine de petits moustiques qui montent en gerbe et s'éteignent ; la
  perle devient une fine onde ronde. 1,65 → 2,60 : les derniers s'éloignent, plus rien au sol.

**Spécial, à 5 kills et plus, « THE QUEEN » (3,80 s)**
- 0,00 → 0,55 : l'essaim se rassemble au-dessus de la victime et **forme la Reine** : un moustique géant, élégant, noir laqué
  rayé d'argent, ailes immenses et translucides, environ 13 studs d'envergure, au-dessus et derrière la victime.
- 0,60 / 0,70 / 0,80 / 0,90 / 1,00 / 1,10 : ses 6 pattes se posent autour de la victime comme une cage fine (6 tacs) ; elle la
  soulève un peu.
- 1,25 : sa trompe descend, une **aiguille de lumière** touche la victime (contact lumineux, aucune blessure).
- 1,30 → 2,35 : trois longues gorgées (1,40 / 1,75 / 2,10) ; son abdomen annelé se remplit de lumière, grenat puis violet ; la
  victime pâlit en une silhouette de verre fumé.
- 2,40 → 2,55 : silence, les ailes se lèvent.
- **2,55** : un seul battement d'ailes : la silhouette et la Reine éclatent ensemble en une nuée d'insectes de lumière, onde
  ronde au sol. 2,55 → 3,80 : la nuée monte et s'éteint.

Règles : tout reste dans un rayon de 8 studs, translucide, jamais devant les yeux d'un joueur vivant, invisible derrière un mur,
rien ne reste au sol. Un cran sous les MYTHIC (Juge du Reckoning, cathédrale du Requiem), nettement au-dessus des EPIC. Beau et
inquiétant, jamais dégoûtant : pas de gros plan de bouche, pas de poils, pas de grouillement au sol.

(2026-12-23) Le Mosquito est passé MYTHIC : la phrase « un cran sous les MYTHIC » date du moment où il était LEGENDARY, et ses
effets ont été faits pour ce niveau.
