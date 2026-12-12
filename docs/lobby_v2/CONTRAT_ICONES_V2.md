# Contrat : les ICÔNES DES MENUS (rangée du HUD façon Arène) — mission LOBBY v2, 2026-12-12

Le lobby du jeu (SixShot Revolvers, Roblox, joué surtout par des enfants) passe dans la DA d'« Arène des revolvers » :
en bas au centre, sous le gros bouton vert PLAY, **une seule rangée d'icônes 3D colorées avec un petit nom dessous**
(le nom est écrit par le jeu, pas dans l'image). Il faut **8 icônes de menu**, cohérentes entre elles ET avec la
famille d'icônes déjà faite pour le lobby.

## 1. Lis d'abord
- La référence d'Arène : `C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\lobby_arene_28.3s.png`
  (rangée du bas : Équipement, Casiers, Tâches, Passe, Classé, Boutique, Paramètres). On reprend leur STYLE (3D
  colorée, chunky, lisible en petit, petite ombre), **jamais leurs dessins** : nos icônes sont à nous.
- La famille existante : `blender/lobby/icones/planche.png` et le script `blender/lobby/icones/icones.py` (shader toon,
  encre ENCRE (30,22,34), contour 12 px à 512, éclats, fonctions de cadrage et de contour numpy) : **réutilise ce
  script / ses fonctions** pour que tout soit de la même main.
- `docs/lobby_v2/REGLES_BLENDER.md` : tu travailles en **headless seulement** (le Blender du user est plein d'agents ;
  tu n'y touches pas du tout).

## 2. Les 8 icônes (512 x 512, fond transparent, PNG)
| Fichier | Menu | Idée (originale) | Couleur dominante |
|---|---|---|---|
| `menu_inventaire.png` | INVENTORY | notre revolver (style des icônes `mode_normal`) en 3/4, avec un petit couteau croisé derrière | bleu cyan / acier |
| `menu_caisses.png` | CRATES | une caisse de skins (forme simple, chunky, couvercle entrouvert avec de la lumière) | jaune or |
| `menu_connexion.png` | REWARDS | cadeau du jour (peut reprendre `cadeau.png`, adapté à la rangée) + petit calendrier ou étoile | rouge |
| `menu_passe.png` | BATTLE PASS | ticket / badge de saison doré avec une étoile | or + violet |
| `menu_classe.png` | RANKED | écusson de rang (famille `rang_*`) avec une couronne | violet + or |
| `menu_boutique.png` | SHOP | petite échoppe (auvent rayé) ou sac de pièces | vert |
| `menu_classements.png` | LEADERBOARDS | trophée / podium 1-2-3 | or + bleu |
| `menu_reglages.png` | SETTINGS | engrenage (ou interrupteur) | gris-bleu clair |
- **Mêmes réglages pour les 8** : même caméra (3/4, légère plongée), même lumière, même épaisseur de contour, même
  taille visuelle (chaque objet remplit ~80 % du carré), même petite ombre portée douce sous l'objet.
- Lisibles à **48-64 px** (c'est leur taille à l'écran) : formes simples et grosses, couleurs franches, pas de petits
  détails, aucun texte ni chiffre, rien d'un autre jeu.

## 3. Livrables (dans `blender/lobby/icones_v2/`, et NULLE PART ailleurs)
- `icones_menu.py` (headless, relançable), les 8 PNG, `planche_menu.png` (les 8 sur fond sombre ET sur fond clair, à
  la taille 64 px et en grand, + en ligne façon rangée d'Arène avec des noms provisoires dessous POUR JUGER SEULEMENT),
  `COMPTE_RENDU.md` (10 lignes max).
- Au moins 2 tours d'auto-critique (regarde vraiment la planche : cohérence, lisibilité en petit, rien qui fait « IA »).
- Pas de Studio, pas d'upload, pas de git.
