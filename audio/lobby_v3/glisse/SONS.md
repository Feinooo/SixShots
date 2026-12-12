# Sons de la GLISSADE du lobby — synthèse : audio/lobby_v3/glisse_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. M400 = sonie momentanée maximale
(pondération K, 400 ms glissantes) mesurée comme pour les sons LB_ du lobby (audio/lobby/SONS.md) : les LB_
vont de -27 (tic) à -8,5 (victoire) ; ces 3 sons sont réglés à -16 / -16 / -15 (petits sons rejoués souvent).
Ils se jouent tous au MÊME volume dans le jeu (0,6 x volume des effets, comme les LB_).

## LG_Glisse_Depart.wav
- durée 1.00 s ; crête -9.4 dBFS ; RMS -19.0 dBFS ; **M400 -16.0** (cible -16.0) ; centre 854 Hz ; > 8 kHz 0.00 % ; < 150 Hz 6.7 %
- Sifflet qui monte (plongeon) 0,00-0,20 ; FLOP du ventre à 0,20 ; glisse « chhh » qui ralentit + sifflet qui redescend 0,26-0,96 ; paillettes.
  - début du sifflet : **0.001** (prévu 0.000, écart +1 ms) — crête locale -12.4 dBFS
  - FLOP du ventre : **0.200** (prévu 0.200, écart +0 ms) — crête locale -9.4 dBFS

## LG_Glisse_Boing.wav
- durée 0.60 s ; crête -4.4 dBFS ; RMS -17.6 dBFS ; **M400 -16.0** (cible -16.0) ; centre 519 Hz ; > 8 kHz 0.00 % ; < 150 Hz 0.1 %
- « pop » + ressort « boïoïoïng » à 0,00 (note qui monte en 60 ms puis tremble) ; la à 0,10, ré à 0,17.
  - ressort : **0.007** (prévu 0.000, écart +7 ms) — crête locale -4.4 dBFS
  - note la6 : **0.100** (prévu 0.100, écart -0 ms) — crête locale -6.3 dBFS
  - note ré7 : **0.170** (prévu 0.170, écart -0 ms) — crête locale -9.2 dBFS

## LG_Glisse_Bonk.wav
- durée 0.85 s ; crête -1.0 dBFS ; RMS -18.4 dBFS ; **M400 -15.0** (cible -15.0) ; centre 979 Hz ; > 8 kHz 0.02 % ; < 150 Hz 6.1 %
- « bonk » de bois feutré à 0,00 ; étoiles fa# la fa# ré à 0,13 / 0,25 / 0,37 / 0,49.
  - bonk : **0.002** (prévu 0.000, écart +2 ms) — crête locale -1.0 dBFS
  - 1re étoile : **0.130** (prévu 0.130, écart -0 ms) — crête locale -8.2 dBFS
