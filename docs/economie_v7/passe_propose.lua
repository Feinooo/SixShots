-- PASSE DE COMBAT, saison 1 : PROPOSITION du 2026-12-23 (agent ÉCONOMIE). À recopier dans src/ReplicatedStorage/LobbyCommun.lua
-- à la place de C.PASSE.GRATUIT et C.PASSE.PREMIUM (mêmes aides P, O, K). Contrôlé par calculs.py, qui LIT ce fichier.
-- Changer un palier déjà joué = la migration versionPasse 4 (PROPOSITION.md).

-- (2026-12-23, demande du user) des caisses à la place d'une partie des pièces. Aucun skin ne bouge, aucune caisse d'avant
-- n'est retirée, aucun palier ne vaut moins qu'avant (sauf les 500 pièces du 50, retirées exprès : LEGEND VAULT seule).
C.PASSE.GRATUIT = {
	P(100), K("Starter"), O("Frontier"), K("Starter"), P(150), O("Marshal"), K("Outlaw"), K("Starter"), P(200), O("Ironclad"),    -- 1-10
	K("Starter", 2), K("Outlaw"), O("Solaris"), P(300), O("Tactical"), P(200), K("Starter"), K("Outlaw"), P(250), K("Bounty"),    -- 11-20
	P(250), K("Starter"), O("Eclipse"), K("Outlaw"), K("Starter", 2), P(300), K("Bounty"), K("Starter"), P(300), O("Frostwyrm"),  -- 21-30
	K("Outlaw"), P(300), K("Outlaw"), P(300), K("Starter", 2), P(350), K("Starter"), K("Outlaw"), P(350), K("Bounty"),            -- 31-40
	K("Starter", 2), K("Outlaw"), P(350), K("Starter", 2), K("Bounty"), P(400), K("Outlaw"), P(500), K("Outlaw"),                 -- 41-49
	K("Vault"),                                                                                                                    -- 50
}
-- premium : 5 CHRISTMAS CRATE (5, 15, 25, 35, 45), données toute la saison même après Noël (vendues avec le passe) ; le WYRMFIRE
-- seul au 50. Le palier 1 est offert à TOUS : jamais de caisse dessus. Jamais de STARTER ici (elle n'a pas de prix, donc pas de
-- remplacement en pièces dans les pays sans caisses : C.recompensePasse).
C.PASSE.PREMIUM = {
	P(150), K("Outlaw"), P(200), K("Outlaw"), K("Noel"), P(250), K("Bounty"), O("Crimsonite"), K("Outlaw"), P(600),               -- 1-10
	K("Outlaw"), P(250), K("Bounty"), K("Outlaw"), K("Noel"), K("Outlaw"), P(300), O("Sovereign"), K("Outlaw"), P(800),           -- 11-20
	K("Outlaw"), P(300), K("Bounty"), P(300), K("Noel"), P(350), K("Outlaw"), P(350), K("Outlaw"), P(1000),                       -- 21-30
	P(350), K("Outlaw"), P(350), K("Bounty"), K("Noel"), K("Outlaw"), O("Chronos"), P(400), K("Outlaw"), P(1200),                 -- 31-40
	K("Outlaw"), P(400), K("Bounty"), P(400), K("Noel"), K("Outlaw"), P(500), K("Vault"), P(500),                                 -- 41-49
	O("Wyrmfire"),                                                                                                                 -- 50
}
