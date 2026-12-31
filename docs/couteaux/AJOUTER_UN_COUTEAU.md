# Ajouter un couteau

Deux cas. Dans les deux, **un couteau est cosmétique : il touche exactement comme le Classic** (voir « Équité »).

| | Camouflage du Classic | Couteau à lui (MONARCH, QUICKDRAW, BIG CATCH, LAST TRAIN) |
|---|---|---|
| Modèle | `KnifeMesh_Camo` (le Classic, avec des textures) | son `KnifeMesh_<Id>` dans ReplicatedStorage |
| Gestes, sons, finisher | ceux du Classic | les siens |
| Code à écrire | aucun | `Anims<Id>` et, s'il en a un, `Finisher<Id>` |

## 1. Le modèle

Règles de forme, de noms et de textures : [CONTRAT_COMMUN.md](CONTRAT_COMMUN.md). L'essentiel :

- mêmes repères que le Classic (`Marqueur_Prise`, `Marqueur_Haut`, `Marqueur_Bout`), donc même longueur en main ;
- exporté **ouvert, prêt à frapper** : c'est la pose vue par les autres joueurs, dans l'inventaire et au repos ;
- chaque pièce qui bouge est un objet séparé, avec son repère `Marqueur_Axe<Nom>` posé sur l'axe ;
- dans Studio, attribut `CouleursFixes = true` sur le modèle (il garde ses couleurs et ses textures) et textures
  (SurfaceAppearance) posées en mode Edit.

Un modèle absent de ReplicatedStorage n'est pas fabriqué : l'objet reste caché partout (`Economie.installe`).

## 2. Le catalogue

Dans `ReplicatedStorage.LobbyCommun`, un objet `type = "couteau"` avec `modele`, `profil` (couteau à lui) ou `textures`
(camouflage : le dossier `SkinsSA.<textures>` contient une SurfaceAppearance `Couteau`, posée sur toutes les pièces texturées).

## 3. La fiche du registre (couteau à lui)

Une ligne dans `M.FICHES` de `ReplicatedStorage.Couteaux`, dont la clé est le `profil` :

```lua
Monarch = { anims = "AnimsMonarch", finisher = "FinisherMonarch", cache = 1.2 },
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
- Signature par-dessus le son de kill commun : `M.sonKill(rang) -> nom, volume, hauteur`.

## 5. Le finisher

Même interface que les finishers premium (`FinisherPirate` est un bon modèle) :
`M.demarrer(modele, impact, posTueur, serie, dossier, charge)`, `M.eclat(serie)` (moment où le corps disparaît),
`M.SERIE_SPECIAL` (série qui déclenche la version spéciale). Un corps rendu après un kill refusé, les effets trop loin et
les effets trop nombreux sont gérés par `Finishers`.

## Équité : pourquoi un couteau ne peut pas être avantagé

Le touché du couteau suit la lame à l'écran. Un couteau aux gestes différents toucherait donc différemment. Pour l'éviter :

1. **Lame fantôme** (`S.fantome`, ArenaJeu) : pour un couteau à lui, le touché utilise la lame du **Classic**, jouant les
   gestes du **Classic** aux mêmes instants. La lame affichée ne compte pas.
2. **Temps imposés** (`Couteaux.preparer`) : délai avant de frapper, durée des coups et gestes interruptibles sont recopiés du
   Classic, quoi qu'écrive le module. Un geste ne peut ni bouger la caméra ni lancer le couteau en l'air.
3. Dégâts, portée, zone, cadence, boost et vérifications restent au serveur (`CONFIG.COUTEAU`), qui ne regarde pas le couteau.

**Vérifier** : en match, Classic en main, attribut `TestFantome = true` sur `workspace`. L'écart maximal entre la vraie lame et
la lame fantôme s'écrit dans `FantomeEcart` (studs) et doit rester à 0. Mesuré le 2026-12-31 : 0 sur 3 414 images (sortie,
inspection relancée, coups enchaînés, sauts, kill et coupe). Toute modification des gestes du Classic doit repasser ce test.
