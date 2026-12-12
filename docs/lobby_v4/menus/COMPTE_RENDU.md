# MENUS v4 (agent MENUS, 2026-12-12 nuit) — compte rendu
Relevé « pas fini » (code + captures v2/v3/v4) : noms de la rangée de tailles différentes (FR : RÉCOMPENSES, PASSE DE COMBAT minuscules) ; barre d'XP de la pilule TIER invisible à 0 ; panneau de gauche petit ; boutons coupés sur 2 lignes (« TOUT RÉCUPÉRER / (2) », « PASSER PREMIUM R$ / 399 ») ; ligne DOUBLE XP qui rétrécit sur SEASON 1 ; fermeture sèche (pas d'animation) et voile qui « flashe » d'un menu à l'autre ; carte PREMIUM « + 0 knives » après le ménage ; aucun lien vers la vitrine ; cartes incapables de montrer un lot ; PARAMÈTRES : valeur des curseurs perdue, flèches < > de 36 px au doigt.
## Avant -> après
- **Rangée du HUD** : tailles au hasard (TextScaled) -> même taille pour les 8, chaque case à la largeur du nom TRADUIT (recalculée quand le traducteur écrit), tout rétrécit ensemble au-delà de 1080 (780 au doigt). « BATTLE PASS » -> « PASS » (clé déjà traduite : PASSE).
- **Pilule TIER / panneau de gauche** : barre vide invisible -> rail visible ; panneau 290x104 -> 330x110, titre 20 sur une ligne, palier 17, barre 14, Wyrmfire plus grand.
- **Tous les panneaux (Panneaux.lua)** : fermeture sèche -> le panneau rétrécit / descend un peu, le voile s'éclaircit (0,12-0,16 s, panneau inerte pendant) ; d'un menu à l'autre le voile ne flashe plus ; P.fermer(true) reste sec ; la confirmation sort en douceur. API inchangée.
- **PASSE** : clic sur un skin de la frise (pas à réclamer) ou sur la carte OBJECTIF -> VITRINE (retour = "passe") ; pastille « PREVIEW » sur le Wyrmfire ; DOUBLE XP sur la ligne de SEASON 1 (plus de chevauchement) ; boutons sur 1 ligne ; petits libellés 12 -> 13. Sans module Vitrine : comme avant.
- **BOUTIQUE** : « + N knives and X coins! » -> calculé depuis C.PASSE (« + 1,500 COINS » s'il n'y a plus de couteaux, rien sinon) ; Wyrmfire et autres skins premium cliquables -> vitrine (retour = "boutique") + « PREVIEW » ; SKIN SHOP : clic carte -> vitrine ; chances : noms des LOTS via S.nomObjet ; boutons sur 1 ligne. Contenu (STARTER PACK, Skin Shop, premium) toujours lu dans le catalogue : aucune liste de skins en dur.
- **RÉCOMPENSES** : boutons sur 1 ligne. **CLASSÉ / CLASSEMENTS / SonsBoutons** : relus, rien de cassé ni de skin, pas touchés.
- **Cartes (Style.carteObjet)** : un id de LOT (« L_COINS_100 ») se dessine comme sa récompense (pièces / XP / caisse), au nom C.nomEntree et à la couleur de SA rareté (FORMAT_LOTS §5). Plus aucune trace de skin supprimé dans mes fichiers (vérifié par grep ; RELEVE.md pas encore écrit à l'heure de ma livraison).
## Ajouts à Style (pour Inventaire / Caisses / Ouverture / Vitrine : servez-vous-en)
`S.ESPACE {xs 4, s 8, m 12, l 16, xl 24}`, `S.MARGE_PANNEAU 20`, `S.TEXTE {titrePanneau 32, grosTitre 28, section 20, normal 17, petit 14, mini 12}`, `S.DUREE {ouverture .2, fermeture .12, voile .16}`, `S.TAILLE_DOIGT 44`, `S.hauteurBouton(gros)` (48/56 doigt, 44/52 PC), `S.uneLigne(o, max, min)` (texte qui rétrécit sans passer à la ligne : à mettre dans vos boutonDans), `S.titreSection`, `S.sousTexte`, `S.etiquette(parent, texte, couleur, props)` -> cadre, texte, `S.encart`, `S.animerEntree(o)` / `S.animerSortie(o, fin)`, `S.nomObjet(id, genre)` (skin, couteau, lot), `S.vitrine(ctx, id, retour, genre)` -> true si ouverte (nil-safe, refuse les lots). Rien de supprimé ni renommé.
## Patch
`patchs/ArenaMenu.client.lua.json` (10 blocs, bloc SETTINGS seulement, apparence) : cadre max 760x600 -> 820x640 ; relief sur chaque ligne ; valeur des curseurs dans une pilule sombre ; piste 12 px + remplissage en relief ; poignée 26 (30 au doigt) ; « < valeur > » : flèches carrées de 44 px au doigt (36 PC), boîte 280 au doigt. Vérifié : chaque old_string présent 1 fois, appliqué dans l'ordre.
## Textes nouveaux
`PREVIEW` (FR : APERÇU). Rien d'autre : « PASS » et « + 1,500 COINS » (modèle « {1} COINS ») sont déjà traduits.
## Contrôle en Play (PC 1366x685 et téléphone 800x400, langue FR puis EN)
1. HUD : les 8 noms à la même taille, aucune coupure ; rangée hors joystick / bouton SAUTER au téléphone ; pilule PALIER : rail visible à 0 XP ; panneau de gauche lisible.
2. Ouvrir / fermer chaque menu (croix, Échap, voile, 2e clic sur l'icône), passer d'un menu à l'autre, rouvrir vite : douceur, pas de flash, pas de panneau fantôme.
3. PASSE : TOUT RÉCUPÉRER (n) et PASSER PREMIUM R$ sur 1 ligne ; DOUBLE XP sur la ligne de SAISON 1 ; clic sur un skin verrouillé / sur le Wyrmfire -> vitrine, sa fermeture rouvre le passe ; clic sur une caisse -> ses chances.
4. BOUTIQUE > PASSE : plus de « 0 couteaux » ; Wyrmfire -> vitrine ; > CAISSES : chances avec des lots nommés (« 100 PIÈCES ») ; pays restreint (Admin) : SKIN SHOP sans skin supprimé.
5. PARAMÈTRES (après patch) : valeurs en pilule, flèches de langue au doigt.
```lua
-- tailles de la rangée (client) : tous les TextSize identiques
for _, b in ipairs(game.Players.LocalPlayer.PlayerGui.ArenaLobby.Hud.Menus.Rangee:GetChildren()) do if b:IsA("TextButton") then print(b.Name, b.Size.X.Offset, b.Nom.TextSize, b.Nom.Text) end end
```
