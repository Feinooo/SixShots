# Contrat « PALETTES » : les couleurs à 10 Robux (4 par skin)

Le cahier des charges du user (il fait foi) : section « C. Couleurs à 10 Robux » de
`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_vip_couleurs_moustique.md`. Le pilote fait les envois, Studio, le code du
jeu, git. **Personne d'autre n'y touche.** Tu livres les palettes, les textures recolorées et les images d'aperçu.

## 1. Les skins (19 depuis le 2026-12-23 : 17 au départ, puis Mosquito et Pirate)

EPIC : Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova, Frostwyrm. LEGENDARY : Gaia, WaterGun, Pirate (Cursed
Treasure : Ghost Ship, Buccaneer, Old Map, Parrot). MYTHIC : Mosquito, Requiem, Dawnlotus, Reckoning. À part : Wyrmfire (saison),
Hollyquill (Noël, avec son couteau). Le RGX garde ses 4 couleurs.
(2026-12-23 : WaterGun est passé de MYTHIC à LEGENDARY, Mosquito de LEGENDARY à MYTHIC.)

Fiches du jeu (corps, crosse, détail, accent) : table `SKINS` de `src/ServerScriptService/ArenaServer.server.lua` (lignes 220-312).
Sources (modèle .fbx, textures, fiche.json) : `blender/skins_epic_v2/<Id>`, `blender/gaia_v3`, `blender/watergun`,
`blender/requiem/sheriff`, `blender/dawnlotus/sheriff`, `blender/reckoning/sheriff`, `blender/wyrmfire/sheriff`,
`blender/hollyquill/{sheriff,couteau}`. Rendus existants à regarder d'abord : les `rendus/` de chaque dossier.

**Comment c'est fait dans le jeu** : les pièces du modèle partagent UNE SurfaceAppearance (4 cartes : couleur, métal, rugosité, normale) ;
les autres pièces ont une couleur unie. Pièces unies par skin (couleur du néon dans le modèle) :
Astral 6EE8FF ; Obsidian FF601A ; Seraph FFE076 ; Specter 30FFCA ; Plasma C44AFF ; Kitsune FF4C94 ; Kraken 1CEEE0 (+ vitre 8CECE8) ;
Titan FFAE22 ; Nova FF4CE0 ; Frostwyrm 5CD0FF ; Gaia FF0818 ; WaterGun 18C4FF (+ `Crete_Splash` 1884E6, `Ressort` C8D0DC, verre D6F4FF, eau
en couleurs de sommet) ; Requiem 7424FF ; Dawnlotus `Coeur_G/D` FFC854 (+ `Goutte` de verre 96DCEC) ; Reckoning `Iris`, `Lueur_*` 967034 (+
pupilles 0A080C) ; Wyrmfire lave 96280C, yeux FF9628 ; Hollyquill 6 ampoules FF3636, 3CE66E, FFC446.

**Comment sera faite une couleur** : même modèle, mêmes gestes, mêmes sons ; une **carte de couleur** à elle (et une carte métal ou
rugosité à elle seulement si la matière change vraiment : elle coûte de la mémoire, 6 skins au plus), les couleurs des pièces unies, et
les couleurs des effets (éclat du tir, traînée, impact, effets de kill, finisher).

## 2. Ce que doit être une palette

- **Une vraie variante, pas un filtre** : on change la matière qu'on imagine (acier bleui, bronze, porcelaine, ivoire, laque, cuivre
  oxydé, or blanc...), le contraste entre les zones, les lueurs. Le skin garde son idée : un Kraken reste un Kraken, un Kitsune une
  porcelaine, un Wyrmfire un dragon.
- Dans la gamme d'un skin, les 4 se distinguent **au premier coup d'œil**, à la taille de l'arme en jeu et sur une pastille de 24 px.
  Aucune ne ressemble au skin de base, ni à un autre skin du jeu (regarde les planches), ni à une couleur du RGX.
- Choisies une par une, belles, qui donnent envie : évite les 4 mêmes teintes (rouge, bleu, vert, or) partout. Sur les 68, varie.
- **Un nom court en anglais** (1 ou 2 mots, 14 lettres au plus), évocateur, simple pour un enfant, sans marque ni nom d'un autre jeu, sans
  répéter deux fois le même nom, et sans reprendre le nom d'un skin du jeu (liste : `C.OBJETS` dans
  `src/ReplicatedStorage/LobbyCommun.lua`). Affiché « Kraken Abyss ».
- **Hollyquill** reste le plus beau du jeu : ses 4 couleurs sont les plus soignées, restent « Noël / hiver », habillent aussi son couteau.
- Pièges Roblox : métal sombre = noir pur (métal ≥ 85/255, ou non-métal clair), métal trop lisse = ciel blanc, néon clair = blanc cramé (reste
  profond et saturé), corps jamais sous (30, 28, 38) en grande surface. Lisible sur une map claire comme sur une map sombre.
- Ce qui aide à jouer reste identique : pas d'arme plus discrète que la base (pas de noir total, pas de lueur éteinte).

## 3. Livraison (dans `docs/couleurs/` et `blender/couleurs/`, nulle part ailleurs)

1. `docs/couleurs/palettes.json` : une entrée par couleur :
   `{ "id": "Kraken_Abyss", "base": "Kraken", "nom": "Kraken Abyss", "court": "Abyss", "idee": "une phrase", "pastille": [r,g,b],
   "corps": [r,g,b], "crosse": [..], "detail": [..], "accent": [..], "unis": { "<nom exact de pièce ou préfixe>": { "couleur": [..],
   "transparence": x?, "materiau": "..."? } }, "sommets": { ... } si besoin (eau du WaterGun), "textures": { "couleur": "chemin.png",
   "metal"?: "...", "rugosite"?: "..." }, "effets": { "principal": [..], "clair": [..], "sombre": [..], "second": [..] } }`.
   `id` = `<Base>_<Court>` sans espace. `effets` : les 4 teintes qui remplaceront celles de la base dans l'éclat, la traînée, les particules
   et le finisher (elles gardent le rôle et la luminosité de celles de la base).
2. `blender/couleurs/<Base>/<id>_Couleur.png` (**1024 x 1024**, PNG, sans canal alpha) : recoloriage par zones à partir de la carte
   d'origine (masques par teinte, luminosité, métal, ou par îlot UV des pièces), qui **garde** le relief, l'usure, les arêtes et l'ombrage.
   Jamais une simple rotation de teinte sur toute l'image. Hollyquill : aussi `<id>_Couteau_Couleur.png`.
3. `blender/couleurs/outils_couleurs.py` + un script par skin (`<Base>/palette_<Base>.py`), relançables, numpy
   (`"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`) ;
4. `blender/couleurs/<Base>/planche.png` : la base et ses 4 couleurs, vrai modèle, même caméra que la vue du jeu (de derrière à gauche) ET un
   profil, fond neutre moyen ; et `blender/couleurs/planche_generale.png` : les 17 bases et les 68 couleurs en petit, pour les comparer ;
5. `docs/couleurs/PALETTES.md` : par skin, un tableau court (nom, idée, matière, lueur) ; `docs/couleurs/JOURNAL.md` pour reprendre.

## 4. Règles de travail

Ne modifie AUCUN fichier hors de ces deux dossiers. Pas de Studio, pas d'envoi, pas de `git`, rien de payant. Blender en arrière-plan
seulement (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins absolus) : le Blender
ouvert sert à un autre agent. La carte graphique est partagée : rendus petits (640 px, peu d'échantillons, EEVEE), un ou deux à la fois.
**Commence par la planche générale des bases**, écris toutes les palettes sur papier, compare-les entre elles, puis fabrique. **Au moins
2 tours de critique par skin** en regardant les planches : est-ce une matière crédible ou un filtre ? les 4 se distinguent-elles à
24 px ? est-ce que j'achèterais ? Refais celles qui sont ternes.
