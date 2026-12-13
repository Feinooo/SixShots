# Contrat : agent INVENTAIRE (clic = choisir l'arme, bouton APERÇU, couleurs) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/INTERFACES.md` (§1 raretés, §2 couleurs à 10 Robux), le prompt
§12, §14, l'état des lieux §F.1 (inventaire + vitrine v4) et §D.4 (les couleurs du RGX aujourd'hui), les captures
`C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v4\vitrine_*.jpg`, le contrat v4
`docs/lobby_v4/CONTRAT_VITRINE.md`. Fichiers : `ClientLobby/Inventaire.lua` et `Vitrine.lua` (à toi), `Style.lua`,
`Etat.lua`, `LobbyCommun.lua` (lecture). L'agent ÉCONOMIE ajoute pendant ce temps les aides `C.baseDe`, `C.couleursDe`,
`C.estCouleur`, `C.peutAcheterCouleur` et les produits `COULEUR_<id>` (INTERFACES §2) : code contre ce format (avec un
repli propre si elles n'existent pas encore : les 4 couleurs RGX ont `RGX_` en préfixe et `RGX_Green` pour base).

Tes fichiers : `src/StarterPlayerScripts/ClientLobby/Inventaire.lua`, `Vitrine.lua`, patchs pour le reste.

## Ce que veut le user
> « Je veux que lorsque je veux choisir un skin à équiper, je clique sur l'arme et que ça ne me mette pas directement
> dans les animations, mais qu'il y ait un bouton APERÇU : comme ça on n'est pas obligé de rentrer dans le truc pour
> équiper l'arme. »
> Couleurs : « elles soient uniquement à 10 Robux [...] Je veux quand même qu'on puisse voir l'aperçu de la couleur,
> mais je veux qu'elle coûte 10 Robux. » + « il faut déjà avoir le skin de base pour acheter une de ses couleurs ».

## Ce que tu fais
- **Un clic sur une arme la sélectionne** : elle s'affiche en grand (héros) avec son nom, sa rareté (nouvelle échelle),
  ses couleurs et le bouton ÉQUIPER (EQUIP / EQUIPPED / ce qu'il faut pour l'avoir). On l'équipe sans entrer dans la
  vitrine.
- Un **bouton APERÇU** (texte anglais `PREVIEW`, déjà traduit « APERÇU ») ouvre la vitrine (les animations) : c'est le
  SEUL moyen d'y entrer depuis l'inventaire (plus de clic sur la carte ni de tap sur l'arme 3D qui l'ouvre). En
  revenant de la vitrine (BACK), on retrouve l'inventaire sur cette arme.
- **Couleurs** : sur le héros (et dans la vitrine), des pastilles de couleur CLIQUABLES : cliquer une couleur l'affiche
  sur l'arme 3D (aperçu, même sans rien posséder) ; si elle n'est pas à lui : son prix « R$ 10 » et un bouton BUY qui
  lance l'achat (`Et.acheter("COULEUR_<id>")`) — ou, s'il n'a pas le skin de base, « GET <BASE> FIRST » + comment
  l'avoir ; si elle est à lui (et qu'il a la base) : EQUIP. Fais-le générique (n'importe quel skin qui aura des couleurs
  plus tard), plus de `RGX_` codé en dur.
- **Même principe partout où on peut équiper** (vitrine ouverte depuis les caisses, le passe, la boutique, les
  présentoirs du lobby) : le bouton d'équipement et les couleurs se comportent pareil.
- Garde : les onglets SHERIFF / KNIFE / CRATES, la grille, OWNED x / y, le Hollyquill (EQUIP BOTH, son numéro « WINTER
  2026  #n / 100 »), le couteau Classic, la vitrine et toutes ses animations, la pastille TESTER MODE.
- PC et téléphone (au doigt), fluide.

## Livrables
`Inventaire.lua`, `Vitrine.lua`, `docs/lobby_v5/inventaire/` : `patchs/`, `COMPTE_RENDU.md` (+ liste de contrôle en
Play), textes nouveaux.
