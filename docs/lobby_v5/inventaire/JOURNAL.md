# Journal de l'agent INVENTAIRE (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_INVENTAIRE.md`. Mes fichiers : `src/StarterPlayerScripts/ClientLobby/Inventaire.lua`,
`Vitrine.lua`. Patchs : `docs/lobby_v5/inventaire/patchs/` (aucun : pas besoin).

## Où j'en suis
| Étape | État |
|---|---|
| 1. Lecture (contrat, COMMUN, INTERFACES, prompt, état des lieux, captures, contrat v4) | FAIT |
| 2. Lecture du code (Inventaire, Vitrine, Style, Etat, LobbyCommun, Panneaux, Boutique merci, Economie possede) | FAIT |
| 3. Inventaire : clic = sélection, héros, APERÇU seul accès à la vitrine, couleurs cliquables | FAIT |
| 4. Vitrine : couleurs génériques, prix R$ 10, BUY / GET <BASE> FIRST / EQUIP | FAIT |
| 5. Patchs (si besoin) | FAIT (aucun) |
| 6. Relecture ligne à ligne, cas limites (blocs, noms inconnus, ordre des déclarations : scripts) | FAIT |
| 7. COMPTE_RENDU.md | FAIT |

## Décisions
- Une seule règle pour les couleurs, dans Inventaire.lua, exposée aux autres (Vitrine, et Boutique si elle veut) :
  `M.famille(id)`, `M.couleur(id)` (infos d'achat), `M.acheterCouleur(id)`, `M.achatEnCours()`,
  `M.couleurPastille(id, genre)`, `M.baseDe(id)`, `M.commentObtenir(id, genre)`.
  Elle lit `C.baseDe / C.couleursDe / C.peutAcheterCouleur`, `objet.produit / teinte`, `Lobby.ca` (agent ÉCONOMIE,
  API.md §1) ; repli propre tant qu'ils n'existent pas : champ `base` des objets, sinon les couleurs du RGX (préfixe
  RGX_, base RGX_Green) — repli isolé dans UNE fonction (baseDe), utilisé seulement si aucun objet n'a de champ `base`.
- Couleur pas à lui : prix « R$ 10 » (pilule à côté de la rareté) + BUY  R$ 10 si la base est à lui ; sinon
  « GET <BASE> FIRST » (va là où on obtient la base, ou montre la base si elle n'a pas de menu). Couleur possédée sans
  la base : OWNED + GET <BASE> FIRST, SAUF couleur gardée d'avant la v5 (`Lobby.ca`) : équipable (règle ÉCONOMIE).
- MODE TESTEUR (tout débloqué) : sur une couleur pas vraiment à lui, on montre QUAND MÊME le vrai parcours (BUY / GET
  BASE FIRST, pour pouvoir tester l'achat) + un 2e bouton EQUIP (le serveur laisse équiper en mode testeur).
  Pastilles : pleines = vraiment possédées, cadenas sinon (même en mode testeur).
- Couleur de pastille générique : champ `teinte` (Color3) de l'objet s'il existe, sinon attribut `Teinte` ou
  `AccentRGX` du modèle, sinon la couleur dominante du modèle (calculée une fois), sinon la rareté.
- Une famille (base + couleurs) = UNE carte dans la grille ; la carte montre la couleur choisie (sinon l'équipée,
  sinon une possédée) ; elle garde sa place dans la grille quand on change de couleur (ordre calculé sur la famille).
- Héros : rangée de pastilles sous l'arme (défile de côté s'il y en a beaucoup), 46 px au doigt / 38 px souris ; la
  vue 3D rétrécit d'autant. Petit rebond de la vue 3D quand l'arme choisie change (on voit que le clic a marché).
- Un tap sur l'arme qui tourne ne fait plus que la tourner (PREVIEW = seul chemin vers la vitrine).
- BUY : anti double clic 1,5 s (« ... ») partagé inventaire / vitrine ; erreurs du serveur affichées telles quelles
  (toast dans l'inventaire, texte rouge dans la vitrine) ; la couleur livrée, Et.surChange passe le bouton à EQUIP.

## Journal daté
### 2026-12-13
- Démarrage (pas de reprise : dossier vide). Lecture des docs et du code.
- ÉCONOMIE n'avait encore rien publié : je code contre INTERFACES §2 avec repli.
- Inventaire.lua : section couleurs génériques (baseDe, couleursDe, famille, infoCouleur, couleurPastille, equipable,
  construireIds), commentObtenir (branche couleur), acheterCouleur, cartes (clic = choisir, points de famille),
  héros (pastilles, prix, BUY / GET BASE FIRST, EQUIP testeur, plus de tap -> vitrine, rebond), exports.
- API.md d'ÉCONOMIE paru : ajouté la règle « couleurs gardées d'avant la v5 » (Lobby.ca), `teinte` déjà lue.
- Vitrine.lua : plus de RGX_ORDRE / RGX_SECOURS / estRGX ; pastilles de la famille ; prix ; bouton à modes
  (equiper / acheter / aller) ; EQUIP testeur ; place des pastilles selon leur nombre (et sous SHERIFF / KNIFE si
  bundle sur petit écran) ; texte du bouton sur une ligne qui rétrécit.
- Bug évité : S.apercuArme vide la ViewportFrame (ClearAllChildren) -> l'UIScale du rebond est recréée à chaque arme.
- Vérifs hors Studio (scripts dans le scratchpad) : blocs/parenthèses équilibrés, aucun nom inconnu, ordre des
  déclarations OK, fins de ligne LF, < 150 locales au niveau 0 (Inventaire ~100, Vitrine ~120).
- Retour du pilote (test en Play) : un clic sur une pastille de couleur du héros FERMAIT l'inventaire (UIOuverte ->
  false). Cause : majCouleursHeros détruisait et refaisait toutes les pastilles à chaque changement de couleur choisie,
  donc la pastille cliquée disparaissait pendant son propre Activated et le clic « traversait » jusqu'au bouton du
  dessous (le voile de Panneaux, qui ferme le panneau). Les cartes, elles, ne sont jamais détruites (d'où : clic sur
  carte OK). Correction : les pastilles ne sont refaites que si la FAMILLE change (clic sur une autre carte) ; sinon
  mises à jour sur place (contour, voile, cadenas, point vert). Même correction dans la vitrine (majPastilles), où le
  clic traversait jusqu'à la zone de glisser (sans effet visible, mais même défaut).
- Clés affichées par mes fichiers absentes de fr.lua : COMMON, « WINTER 2026  #{1} / {2} », « Get {1} first »
  (serveur), Classic, + mes 5 textes nouveaux.
