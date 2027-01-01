# Assemble des images en une planche (sans Blender) :  powershell -File planche.ps1 <sortie.jpg> <colonnes> <largeur d'une case> image1 image2 ...
param([string]$Sortie, [int]$Col, [int]$Larg, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Images)
Add-Type -AssemblyName System.Drawing
$liste = @(); foreach ($m in $Images) { $liste += (Get-ChildItem $m | Sort-Object Name | ForEach-Object { $_.FullName }) }
$h = 0; foreach ($f in $liste) { $i = [System.Drawing.Image]::FromFile($f); $h = [Math]::Max($h, [int]($i.Height * $Larg / $i.Width)); $i.Dispose() }
$n = [Math]::Ceiling($liste.Count / $Col); $marge = 6
$T = New-Object System.Drawing.Bitmap ($Col * ($Larg + $marge) - $marge), ([int]($n * ($h + $marge) - $marge))
$dessin = [System.Drawing.Graphics]::FromImage($T); $dessin.Clear([System.Drawing.Color]::FromArgb(16, 16, 20)); $dessin.InterpolationMode = 'HighQualityBicubic'
for ($k = 0; $k -lt $liste.Count; $k++) {
  $i = [System.Drawing.Image]::FromFile($liste[$k])
  $dessin.DrawImage($i, ($k % $Col) * ($Larg + $marge), [int][Math]::Floor($k / $Col) * ($h + $marge), $Larg, [int]($i.Height * $Larg / $i.Width)); $i.Dispose()
}
$c = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$p = New-Object System.Drawing.Imaging.EncoderParameters 1
$p.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 88L
$T.Save($Sortie, $c, $p); $dessin.Dispose(); $T.Dispose(); "FINI $Sortie ($($liste.Count) images)"
