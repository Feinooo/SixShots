--[[
	SIX SHOTS — QUÊTES : LE CATALOGUE (ModuleScript : ReplicatedStorage.QuetesCommun) — 2026-12-23
	Demande du user : « des quêtes dans le jeu, pas trop cheat mais quand même sympa, et dans les quêtes les guns communs,
	sauf celui que l'on choisit au début du jeu, à débloquer ».
	Lu par le serveur (ServerScriptService.Quetes : compte et donne) et par le menu (ClientLobby.Quetes : affiche).

	3 SORTES :
	  - JOUR : 3 quêtes par jour, les mêmes pour tout le monde, changées à minuit UTC. Les 3 faites = une STARTER CRATE.
	  - SEMAINE : 3 quêtes par semaine, changées le lundi à minuit UTC. Les 3 faites = une OUTLAW CRATE.
	  - ARMES : une quête par Sheriff COMMON, sans limite de temps, toutes en même temps. Celui choisi au départ n'en a pas.

	COMPTEURS (le serveur seul les fait avancer ; mannequins exclus ; aucune quête ne demande le classé) :
	  kills = kills, tetes = kills à la tête, couteau = kills au couteau, glisse = kills pendant une glissade,
	  serie3 / serie5 = fois où il fait 3 / 5 kills sans mourir, parties = parties finies, podium = fini dans les 3 premiers
	  (match normal), victoires = 1er (match normal).

	RÉGLER : `but` = combien, `pieces` / `xp` = la récompense (jamais multipliées par le VIP ni par 2X COINS). Changer un `id`
	remplace la quête en cours de ceux qui l'avaient. Équilibre (docs/lobby/ECONOMIE.md) : une journée complète rapporte
	~290 pièces, une semaine ~1 200, pour une OUTLAW CRATE à 1 250.
]]

local Q = {}

local function q(id, compteur, but, pieces, xp)
	return { id = id, c = compteur, but = but, pieces = pieces, xp = xp }
end

-- 3 groupes : la quête du jour prend UNE quête dans chacun, chaque jour la suivante (tirer / avec style / jouer). Des longueurs
-- différentes : les trois ne reviennent ensemble qu'au bout de 20 jours.
Q.JOUR = {
	{ q("j_kills15", "kills", 15, 80, 100), q("j_tetes6", "tetes", 6, 90, 100), q("j_kills25", "kills", 25, 110, 150), q("j_tetes10", "tetes", 10, 120, 150) },
	{ q("j_couteau3", "couteau", 3, 90, 100), q("j_serie3", "serie3", 3, 90, 100), q("j_glisse3", "glisse", 3, 100, 100), q("j_serie5", "serie5", 1, 110, 150),
		q("j_couteau5", "couteau", 5, 120, 150) },
	{ q("j_parties2", "parties", 2, 75, 100), q("j_podium1", "podium", 1, 90, 100), q("j_parties3", "parties", 3, 100, 150), q("j_podium2", "podium", 2, 120, 150) },
}
Q.JOUR_BONUS = { t = "caisse", id = "Starter", n = 1 }

Q.SEMAINE = {
	{ q("s_kills150", "kills", 150, 400, 500), q("s_tetes50", "tetes", 50, 450, 500) },
	{ q("s_couteau20", "couteau", 20, 400, 500), q("s_serie5", "serie5", 6, 450, 500), q("s_glisse20", "glisse", 20, 400, 500) },
	{ q("s_parties15", "parties", 15, 350, 500), q("s_podium8", "podium", 8, 450, 500), q("s_victoires3", "victoires", 3, 450, 500) },
}
Q.SEMAINE_BONUS = { t = "caisse", id = "Outlaw", n = 1 }

-- les 5 Sheriffs COMMON (LobbyCommun.STARTERS), du plus simple au plus long : ~1 à 2 h de jeu pour les 4
Q.ARMES = {
	{ arme = "Service", c = "parties", but = 3 },
	{ arme = "Frontier", c = "kills", but = 40 },
	{ arme = "Marshal", c = "tetes", but = 20 },
	{ arme = "Ironclad", c = "podium", but = 3 },
	{ arme = "Tactical", c = "couteau", but = 10 },
}

-- texte anglais d'une quête (traduit par les dictionnaires : un modèle par phrase, avec {#1})
local TEXTES = {
	kills = { "Get 1 kill", "Get %d kills" },
	tetes = { "Get 1 headshot kill", "Get %d headshot kills" },
	couteau = { "Get 1 knife kill", "Get %d knife kills" },
	glisse = { "Get 1 kill while sliding", "Get %d kills while sliding" },
	serie3 = { "Get a 3 kill streak", "Get a 3 kill streak %d times" },
	serie5 = { "Get a 5 kill streak", "Get a 5 kill streak %d times" },
	parties = { "Finish 1 match", "Finish %d matches" },
	podium = { "Finish in the top 3", "Finish %d times in the top 3" },
	victoires = { "Win 1 match", "Win %d matches" },
}
function Q.texte(quete)
	local t = quete and TEXTES[quete.c]
	if not t then return "" end
	return quete.but == 1 and t[1] or string.format(t[2], quete.but)
end

-- index : id -> quête, arme -> quête
Q.PAR_ID, Q.PAR_ARME = {}, {}
for _, liste in ipairs({ Q.JOUR, Q.SEMAINE }) do
	for _, groupe in ipairs(liste) do
		for _, x in ipairs(groupe) do Q.PAR_ID[x.id] = x end
	end
end
for _, x in ipairs(Q.ARMES) do Q.PAR_ARME[x.arme] = x end

---------------------------------------------------------------------------
-- QUAND (heure universelle, UTC : la même pour tous les serveurs)
---------------------------------------------------------------------------
local JOUR_S = 86400
function Q.jour(t) return math.floor(t / JOUR_S) end
-- semaine qui commence le lundi (le 1er janvier 1970 était un jeudi)
function Q.semaine(t) return math.floor((Q.jour(t) + 3) / 7) end
function Q.finJour(t) return (Q.jour(t) + 1) * JOUR_S end
function Q.finSemaine(t) return ((Q.semaine(t) + 1) * 7 - 3) * JOUR_S end

local function tirage(groupes, n)
	local t = {}
	for i, g in ipairs(groupes) do t[i] = g[(n % #g) + 1] end
	return t
end
function Q.duJour(jour) return tirage(Q.JOUR, jour) end
function Q.deLaSemaine(semaine) return tirage(Q.SEMAINE, semaine) end

return Q
