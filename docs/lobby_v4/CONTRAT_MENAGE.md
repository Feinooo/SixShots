# Contrat : le MÉNAGE DES SKINS + la nouvelle économie des caisses et du passe (mission LOBBY v4, 2026-12-12)

Lis d'abord `docs/lobby_v4/COMMUN.md` (la liste de ce qui reste / disparaît y est), la mission entière
(`SixShots_fichiers_prives/prompt_agent_lobby_v4.md`, §3 et §8 surtout), l'état des lieux (§D :
`SixShots_fichiers_prives/etat_des_lieux_lobby_v4.md`), `docs/lobby/ECONOMIE.md`, `docs/PASSATION_GEMINI.md`.

## Ce que veut le user (mot pour mot)
> « J'aimerais aussi que tu supprimes tous les skins à part les 10 que je t'avais demandé de faire de base. Juste, je
> veux que tu gardes les camouflages essentiels du gun RGX, mais le reste je le veux en 1 version pour l'instant.
> Pareil pour le couteau, ça on verra plus tard. » Précisions : RGX = garder RGX Cyber + Crimson, Cobalt, Gold,
> Violet ; couteaux = seulement le Classic et le couteau Hollyquill.

## Ce que tu fais
1. **EN PREMIER (dans ta première demi-heure)** : décide le FORMAT des récompenses non-skin qui pourront sortir d'une
   caisse (pièces, XP, une autre caisse...) et écris-le dans `docs/lobby_v4/menage/FORMAT_LOTS.md` (comment le
   catalogue les décrit, comment `C.chances` les traite, ce que reçoit le client après une ouverture, comment les
   afficher : nom, rareté, icône). D'autres agents (OUVERTURE, MENUS) s'en serviront : garde-le simple et stable.
2. **Relevé complet** de toutes les traces des skins supprimés : `src/` (tous les scripts), installeurs
   (`blender/skins_simples/installer_skins_sa.lua`...), docs vivantes (`docs/lobby/*.md`, `PASSATION_GEMINI.md`) —
   fichier, ligne, ce que c'est, ce qu'il faut faire. Écris-le dans `docs/lobby_v4/menage/RELEVE.md`, rangé PAR
   PROPRIÉTAIRE (voir le tableau de `COMMUN.md`) : le pilote transmettra aux agents concernés ce qui est dans leurs
   fichiers (Inventaire, Boutique, Passe, Caisses, Ouverture, Monde, Style...).
3. **Patchs** (`docs/lobby_v4/menage/patchs/<Fichier>.json`) pour les fichiers du pilote : `LobbyCommun.lua`,
   `ArenaServer.server.lua` (table `SKINS`, `CONFIG.COUTEAU_BASE`, MODE_TESTEUR, bots, fabrication des `Knife_<id>`,
   tout ce qui cite un skin supprimé), `Economie.lua`, `AdminLobby.lua`, `ClientLobby/Admin.lua`, `ArenaJeu`,
   `ArenaMenu`, `Finishers.client.lua`, etc. (ne patche PAS les fichiers des autres agents : décris-les dans RELEVE.md).
   Le pilote modifie de son côté le bloc admin du haut d'ArenaJeu (texte jaune) et le portail (Hud, LobbyMonde) : ne
   les patche pas.
4. **Le couteau Classic ne doit pas changer** : aujourd'hui il est fabriqué depuis la fiche du camo « Stock »
   (`CONFIG.COUTEAU_BASE = "Stock"`) et le catalogue le désigne par `C.COUTEAU_CLASSIC = "Service"` (Knife_Service).
   Après le ménage il doit garder EXACTEMENT son apparence (couleurs, matières, textures, reflets), ses animations,
   sa portée et son finisher. Écris dans ton compte rendu un contrôle que le pilote lancera dans Studio AVANT et APRÈS
   (ex. un extrait Luau qui liste chaque pièce du couteau Classic : nom, Color, Material, TextureID / SurfaceAppearance,
   Reflectance, Transparency) pour prouver qu'il n'a pas bougé.
5. **Données des joueurs** (`Economie.lua`) : un joueur qui possédait un skin supprimé le perd, SANS plantage ; s'il
   l'avait équipé (Sheriff ou couteau), il repasse sur Service / le Classic. Les exemplaires HOLLYQUILL numérotés
   (`d.exemplaires`) et les compteurs de kills (`d.killsArmes`) ne bougent pas. Une migration (ex. `versionSkins`)
   propre et idempotente. Mets à jour le profil de test « TestAncien » pour qu'il contienne des skins supprimés ET des
   skins gardés (le pilote le chargera en Play pour vérifier).
6. **La nouvelle économie** (les trous) : la Starter ne contenait que des camos et des couteaux ; la Christmas crate
   n'aura plus que le Hollyquill comme skin ; 13 paliers du passe donnaient un skin supprimé ; le STARTER PACK donnait
   K_Rookie. Règles :
   - **aucun nouveau skin**, aucun camo de remplacement ;
   - remplis avec des récompenses qui ont du sens (pièces, XP, caisses...), pour que chaque caisse reste **honnête**
     (chances affichées justes, total 100 %, rien de trompeur : le jeu vise des enfants) et **donne envie**, et que le
     passe reste **motivant** ;
   - les 10 revolvers et les couleurs RGX **gardent leur source actuelle** (Frontier, Marshal, Ironclad, Tactical au
     passe gratuit ; RGX Cyber + couleurs, Gaia, Water Gun dans les caisses où ils sont aujourd'hui ; Wyrmfire au
     palier 50 premium SEULEMENT ; Hollyquill dans la Christmas crate, 100 exemplaires numérotés, 0,2 % / 0,4 % en X2) ;
   - la **Christmas crate reste la plus précieuse** ;
   - la piste PREMIUM du passe ne contient aucune caisse (rien d'aléatoire acheté avec des Robux) ; reste dans cette
     règle et rends-la quand même motivante ;
   - les règles Roblox sur les objets aléatoires payants restent respectées (chances affichées avant achat, skin
     shop / pays où c'est interdit : regarde comment c'est fait aujourd'hui et garde-le juste) ;
   - doublons : avec moins d'objets, on retombera plus souvent sur un skin possédé : vérifie que le rendu en pièces
     reste juste et pas frustrant.
   Calcule (espérance de gain en pièces de chaque caisse vs son prix, temps de jeu pour finir le passe...) et écris
   le tout (nouveau contenu de CHAQUE caisse avec ses chances, du passe gratuit et premium palier par palier, des
   offres) dans `docs/lobby/ECONOMIE.md` (nouvelle section datée « LOBBY v4 ») : le user le validera à son réveil.
   Liste aussi les **descriptions des produits Robux** qui citent un objet supprimé, avec le nouveau texte proposé
   (le pilote les met à jour par Open Cloud).
7. **Ce qui doit sortir de la place** (le pilote le fera dans Studio) : liste exacte des objets devenus inutiles
   (`ReplicatedStorage.SkinsSA.<camo>`, modèles, textures, `Knife_<id>`...) en vérifiant que rien de gardé n'en
   dépend (le Classic !). Les sources Blender et les docs des skins supprimés RESTENT dans le dépôt.
8. Les bots gardent leurs 5 skins de base (profil « Basique »). MODE_TESTEUR garde son rôle (tous les skins restants
   équipables par tous, rien sauvegardé comme acheté).

## Tes fichiers
`docs/lobby_v4/menage/` (FORMAT_LOTS.md, RELEVE.md, patchs/, COMPTE_RENDU.md) et `docs/lobby/ECONOMIE.md`.

## Qualité
Relis chaque patch contre le fichier ACTUEL (old_string présent une seule fois). Simule à la main (ou en Luau pur,
hors Studio, avec le Python de Blender si tu veux vérifier des calculs) : `C.chances` de chaque caisse = 100 %,
aucun id inconnu dans les caisses / le passe / les offres / la connexion, un profil plein de skins supprimés se charge.
