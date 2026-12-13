# Contrat : agent BOUTIQUE (le menu SHOP, beaucoup plus attractif + luck, VIP, couleurs) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/INTERFACES.md` (§2 couleurs, §3 luck, §4 VIP), le prompt §12,
§13, §15, l'état des lieux §F.2 (le menu SHOP v4), §D.5, §D.6, §F.5 (style commun), et la capture
`C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v2\10_boutique.jpg`. Fichiers : `ClientLobby/Boutique.lua`
(à toi), `Style.lua`, `Panneaux.lua`, `Etat.lua`, `Hud.lua`, `Caisses.lua` (lecture), `LobbyCommun.lua` (catalogue,
produits). L'agent ÉCONOMIE ajoute pendant ce temps les produits `LUCK_*`, `VIP`, `COULEUR_*` dans `C.PRODUITS` (format
INTERFACES) : code contre ce format ; si une entrée manque encore, la section ne s'affiche pas (pas d'erreur).

Tes fichiers : `src/StarterPlayerScripts/ClientLobby/Boutique.lua` (+ nouveaux modules à toi), images faites maison
(`docs/lobby_v5/boutique/images/`, PNG, le pilote les envoie), patchs pour le reste (`Style.lua`, `Hud.lua`...).

## Ce que veut le user
> « Je veux aussi que la boutique dans le lobby, au visuel, soit beaucoup plus attractive. » + la luck (« un endroit
> où on peut acheter de la luck permanente, ou juste pour quelques heures, ou jours »), le passe VIP, les couleurs à
> 10 Robux.
Prompt §13 : elle doit **donner envie** : mise en avant, belles images, vie, brillance, hiérarchie claire. Aujourd'hui :
cartes plates toutes pareilles, pas de bannière ni d'offre vedette, pas de brillance, caisses en icône plate, grand
vide, OFFERS n'a que 2 cartes.

## Ce que tu fais
- **Refais le menu SHOP** : une bannière / offre vedette en haut (qui tourne entre 2-3 offres phares : VIP, luck,
  Christmas crate tant que Noël dure...), des cartes de tailles différentes selon l'importance, de vraies images
  (modèles 3D des caisses et des armes en ViewportFrame, images faites maison des pièces), des reflets qui passent,
  des halos de rareté, une légère animation à l'apparition et au survol, des prix clairs (icône Robux dessinée par toi
  ou texte « R$ » propre, pas d'emoji), « BEST VALUE » / « +x% MORE » honnêtes. Garde la DA des menus (Style.lua, la
  même grammaire que les autres menus) en plus riche : c'est la vitrine du jeu.
- **Nouvelles sections** (onglets à toi de les organiser) :
  - **LUCK** : les formules (permanente, quelques heures, quelques jours : ÉCONOMIE choisit les valeurs), ce qu'elles
    font **en chiffres** avant l'achat (règle Roblox : pour chaque caisse, les chances LEGENDARY et plus sans / avec ;
    une fiche « DETAILS » suffit si c'est long), la luck active du joueur et son **minuteur**, cachée aux joueurs des
    pays restreints (`Et.produitVisible`).
  - **VIP** : le game pass, ce qu'il donne (le titre VIP au lobby, le tag de chat, ce qu'ÉCONOMIE ajoute), un aperçu du
    titre, « OWNED » s'il l'a.
  - **COLORS** (couleurs de skin à 10 Robux) : chaque couleur avec son aperçu 3D ; prix 10 R$ ; si le joueur n'a pas le
    skin de base : bouton « GET RGX CYBER FIRST » (ou équivalent) qui dit clairement comment l'avoir ; « OWNED » sinon.
- Garde tout ce qui marche : achats (`Et.acheter`), fiche d'achat avec les chances avant BUY pour tout produit
  aléatoire, pays restreints (SKIN SHOP), écran THANK YOU, Premium / paliers, caisses, offres, packs de pièces.
- PC et téléphone (800 x 400 minimum, tout au doigt), fluide.

## Livrables
`Boutique.lua` (+ modules), images, `docs/lobby_v5/boutique/` : `patchs/`, `COMPTE_RENDU.md` (+ liste de contrôle en
Play, captures attendues), textes nouveaux.
