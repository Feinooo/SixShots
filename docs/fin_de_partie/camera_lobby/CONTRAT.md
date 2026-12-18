# CONTRAT — chantier CAMÉRA DU LOBBY (copie de la demande du pilote, 2026-12-18)

Contrat commun : `docs/fin_de_partie/CONTRAT_COMMUN.md` (Studio en lecture seule, pas de `src/`, pas de git).

DEMANDE DU USER : au lobby, « quand je dézoome ma caméra, je peux voir en dehors du lobby ». Son clip :
`C:\Medal\Clips\Roblox\MedalTVRoblox20261218191538028.mp4` (vers 13-22 s il dézoome / tourne la caméra contre un mur : la
caméra passe à travers et on voit l'extérieur : ciel, montagnes, dessous du bâtiment).

ATTENDU : où qu'on soit dans le lobby, quel que soit le zoom ou l'angle, la caméra reste à l'intérieur, ne montre jamais
le dehors, le dessous ou l'envers du décor. Caméra agréable : pas de saut brutal, pas collée dans la tête sans raison.
Ne toucher QUE le lobby : la caméra des matchs (vue FPS) ne change pas, ni la vitrine / l'ouverture des caisses / le
podium qui pilotent la caméra eux-mêmes (ClientLobby/* : qui pilote la caméra en Scriptable). Le lobby v5 ne doit pas
être refait (rien enlevé ni déplacé).

LIVRER : le module complet + où le brancher + PATCH.md si un script existant doit l'appeler + une liste précise de
positions de test (chaque mur, chaque coin, sous le dôme, près des portails, fontaine, boutique, podium) que le pilote
vérifiera en Play. Solution la plus robuste, qui marche aussi sur mobile et se coupe proprement en match. Message final
= résumé court.
