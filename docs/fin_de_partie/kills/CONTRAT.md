# Contrat du sous-agent « KILLS » — mission FIN DE PARTIE

Règles communes : `docs/fin_de_partie/CONTRAT_COMMUN.md` (Studio en lecture seule, pas de `src/`, pas de git).
Dossier : `docs/fin_de_partie/kills/` (JOURNAL.md, COMPTE_RENDU.md, PATCH.md).

## Demande du user
En ligne (vrai serveur Roblox, vrai ping) : « quand je tue des personnes, il y a un décalage quand je tue la personne, et
les sons, l'animation, etc. ». Il a demandé le 2026-12-12 des kills « instantanés, comme avant » : la correction ne doit
JAMAIS consister à retarder quoi que ce soit, rien ne doit être plus lent qu'aujourd'hui.
Historique : commits 5751353 puis 783af81 ont réduit le coût de l'image du kill (~25 ms -> ~8 ms en Studio : réserve de
pièces, portraits préparés, copie du ragdoll préparée). Un autre sous-agent mesure le clip du user image par image ; le
pilote fera les mesures en Play (latence simulée, MicroProfiler).

## Mission
1. Retracer toute la chaîne d'un tir qui tue, du clic au dernier retour : client (ArenaJeu.client.lua, Finishers.client.lua,
   PosesPersos, FinisherRagdoll, Finisher*, Anims*) -> remote(s) -> serveur (ArenaServer.server.lua : validation du tir,
   dégâts, mort, ragdoll/finisher, pièces, fil, scores, bots) -> remote(s) Kill/etc. -> client (son du kill, finisher,
   ragdoll, pièces, fil, classement, série). Pour chaque retour du tireur : QUI le déclenche et APRÈS QUOI (attente du
   serveur, aller-retour, réplication de propriété/attribut/Humanoid.Died/ragdoll, task.wait/delay, WaitForChild,
   LoadAnimation à la volée, son pas préchargé, clonage lourd). Compter allers-retours et attentes de réplication.
   Côté serveur : coût de l'image du kill + ce qui rend le serveur lent en général (bots à chaque Heartbeat, etc.).
2. Ce qui a changé depuis le 12 (git log 783af81..HEAD ; diff Requiem non commité en lecture seule) : 30 skins
   Uncommon/Rare/Epic, Hollyquill, lobby v5, musique, traductions (ClientTraduction), écran de chargement…
3. Correction à la racine : pour le TIREUR, le retour du kill doit partir dès que possible (prédiction côté client si le
   tir est mortel, ou au moins dès le premier message du serveur), sans attendre une réplication plus lente.
   Contraintes : pas de tir à travers les murs, pas de kill affiché qui n'a pas eu lieu (ou annulé proprement et
   rarement, justifié), mêmes dégâts, mêmes armes, même prise en main, aucun retard ajouté. Concerne : Sheriff de base,
   Hollyquill, skins Uncommon/Rare/Epic, Wyrmfire, Water Gun, couteau.
4. Livrer PATCH.md (ancres exactes contre la copie de travail actuelle, Requiem non commité compris ; ancres hors des
   morceaux Requiem si possible) + COMPTE_RENDU.md (causes classées certaines / probables avec preuves = lignes de code,
   ce que change le patch, comment mesurer en Play : prints/horodatages à ajouter puis retirer, risques).
   Message final = résumé court des causes et du patch.
