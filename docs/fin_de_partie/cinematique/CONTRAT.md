# CONTRAT — sous-agent « cinématique de fin » (mission FIN DE PARTIE)

Copie de la demande reçue du pilote (2026-12-18). Règles communes : `../CONTRAT_COMMUN.md` (Studio en lecture seule, pas de `src/`, pas de git).

Dossier : `docs/fin_de_partie/cinematique/` (CONTRAT.md, JOURNAL.md, COMPTE_RENDU.md, PATCH.md, modules .lua, TEXTES.md).

## Demande du user (mot pour mot, corrigé)
« Quand la game est finie, je veux que tu fasses en sorte que ça mette la POV des deux premiers de la game, et une petite animation
où ils se font un check parfait, avec les stats au-dessus de leurs têtes et les stats des autres à côté. Enfin, je te fais confiance.
Et je veux que ça se passe sur le fond de map dans lequel ils viennent de jouer. »

## Attendu
- Cinématique sur la map du match (pas un décor à part, pas le lobby). Une caméra qui cadre les deux premiers, vue par TOUS les
  joueurs de la partie (interprétation retenue de « POV des deux premiers »).
- Leurs vrais avatars (même si l'un est un bot : les bots ont des persos R15 avec apparence). Un « check » parfait : tape dans la
  main bien synchronisée, les mains qui se touchent VRAIMENT (calcul de la pose : IK / AnimationConstraint.Transform ou animation
  procédurale en code ; les rigs du jeu utilisent des AnimationConstraint, pas des Motor6D — voir PosesPersos.client.lua et
  get_best_practices « Avatar Joint Upgrade »), petite animation propre et réjouissante (approche, élan, impact avec petit effet
  visuel + son fait maison ou sous licence Creator Store, réaction).
- Stats au-dessus de leur tête (au moins place, kills, morts, + meilleure série) et les stats des autres joueurs à côté
  (classement lisible du reste de la partie).
- Beau, lisible, COURT (~6-9 s), passable (bouton SKIP) ou finit tout seul ; puis retour au lobby (géré par l'agent « partie_auto »).
- Cas : égalité des deux premiers, un des deux parti, un seul joueur dans la partie, mort au moment de la fin (ragdoll / perso
  mort : il faut un perso debout propre — clone propre de l'avatar ou réapparition), endroit choisi dans un mur : la scène doit
  être bien placée sur CHACUNE des maps qui peuvent sortir au vote (liste dans le code ArenaServer et dans Studio, ServerStorage ;
  au moins GRIDLOCK et PORT CARGO). Emplacement dégagé et beau par map (mesuré dans Studio en lecture seule) OU algorithme qui
  trouve l'endroit au moment voulu ; vérifié pour chaque map dans le COMPTE_RENDU.
- Armes, finishers, ragdolls du match ne gâchent pas la scène (corps qui traînent, effets qui restent, armes en main : cachés).
- Remplace ou enchaîne proprement avec l'écran de fin actuel (definirEtat("Fin"), CONFIG.DUREE_FIN) : pas deux écrans de fin
  qui se marchent dessus. HUD du match caché pendant la scène.
- Nouveaux textes en anglais, listés dans TEXTES.md.

## Interface (fixée avec l'agent « partie_auto »)
ModuleScript serveur `CinematiqueFinServeur` (ServerScriptService) : `jouer(infos) -> duree` et `attendreFin(duree)` (rend la main
quand la durée est écoulée ou quand tous les vrais joueurs ont passé), où
`infos = { carte = <Model map>, nomCarte = <string>, classement = { {joueur=<Player|nil>, bot=<Model|nil>, nom=, userId=, kills=,
morts=, meilleureSerie=, place=} ... trié }, personnages = <nom -> Model> }`, + le client (module ou LocalScript) + les remotes.
L'agent partie_auto écrit `docs/fin_de_partie/partie_auto/INTERFACE_FIN.md` : le lire quand il existe et s'adapter.
Livrer PATCH.md (changements de l'écran de fin existant), COMPTE_RENDU.md avec plan de test en Play (chaque map, cas normal,
égalité, un des deux parti, joueur seul). Message final = résumé court.
