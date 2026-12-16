# Journal de l'agent OUVERTURE (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_OUVERTURE.md`. Si la session s'arrête : relire ce journal et reprendre l'étape « en cours ».

## OÙ J'EN SUIS
| Étape | État |
|---|---|
| 1. Lecture (contrat, COMMUN, INTERFACES, DA, prompt, état des lieux, v4) | fait |
| 2. Lecture du code (Ouverture.lua, Caisses.lua, Vitrine.lua, Style.lua, Etat, LobbyCommun, Economie, ArenaMenu, Lumiere, caisses 3D) | fait |
| 3. Plan de la mise en scène 3D | fait (voir « Décisions ») |
| 4. Sons (synthèse numpy, WAV) | fait (11 WAV + SONS.md + script) |
| 5. Écriture du code (OuvertureOutils, OuvertureSons, OuvertureScene, Ouverture) | fait |
| 6. Caisses.lua (luck, raretés) | fait |
| 7. Patchs (ArenaMenu caméra ; pas de Style.lua) | fait |
| 8. Relecture + COMPTE_RENDU | fait (mission terminée) |

## Décisions (prises seul, le user ne suit pas en direct)
- Découpage : `Ouverture.lua` (API publique inchangée : jouer, jouerLot, ouvrirLot, enCours, differer, debutDemande,
  finDemande, outils, init ; file d'attente, interface 2D, boutons) + NOUVEAUX modules frères sous ClientLobby :
  `OuvertureScene.lua` (la scène 3D privée) et `OuvertureSons.lua` (sons AudioPlayer -> Wire -> AudioDeviceOutput).
  Ouverture.lua les charge lui-même (`script.Parent:FindFirstChild`), la liste ORDRE du chargeur ne change pas.
- Scène 3D privée loin de la carte (5200, 2600, 5200), boîte fermée (le soleil n'entre pas), Winter Lounge sombre :
  socle graphite + liseré champagne + anneau LED, fond en dégradé, lumières par rareté, Beam, particules, confettis.
  Post-effets À MOI (ColorCorrection + Bloom sous la caméra) : je ne touche JAMAIS à Lighting (Lumiere.lua le suit).
- Caméra : BindToRenderStep « LobbyOuverture » (Camera + 4), attribut joueur `OuvertureCaisse = true` pendant la scène
  (patch ArenaMenu pour qu'il ne remette pas la caméra en Custom). Interface du lobby cachée pendant la scène, mon propre
  ScreenGui « ArenaOuverture » (toast, confirmation, compteur de pièces).
- Honnêteté : les 3 secousses sont IDENTIQUES pour toutes les raretés (lumière blanche/couleur de la caisse) ; la vraie
  couleur n'arrive qu'au moment où la serrure cède, juste avant le couvercle, et c'est TOUJOURS la bonne. Seule la
  durée de ce dernier instant (et sa force) grandit avec la rareté : on n'annonce jamais mieux que ce qui sort.
- Luck : lue dans `Et.etat.luck = { m, fin, perm }` (INTERFACES §3) ; si absente -> rien d'affiché.
  `docs/lobby_v5/economie/API.md` pas encore écrit au moment de la lecture : je reste sur le format d'INTERFACES.

## Journal daté
### 2026-12-13
- Démarrage (premier lancement, dossier vide).
- Lecture finie (docs + code). Studio en Play chez le pilote : je n'y touche pas (lecture de la doc AudioPlayer seulement).
- Repères sons : audio/lobby_sons.py (outils, ré majeur, M400), revelations LB_Revele_* de -15 (COMMON) à -7,4 (LIMITED).
  Mes sons réutilisent ces outils (import par chemin, sans les modifier), même gamme, mêmes niveaux.
- Sons faits : docs/lobby_v5/ouverture/sons/ (OV5_Arrivee, Charge, Eclat_1/2/3, Envol, Scintille, Victoire,
  Jingle_Limited, Pop, Recap) ; M400 de -20 (Scintille) à -11 (Eclat_3), même échelle que les LB_. Ils COMPLÈTENT les
  sons déjà en ligne (Caisse_Secousse, Caisse_Declic, Revele_*...). IDs : table IDS d'OuvertureSons.lua (pas de patch
  de Style.lua : un fichier de moins à toucher).
- API.md d'ÉCONOMIE lu : Et.luck() / Et.luckActive() / Et.luckRestante(), C.texteLuck, C.formaterDuree, événement
  « luck » (raison « fin »), cotes avec `base` quand la luck > 1, `bloque` (pays restreint : rien d'affiché).
- Outil de vérification Luau téléchargé (luau-compile officiel) : son exécution a été REFUSÉE par le contrôle
  automatique ; fichiers supprimés. Je relis à la main + petit vérificateur maison (équilibre des blocs, nombre de
  locales) écrit en Python.
- Écrits : OuvertureOutils.lua (outils repris de la v4 + pose groupée BulkMoveTo pour le workspace),
  OuvertureSons.lua (AudioPlayer -> Wire -> AudioDeviceOutput, voix en tourniquet, jetons, secours).
- Reprise après coupure (limite d'usage) : fichiers vérifiés entiers (Outils 899 lignes, Sons 277), rien à moitié écrit.
- Écrit : OuvertureScene.lua (salle fermée, socles, vraie caisse posée d'un bloc, objet en 3D à la bonne taille, fond
  teinté avec halo + rayons centrés derrière l'objet, cône du projecteur, rayons qui fuient, pilier, gerbes, onde de
  choc, étoiles, 80 confettis 3D en réserve, neige, post-effets à la scène, caméra douce + secousses).
- Ajouté à OuvertureOutils : O.luck(Et) (lecture prudente de la luck), O.textesLuck, O.bandeauLuck (même bandeau dans
  le menu des caisses et pendant l'ouverture).
- Réécrit : Ouverture.lua (déroulé sur une ligne du temps en temps de scène + événements calés sur les sons en temps
  réel ; passer = x3 puis résultat ; OPEN ALL : petites ouvertures qui accélèrent, la meilleure EPIC+ a son moment ;
  récapitulatif ; boutons repris de la v4 avec mon toast / ma confirmation ; compteur de pièces qui n'affiche les pièces
  d'un doublon qu'à la révélation ; fermeture en fondu ; urgence = fermeture immédiate + rejouer ce qui n'a pas été vu).
  Choix : pas d'ouverture pendant la file du match (Pret) ni pendant la vitrine : elle attend son tour.
- OuvertureOutils : luck et bandeauLuck ajoutés à O.outils (le menu des caisses s'en sert).
- Caisses.lua : bandeau de la luck en haut des chances, ancien % barré (champ base), majLuck chaque seconde + à chaque
  changement d'état, événement « luck » (« Your luck has ended » + chances redemandées). Aucune trace STANDARD/UNCOMMON
  affichée dans le fichier (vérifié).
- Patch : patchs/ArenaMenu.client.lua.json (ajoute `and joueur:GetAttribute("OuvertureCaisse") ~= true`), vérifié en
  l'appliquant sur une copie en mémoire (1 seule occurrence).
- Vérificateur maison (scratchpad, Python de Blender) : testé sur du code cassé exprès (il trouve blocs, parenthèses,
  noms inconnus), puis 0 erreur sur Ouverture / OuvertureScene / OuvertureOutils / OuvertureSons / Caisses ; locales
  max 66 dans un bloc principal (limite ~200), 39 dans une fonction. Croisement des appels entre modules : tout existe.
- Corrections de relecture : caisse STARTER pour le décor quand un objet arrive sans caisse ; OPEN ALL : écart de
  chute 0,05 s (la 5e caisse est posée avant la 1re secousse) ; téléphone : textes du résultat et cartes plus haut
  (les boutons de 46 px réels ne les chevauchent plus) ; LIMITED : pas de ligne vide sous le nom, tampon aussi quand on
  a filé au résultat dans un OPEN ALL.
- COMPTE_RENDU.md écrit. FIN.
