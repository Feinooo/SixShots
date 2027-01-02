# Ajouter un couteau

Deux cas. Dans les deux, **un couteau est cosmétique : il touche exactement comme le Classic** (voir « Équité »).

| | Camouflage du Classic | Couteau à lui (QUICKDRAW, ANDROMEDA, SWITCHBACK, BLACKTHORN) |
|---|---|---|
| Modèle | `KnifeMesh_Camo` (le Classic, avec des textures) | son `KnifeMesh_<Id>` dans ReplicatedStorage |
| Gestes, sons, finisher | ceux du Classic | les siens |
| Code à écrire | aucun | `Anims<Id>` et, s'il en a un, `Finisher<Id>` |

**Vitesse des gestes** : toujours la vitesse réelle, jamais le ralenti d'une vidéo de référence. Repères validés : sortie vers 0,6 s,
inspection vers 3 s, coup de couteau suivi du suivant sans temps mort. Si la référence est au ralenti, mesurer son facteur (celle
d'ANDROMEDA passait à 35 % de la vraie vitesse) et le corriger avant d'écrire le geste.

## 1. Le modèle

Règles de forme, de noms et de textures : [CONTRAT_COMMUN.md](CONTRAT_COMMUN.md). L'essentiel :

- mêmes repères que le Classic (`Marqueur_Prise`, `Marqueur_Haut`, `Marqueur_Bout`), donc même longueur en main ;
- exporté **ouvert, prêt à frapper** : c'est la pose vue par les autres joueurs, dans l'inventaire et au repos ;
- chaque pièce qui bouge est un objet séparé, avec son repère `Marqueur_Axe<Nom>` posé sur l'axe ;
- **la lame est UN SEUL maillage soudé** (biseau compris). Deux maillages bord à bord laissent des points noirs dans le contour ;
- dans Studio, attribut `CouleursFixes = true` sur le modèle (il garde ses couleurs et ses textures) et textures
  (SurfaceAppearance) posées en mode Edit.

Un modèle absent de ReplicatedStorage n'est pas fabriqué : l'objet reste caché partout (`Economie.installe`).

## 2. Le catalogue

Dans `ReplicatedStorage.LobbyCommun`, un objet `type = "couteau"` avec `modele`, `profil` (couteau à lui) ou `textures`
(camouflage : le dossier `SkinsSA.<textures>` contient une SurfaceAppearance `Couteau`, posée sur toutes les pièces texturées).

**Date de sortie** : une ligne dans `C.SORTIES` (même fichier), en heure UTC (Paris moins 1 h l'hiver). Avant elle, seul le OWNER voit et
essaie le couteau ; à l'heure dite tout s'ouvre seul, sans relancer les serveurs. **Un couteau sans ligne ne sort jamais.** Une couleur
suit son couteau, un camouflage suit la ligne `CAMOS`. Attention : le OWNER qui équipe un couteau secret dans une partie publique le montre à tous.

**Caisses** : un couteau entre dans les groupes de rareté de `C.CAISSES`, comme un Sheriff ; la part de la rareté ne bouge pas. Chances et
calculs : `docs/lobby/ECONOMIE.md`. Les textes « où l'avoir » (listes de caisses) doivent exister dans les 15 langues ; les noms ne se traduisent pas.

## 3. La fiche du registre (couteau à lui)

Une ligne dans `M.FICHES` de `ReplicatedStorage.Couteaux`, dont la clé est le `profil` :

```lua
Monarch = { anims = "AnimsMonarch", finisher = "FinisherMonarch", cache = 1.95 },
```

`finisher` est facultatif : sans lui, c'est la coupe commune à tous les couteaux. Avec lui, le finisher s'appelle
`Couteau<Profil>` partout (serveur, mort prédite, vitrine, fil des kills) : rien d'autre à brancher.

## 4. Le module d'animations

L'interface complète est en tête de `src/ReplicatedStorage/Couteaux.lua`. Squelette :

```lua
local M = {}
M.SORTIE = "sortieMonarch"
M.INSPECTIONS = { "inspectionMonarchA", "inspectionMonarchB" } -- jouées à tour de rôle
M.ATTENTES = { "attenteMonarchA", "attenteMonarchB" }
M.COUPS = { "coupMonarch1", "coupMonarch2", "coupeMonarch" }   -- 3 = la coupe après un kill
M.SWISH = { "monarchSwish1", "monarchSwish2" }
M.SONS = { monarchSwish1 = { id = "rbxassetid://...", volume = 1, fondu = 0 } }

-- parents d'abord ; axe = Marqueur_Axe<nom> ; direction dans le repère de l'outil : -Z la pointe, Y le haut, X la droite
M.ARTICULATIONS = {
	{ nom = "Lame", type = "pivot", direction = Vector3.xAxis, pieces = { "Teinte_Lame", "Poli_Biseau" } },
	{ nom = "Manche2", parent = "Lame", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_Manche2" } },
}

M.GESTES = {
	sortieMonarch = {
		duree = 0.85, brasSuit = true,
		droite = { ... },  -- la main : { moment 0..1, x, y, z, tangage, lacet, roulis [, "vif" | "lent" | "tenu"] }
		gauche = { ... },
		flip = { ... },    -- le couteau pivote dans la paume, dans le plan de l'écran (radians)
		roules = { { debut = 0.04, fin = 0.30, tours = 1 } }, -- roulé autour de l'axe de la lame
		pieces = {         -- les pièces mobiles : { moment 0..1, degrés (pivot) ou studs (glisse) [, "doux" | "lin" | "vif" | "lent"] }
			Lame = { { 0, 180 }, { 0.3, 360, "vif" } },
		},
		sons = { { 0.04, "monarchClac" } }, -- { secondes depuis le début, son, volume, hauteur }
	},
	coupMonarch1 = { piste = ..., pisteG = ..., pieces = { ... }, sons = { { 0.187, "monarchSwish1" } } }, -- moments en SECONDES
}
return M
```

- **0 partout = le couteau ouvert, au repos.** Un geste coupé rejoint cette place en 0,08 s, par le plus court chemin.
- Un tour complet se note 360 : 0 et 360 sont la même place, on peut finir à 360 sans saut.
- Mouvement continu (roue, moulinet, foyer) : `M.offsets(info, vue, etat, t, valeurs)`, qui peut changer `valeurs`.
  `etat.serie` = la série de kills en cours.
- Son tiré au hasard : `{ ids = { "rbxassetid://...", ... }, hasard = true, volume = 0.8, fondu = 0 }`. Sans `hasard`, un son de
  geste joue toujours le premier.
- Un long son de geste (plus de 0,25 s à jouer) est coupé en 0,07 s si le geste est interrompu (`Couteaux.suivreSon`).
- Signature par-dessus le son de kill commun : `M.sonKill(rang) -> nom, volume, hauteur`.

**Lueurs** : une carte émissive dans la SurfaceAppearance (`EmissiveStrength`) plutôt qu'une pièce en Neon. Elles se voient dans la main du
porteur seulement : `cloneArme` (ArenaServer) les met à 0 sur l'arme que voient les autres, sinon le couteau se repérerait dans l'ombre.

**Acier au soleil** : une texture de lame claire devient « porcelaine » en plein soleil. Juger chaque lame à l'ombre ET au soleil, en Play.

## 5. Le finisher

Même interface que les finishers premium (`FinisherPirate` est un bon modèle) :
`M.demarrer(modele, impact, posTueur, serie, dossier, charge)`, `M.eclat(serie)` (moment où le corps disparaît),
`M.SERIE_SPECIAL` (série qui déclenche la version spéciale). Un corps rendu après un kill refusé, les effets trop loin et
les effets trop nombreux sont gérés par `Finishers`.

Il se charge tout seul dès que ce couteau est vu dans une main, donc avant son premier kill (`Couteaux.prechauffer`).

Quatre règles, toutes payées par un défaut trouvé en jeu (détail : [AUDIT_EQUITE.md](AUDIT_EQUITE.md)) :

- **Écran qui ne voit pas la victime** : le finisher le vérifie lui-même au départ (rayon caméra -> victime). Il joue une version réduite, sans rien au-dessus ni au travers des murs, sinon
  l'effet donne la place du kill (grand train, ligne de pêche qui monte).
- **Rien d'opaque devant les yeux** : une grosse pièce qui passe lentement, ou à moins de 4 studs de la caméra, devient translucide
  (`FROLE` dans `FinisherLastTrain`). Le défaut n'apparaît que près d'un mur, quand la voie pivote : toujours essayer collé à un mur.
- **Kill refusé** : le corps revient et le dossier `ArenaFinishers` se vide.
- **Rien ne reste au sol**, et 4 kills d'affilée doivent tenir la cadence sur téléphone.

## 6. Les couleurs à 10 R$

Quatre par couteau au-dessus de RARE. Une couleur = une ligne dans `PalettesCouleurs.LISTE` (id `K_<Profil>_<Nom>`, `base`, `produit`, teintes,
textures `tex` / `metal` / `lame` / `lameMetal`, `emissif`, `lumieres`). Le catalogue, la boutique et l'inventaire la lisent de là.

- **Repères** (`ANCRES` dans `CouleursSkins`) : les couleurs d'origine du module d'animations et du finisher, à remplacer par celles de la
  palette. Changer une couleur dans un module oblige à changer son repère, sinon elle ne se recolore plus.
- La couleur habille aussi le finisher ; elle ne change ni la forme, ni les gestes, ni les sons.
- L'acier reste de l'acier : pas de lame simplement peinte.
- Contrat, idées, produits : dossier [couleurs](couleurs/). Les produits Roblox existent déjà : ne pas les recréer.

## Équité : pourquoi un couteau ne peut pas être avantagé

Le touché du couteau suit la lame à l'écran. Un couteau aux gestes différents toucherait donc différemment. Pour l'éviter :

1. **Lame fantôme** (`S.fantome`, ArenaJeu) : pour un couteau à lui, le touché utilise la lame du **Classic**, jouant les
   gestes du **Classic** aux mêmes instants. La lame affichée ne compte pas.
2. **Temps imposés** (`Couteaux.preparer`) : délai avant de frapper, durée des coups et gestes interruptibles sont recopiés du
   Classic, quoi qu'écrive le module. Un geste ne peut ni bouger la caméra ni lancer le couteau en l'air.
   Le délai avant le premier coup se compte depuis l'appui sur la touche (`S.demandeArme`), pour tous les couteaux : un modèle plus
   long à construire ne gagne ni ne perd d'image.
3. Dégâts, portée, zone, cadence, boost et vérifications restent au serveur (`CONFIG.COUTEAU`), qui ne regarde pas le couteau.

**Vérifier** : en match, Classic en main, attribut `TestFantome = true` sur `workspace`. L'écart maximal entre la vraie lame et
la lame fantôme s'écrit dans `FantomeEcart` (studs) et doit rester à 0. Mesuré le 2026-12-31 : 0 sur 3 414 images (sortie,
inspection relancée, coups enchaînés, sauts, kill et coupe). Toute modification des gestes du Classic doit repasser ce test.

**À refaire pour chaque nouveau couteau** : mêmes places et mêmes distances qu'avec le Classic (0 à 11,5 studs, de face et de côté), et
le délai sortie -> premier coup. Mesuré le 2026-12-31 pour le papillon : mêmes touches sur 26 cas limites, 0,178 s dans les deux cas.

**Pièges de mesure** : à 20 images par seconde, un clic simulé peut se perdre (le refaire, ce n'est pas le couteau) ; `CorpsMortPredite`
reste 15 s, invisible, dans `ArenaFinishers` après chaque kill, avec toutes les armes (ce n'est pas une fuite) ; juger une pose après 4 s
immobile, car la main remonte encore juste après la sortie.

## Ce que le jeu fait tout seul pour un couteau à lui

- L'éclat blanc de la lame (`Eclat_Lame`) est réduit à 15 %, sinon il efface les textures.
- L'étirement de la lame contre les trous entre deux images est coupé (il décollait les pièces).
- Chez les autres joueurs, le modèle entier est affiché ouvert ; seuls le finisher et la coupe diffèrent du Classic.

## Avant de sauver la place

Aucun modèle provisoire, pas d'objet `ZZ_`, `MODE_TESTEUR = false`, et la date de sortie du couteau dans le catalogue.
