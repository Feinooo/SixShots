--[[
	SIX SHOTS — LES SAISONS (ModuleScript, ReplicatedStorage.Saison) — 2026-12-23

	>>> LE JOUR DE LA SORTIE DU JEU : écris la date du jour entre les guillemets de DEBUT, puis publie. C'est tout. <<<
	    Exemple : DEBUT = "2027-01-09"   (année-mois-jour, heure universelle, à partir de minuit)

	Tant que DEBUT est vide (""), la saison n'a pas commencé : le VIP n'est PAS en vente et personne n'a ses avantages
	(la boutique dit « Season 1 starts soon »). À DEBUT + JOURS, la saison finit toute seule, partout, même pour les
	joueurs en train de jouer : titre VIP, luck x2, pièces x2 et XP x2 s'arrêtent, le VIP n'est plus en vente, et chaque
	joueur qui l'a eu reçoit son badge « VIP SEASON 1 » (à sa prochaine visite s'il n'est pas là).

	Ne change plus DEBUT une fois la saison commencée : la date de fin affichée aux joueurs bougerait.
	Saison suivante : ajouter une ligne { NUMERO = 2, DEBUT = "...", JOURS = 60 } SANS toucher à celle d'avant (son badge
	en dépend), et créer son produit Roblox (LobbyCommun.ID_PRODUITS.VIP).
]]
return {
	{ NUMERO = 1, DEBUT = "2026-12-23", JOURS = 60 }, -- sortie du jeu (décision du user) ; finit le 2027-02-21 à 0 h UTC
}
