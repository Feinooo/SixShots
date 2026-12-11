--[[
	SIXSHOT REVOLVERS — ANGLAIS (ModuleScript : ReplicatedStorage.Traductions.en)
	Le jeu est écrit en anglais : pas de « textes » ici, seulement les phrases SOURCE du chat des bots.
	Chaque autre langue reprend les mêmes clés de « bots » (pas forcément le même nombre de phrases).
	{1} = pseudo du joueur dont on parle (serie_joueur, kill_joueur).
	Règles (demande du user, 2026-12-11) : des réactions courtes comme de vrais joueurs (minuscules, « gg »...),
	jamais méchantes ni insultantes (jeu pour enfants), et un bot ne dit jamais qu'il est un humain.
]]
return {
	textes = {},
	bots = {
		-- début de partie
		debut = { "gl", "glhf", "gl everyone", "lets go", "hi", "yo", "hey guys", "this map again lol", "i love this map", "ready", "lets gooo" },
		-- fin de partie (un autre a gagné)
		fin = { "gg", "ggs", "gg wp", "gg!", "good game", "gg everyone", "close one gg", "one more?", "rematch?", "ggs that was fun" },
		-- fin de partie : ce bot a gagné
		victoire = { "lets gooo", "gg i won lol", "yesss", "gg wp everyone", "first place lets go", "gg that was close" },
		-- ce bot vient d'être tué par un joueur
		mort_joueur = { "nice shot", "bruh", "how", "no way", "wow", "i was reloading", "rip", "close one", "ok that was clean", "nooo", "lol", "u got me", "nice" },
		mort_tete = { "headshot?? wow", "clean headshot", "nice aim", "that aim tho", "how did u hit that", "my head lol" },
		mort_couteau = { "the knife??", "knifed lol", "nooo not the knife", "that knife was sick", "how did u knife me", "sneaky" },
		mort_finisher = { "that finisher is crazy", "what was that lol", "that animation tho", "wow that finisher", "i need that skin" },
		mort_baril = { "the barrel lol", "boom", "forgot about the barrels", "barrels are op", "who shot the barrel" },
		mort_chute = { "oops", "i fell lol", "bruh i fell", "where did the floor go", "lol oops" },
		-- ce bot vient de tuer un joueur ({1} = son pseudo)
		kill_joueur = { "got u", "gotcha", "nice try", "sorry lol", "ha", "too slow", "close one", "lol", "almost had me", "gotcha {1}" },
		-- ce bot tue le joueur qui l'avait tué juste avant
		vengeance = { "revenge", "got u back", "payback", "we're even now", "revenge lol" },
		-- ce bot enchaîne les kills
		serie_bot = { "im on fire", "5 in a row lets go", "someone stop me lol", "streak!!", "cant miss today" },
		-- un joueur enchaîne les kills ({1} = son pseudo)
		serie_joueur = { "{1} is on fire", "someone stop {1}", "{1} ur cracked", "how is {1} so good", "big streak {1}", "everyone go for {1} lol" },
		-- réponses quand un joueur écrit « gg » ou dit bonjour
		rep_gg = { "gg", "ggs", "gg wp", "gg!" },
		rep_salut = { "hi", "hey", "yo", "hello", "heyy" },
	},
}
