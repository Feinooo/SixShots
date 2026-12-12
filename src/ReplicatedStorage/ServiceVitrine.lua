--[[
	SIX SHOTS — SERVICE VITRINE (ModuleScript « ServiceVitrine » dans ReplicatedStorage) — 2026-12-12, mission LOBBY v4
	Un simple tableau partagé : un ModuleScript n'est exécuté qu'une fois par client, donc tous les scripts du client
	qui le requièrent reçoivent LE MÊME tableau. C'est le pont entre le code du match et la vitrine d'armes du lobby
	(ClientLobby/Vitrine.lua, « comme la collection de Valorant ») : la vitrine APPELLE le code du match, sans copie.

	Qui remplit quoi :
	  - ArenaJeu (LocalScript, fin du script) : service.jeu = { S, GESTES, CFG, REG, animsSkins, jouerGeste, construireVue,
	    detruireVue, equiper, desequiper, inspecter, tirer, couteau, jouerSon, jouerSonKill, gesteBloque } ;
	    S.debutRecharge(), S.reactionTouche(tete, tue, degats, point, arme) et S.coupeFinisher(modele, recu) sont les
	    morceaux du match rangés dans S (mêmes lignes qu'avant) ; S.vitrine = { camCF } quand la vitrine montre la vue FPS.
	  - Finishers.client.lua (LocalScript) : service.finishers = { lancer(nom, modele, impact, posTueur, tete, couleur,
	    serie, arme), arreter(modele), actif(modele), nombre() } (le MÊME lancement que le remote « Finisher » du serveur,
	    le tueur étant le joueur local).
	  - ClientLobby/Vitrine.lua : service.vitrine = le module de la vitrine (pour les tests en Play, voir
	    docs/lobby_v4/vitrine/COMPTE_RENDU.md).
	Chaque champ peut manquer (script pas encore chargé, patch pas appliqué) : la vitrine le vérifie et fait sans.
]]

local service = {}

return service
