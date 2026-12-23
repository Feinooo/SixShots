# Proposition : plus jamais une arme blanche

## 1. La solution en quatre morceaux

| # | Quoi | Où | Ce que ça règle |
|---|---|---|---|
| A | **Teinte d'attente** : une pièce texturée n'est plus blanche, elle a la couleur de son skin (corps, crosse) | `ArenaServer`, `CouleursSkins.habiller` | le blanc, partout à la fois (tout vient d'`ArenaModeles`) |
| B | **`PretChargement`** : une file unique qui montre les textures d'avance dans de petites vues cachées, dans le bon ordre | nouveau ModuleScript | le retard |
| C | **Écran de chargement** : attend SES armes, barre = vrai compte, bouton SKIP | `ChargementLangue` | le lancement |
| D | **Gabarits** : une seule SA par arme, avec l'identifiant de son paquet | `code/edit_gabarits.lua` (Edit) + `ArenaServer` | 30 paquets → 1 (si la mesure 01 le confirme) ; savoir si un paquet est arrivé ou refusé |

`ArenaJeu` (ClientJeu) ne change pas : aucune variable locale de plus. A, B et C marchent sans D, un peu moins précisément.

Pourquoi des vues cachées : c'est le seul moyen, puisque `PreloadAsync` ignore les SA. Le principe est déjà essayé dans le jeu
(`CouleursSkins.chauffer`, une vue de 4 px, « tout de suite si préchauffée ») ; ici il sert à tout, avec un ordre et des limites.

**Réserve sur A** : ces skins sont en `Opaque`. Je ne sais pas si leur teinte se voit pendant l'attente (mesure 04, cas B). Si elle ne se
voit pas, il faudra passer leurs gabarits en Overlay, donc fabriquer environ 45 paquets neufs ; voir §6 avant.

## 2. L'ordre

1. Ce qui est montré maintenant : arme et couteau équipés ; pour un nouveau, les 5 Sheriffs du choix de départ ; héros de l'inventaire,
   vitrine, objet gagné dans une caisse.
2. Les armes des autres joueurs, dès leur entrée (attribut « Skin »), et le module de leur finisher ; au début d'un match, les 15 skins de
   base que peuvent porter les bots. En ouvrant une arme : ses couleurs voisines.
3. Tout ce qu'il possède, du plus rare au plus courant.
4. Les couleurs des skins qu'il possède ; les skins de base.
5. Tout le reste.

En match : seulement 1 et 2, une arme à la fois. Sous l'écran de chargement : 1 à 3. Les ordres 4 et 5 ne tournent qu'au lobby, jamais pendant
l'ouverture d'une caisse.

## 3. L'écran de chargement

- Étapes 1 à 4 comme avant (0 à 28 %), la file des armes démarre dès l'étape 2, donc en parallèle.
- De 28 à 96 % : « LOADING REVOLVERS...  7 / 12 », une arme arrivée = un cran. Le total est fixé une fois pour toutes : la barre ne recule pas.
- Il s'arrête dès que tout est passé, sinon : 24 s au total, ou 8 s sans qu'aucune arme n'arrive, ou SKIP (bouton après 9 s, recommandé par
  Roblox pour les longs chargements). Dans tous les cas la file continue au lobby.
- Au plus 30 armes attendues sur PC, 10 au doigt ; le reste suit.

## 4. Limites PC / téléphone (table `CFG` du module ; valeurs de départ, à régler)

| Réglage | PC | Doigt | Mesure |
|---|---|---|---|
| Armes à la fois : écran / lobby / match | 8 / 4 / 1 | 4 / 2 / 1 | 03, 09 |
| Temps au plus par arme | 4 s | 6 s | 03 |
| Armes gardées « au chaud » (vue de 4 px) | 20 | 6 | 05 |
| Mémoire en plus avant d'arrêter le fond | 600 Mo | 150 Mo | 05 |

Au-delà de la limite de mémoire : toutes les vues sauf celles des armes équipées sont retirées, pause de 15 s ; après 4 fois de suite, le
fond s'arrête jusqu'au prochain retour au lobby. Ce que le joueur demande passe toujours. `TOUT = false` coupe l'ordre 5 (forfait mobile).

## 5. Là où une arme s'affiche

- **Inventaire et vitrine** : texture prête → changement immédiat. Sinon elle passe devant tout le monde, l'arme d'avant reste 0,35 s au plus,
  puis la nouvelle arrive dans sa teinte. Le nom, le prix et les boutons changent tout de suite. En cliquant vite, seule la dernière est montrée.
- **Étagères de la boutique 3D** : l'arme change seulement quand la suivante est prête ; un paquet refusé n'y est jamais exposé.
- **Caisse** : l'objet gagné part en tête de file dès la réponse du serveur, pendant l'animation.
- **Match** (la sienne, les autres, les bots, le HUD) : préparées d'avance, teinte en attendant. Aucun délai ajouté au tir ni au kill.
- **Finishers** : l'arme du tueur est déjà prête ; les objets du finisher se préchargent dès que son porteur entre dans le serveur.
- **Pièces unies et ViewportFrame** : rien à charger ; la teinte corrige aussi les pièces métalliques des aperçus (DIAGNOSTIC §5).

## 6. Quand un paquet échoue (429, « Failure », « TimedOut », « No asset content representation »)

1. La vue est retirée, la place est libérée, l'arme compte comme « passée » : la barre avance, personne n'attend.
2. Elle garde sa **teinte**, jamais du blanc.
3. Nouvel essai après 3, 8, 20, 120 puis toutes les 300 s, avec une vue neuve. (Un développeur affirme qu'un échec reste en cache toute la
   session : ces essais peuvent donc ne servir à rien ; ils ne coûtent presque rien.)
4. Après 3 refus elle est notée « refusée » (`P.rapport()` donne la liste).
5. Secours prêt mais **éteint** (`SECOURS_IMAGE`) : l'arme refusée porte sa carte couleur en image simple, qui ne passe pas par les paquets et
   se précharge. Vraies couleurs, sans reflets de métal. À allumer seulement si la mesure 06 montre que ces armes ne s'affichent jamais.

La file ne voit un refus que si l'attribut « Paquet » est posé (`edit_gabarits.lua`). Sans lui, elle montre la texture jusqu'à ce que la file
de Roblox se calme et la suppose arrivée.

| Résultat de la mesure 06 | Réglage |
|---|---|
| Refus sans effet visible | `CROIRE_REFUS = false` |
| La texture arrive plus tard | ne rien changer |
| Jamais de texture | `SECOURS_IMAGE = true`, puis refaire ces paquets (mesure 07) |

**Ne pas convertir les skins de base en Overlay** avant d'avoir vu, avec les mesures 02, 06 et 07, qu'un paquet neuf marche en jeu.

## 7. Ordre d'installation

1. Mesures **01** et **06** (puis 04, 02, 05, 03, 08 ; 07 si besoin). Garder les textes renvoyés.
2. `ReplicatedStorage.PretChargement`, puis les blocs de `code/REMPLACEMENTS.md` : `CouleursSkins`, `ArenaServer`, `ChargementLangue`, puis
   les 4 menus. Play : mesure 09.
3. Si la mesure 02 dit que les copies gardent leur paquet : `edit_gabarits.lua` avec `CONVERTIR = false`, vérifier « SANS PAQUET : aucune »,
   Play, enregistrer.
4. À regarder : lancement d'un compte neuf (5 Sheriffs), inventaire en passant vite les 4 couleurs d'un skin jamais vu, vitrine, une caisse,
   un match avec bots, téléphone simulé, réseau lent, SKIP.
5. Traduire `code/TEXTES_NOUVEAUX.md`.

Revenir en arrière : supprimer `GabaritsSA` rend les SA d'origine au prochain lancement ; `CFG.TOUT = false` coupe le fond.

## 8. Ce que j'ai écarté

- Tout charger avant d'entrer : trop long, et inutile puisque le moteur évacue ce qui n'est pas montré.
- Une barre faite avec `RequestQueueSize` : Roblox le déconseille, elle recule.
- Réduire les textures de 2048 px : bon pour le débit, mais ça refait des paquets et change l'aspect. Plus tard, si la mesure 05 le demande.
- Changer `AlphaMode` en jeu : risque de casser le paquet
  ([signalé sur le forum](https://devforum.roblox.com/t/updating-surfaceappearance-properties-breaks-rendering-of-said-surfaceappearance/2837901/7)).
