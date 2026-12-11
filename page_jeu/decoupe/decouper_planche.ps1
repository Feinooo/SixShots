Add-Type -AssemblyName System.Drawing
Add-Type -Path "$PSScriptRoot\Vig.cs" -ReferencedAssemblies System.Drawing
$src = "$PSScriptRoot\..\images\planche_source.png"
$o = "$PSScriptRoot\sortie"
New-Item -ItemType Directory -Force $o | Out-Null
# colonnes : gauche commence à x 3, droite à x 629 ; rangées intérieures : r2 y 374 (310), r3 y 694 (246), r4 y 951 (296)
[Vig]::Vignette($src, 3 + 22,   374, 578, 310, 1.07, 1920, 1080, "$o\v1_duel.png")
[Vig]::Vignette($src, 629 + 22, 374, 578, 310, 1.07, 1920, 1080, "$o\v2_noel.png")
[Vig]::Vignette($src, 3 + 14,   694, 594, 246, 1.05, 1920, 1080, "$o\v3_finishers.png")
[Vig]::Vignette($src, 629 + 8,  694, 606, 246, 1.05, 1920, 1080, "$o\v4_skins.png")
[Vig]::Vignette($src, 3 + 34,   951, 554, 296, 1.07, 1920, 1080, "$o\v5_couteau.png")
[Vig]::Vignette($src, 629 + 16, 951, 590, 296, 1.07, 1920, 1080, "$o\v6_maps.png")
[Vig]::Icone($src, 629 + 58, 6, 390, 357, 512, "$o\icone_noel_512.png")
[Vig]::Icone($src, 3 + 58, 6, 390, 357, 512, "$o\icone_normale_512.png")
