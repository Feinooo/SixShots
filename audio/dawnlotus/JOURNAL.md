# Journal « DAWNLOTUS » (sons), pour reprendre si coupé

- 2026-12-22 : contrat + direction artistique + scripts existants lus (watergun, wyrmfire, requiem, basique, epic_v2).
- Choix de départ :
  - outils importés : `audio/basique_sons.py` (bs) et `audio/watergun_sons.py` (ws) ; rien n'est modifié ; `sys.dont_write_bytecode`.
  - corde = vrai guide d'onde Karplus-Strong (bs/epic_v2 utilisaient 5 sinus « harpe » en D5-G6) : registre plus GRAVE
    (D3-A5), plectre, caisse en bois, 2 brins désaccordés, petit glissé -> ne doit pas rappeler Kitsune / Seraph.
  - goutte = impact + bulle dont la hauteur monte + modes de la jarre (inharmoniques, courts) : jamais une cloche FM.
  - cibles de niveau (mesurées sur les WAV existants, `sonie` = pondération K de wyrmfire_sons.py) :
    Tir_Couche R150 -18,9 crête <= -8 | Tir_Meca R150 -17,1 | Vide R150 -20,2 | Sortie sonie -19,8 | Recharge -22,7 |
    Inspect -18,8 | Attentes -20,8 / -20,2 | Kills S400 -12,6 / -11,4 / -9,9 / -8,5 / -7,0 (HQ_Kill_5 = -6,4) |
    Finisher -17,5 (HQ -17,0) | Spécial -16,5 (HQ -16,2).
- Étape suivante : écrire `dawnlotus_sons.py` (timbres, puis les 15 sons), mesurer, 3 tours de critique, SONS.md, COMPTE_RENDU.md.
- `dawnlotus_sons.py` écrit (timbres + 15 sons + mastering + mesures + SONS.md + PNG) ; 1re génération complète OK (30 s).
  Lancement : python Blender `-I audio/dawnlotus/dawnlotus_sons.py [noms...] [--couches]`.
- Corde vérifiée : justesse +1 cent de ré3 à la5. Goutte vérifiée : la hauteur monte (ré3 : 124 -> 147 Hz).
- Tour 1 (à faire) : écarts > 10 ms (pétales de l'inspection, froissement de la sortie, petites gouttes, 1re replongée), sons
  un peu sombres (centre 420-900 Hz), tir : R150 -20,1 (cible -18,9) malgré le limiteur.

## Tour 1 (fait)
- Cordes : double décroissance (pincée franche puis queue), plectre plus fort ; elles ne tiennent plus comme un orgue.
- Gouttes : une seule voix (bulle qui monte puis jarre), plus de battement qui creusait l'enveloppe.
- Pétales : bande plus étroite qui glisse (ouvre = monte, ferme = descend), frémissement plus creusé.
- Tir : moins de grave (63 % -> 28 % sous 200 Hz), queue de gouttes sans hauteur fixe (pas de mélodie répétée à chaque coup).
- Recharge : 6 graines = 6 pétales séparés. Inspection : pétales et gouttes devant, cithare derrière.
- Éclosions : `depart()` donne un instant franc.
## Tour 2 (fait)
- Étagère de présence (> 1,3 kHz) et `arrondi` (pointes < 1 ms) avant le limiteur : tir R150 -18,9 atteint, kill 5 S400 -7,4.
- Cordes pincées à 0,235 de la longueur ; kills vérifiés : toutes les notes à ±5 cents, chaque note ressort de la précédente.
- Kill 5 : flûte jusqu'au ré6, pluie D/F#/A.
## Tour 3 (fait) : la mesure elle-même remise en cause
- Défaut trouvé : bs.attaque ne cherche qu'à ±15 ms de l'instant demandé, et j'avais changé la bande / le mode de quelques mesures entre deux
  passes. L'écart était donc borné d'avance. Ajout d'un détecteur À L'AVEUGLE (`attaques_aveugles`, mêmes réglages partout) + témoin au hasard :
  62 / 62 attaques du contrat à ±10 ms (pire 4 ms), hasard 36 %. SONS.md donne maintenant cette mesure en premier.
- Richesse des kills plate (14/15/15/15/15) : kill 1 et 2 dépouillés (présence, fwip, plectre) -> 12/14/15/15/15. Ça plafonne à partir du 3.
- Sortie : l'eau s'entend dès le début. Kill 5 : limiteur ramené de 6,5 à 3,5 dB. Flûte du Spécial : arrivée au ré6 mesurée en hauteur.
- Reproductible : une 2e génération donne les mêmes WAV à l'octet près.
- Restes : écoute humaine ; kill 5 proche du Kitsune en équilibre spectral (5,2 dB, autant que Kitsune-Seraph) ; corde A5 du kill 5 masquée.
## ÉTAT : TERMINÉ (15 wav + 15 png + SONS.md + COMPTE_RENDU.md)
## Retouche demandée par le pilote (faite) : DL_Kill_5 et DL_Kill_1 seulement, les 13 autres WAV inchangés (md5)
- Kill 5 : réglages dans la table K5. Whoomp effacé à 0,12 ; chaque corde tient ~49 ms puis s'efface devant la suivante ; `disperser` (raideur de la
  corde) donne du corps sans limiteur ; flûte à 0,535 après la dernière corde (0,485) ; bol 5 dB plus bas pendant l'arpège ; bol grave ré2 ensuite.
- L'arrondi et la saturation du mastering réduisent aussi les pointes : c'est la réduction TOTALE qui est comptée (2,9 dB), pas le seul limiteur (0).
- Kill 1 : cible S400 -13,6 (1 dB plus bas), rien d'autre.
- Bols (ré3, ré2) qui s'effacent de 1,40 à 1,95 : la goutte finale (2,02) ressort de 12 dB (9 avant). Registre 5,0 octaves (kill 4 : 4,2).
