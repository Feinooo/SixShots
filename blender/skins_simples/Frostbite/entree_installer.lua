-- Frostbite : entrée à ajouter dans CARTES de blender/skins_simples/installer_skins_sa.lua
-- (__ID_..._COULEUR__ = ID d'image de Frostbite_Couleur.png, etc. ; _EMISSIF_ = Frostbite_Emissif.png ;
--  _LAME_ = cartes Frostbite_Lame_*.png)
	Frostbite = {
		Arme = { couleur = __ID_FROSTBITE_COULEUR__, metal = __ID_FROSTBITE_METAL__, rugo = __ID_FROSTBITE_RUGOSITE__, normale = __ID_FROSTBITE_NORMALE__,
			emissif = __ID_FROSTBITE_EMISSIF__, force = 1.5, teinte = Color3.fromRGB(70, 186, 235) },
		Lame = { couleur = __ID_FROSTBITE_LAME_COULEUR__, metal = __ID_FROSTBITE_LAME_METAL__, rugo = __ID_FROSTBITE_LAME_RUGOSITE__, normale = __ID_FROSTBITE_LAME_NORMALE__ },
	},
