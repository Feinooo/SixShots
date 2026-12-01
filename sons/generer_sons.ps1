# SIX SHOTS — fabrique les sons du jeu (fichiers .wav originaux, sans droits d'auteur)
# Lancer : powershell -ExecutionPolicy Bypass -File generer_sons.ps1
# Résultat : touche.wav, tete.wav, kill.wav, tir.wav dans ce dossier.

$ErrorActionPreference = "Stop"
$TAUX = 44100
$dossier = Split-Path -Parent $MyInvocation.MyCommand.Path
$alea = New-Object System.Random 7

function Ecrire-Wav([string]$nom, [double[]]$s) {
    # normalisation à 90 %
    $max = 0.0001
    foreach ($v in $s) { $a = [math]::Abs($v); if ($a -gt $max) { $max = $a } }
    $k = 0.9 / $max
    $chemin = Join-Path $dossier $nom
    $fs = [System.IO.File]::Create($chemin)
    $w = New-Object System.IO.BinaryWriter($fs)
    $octets = $s.Length * 2
    $w.Write([System.Text.Encoding]::ASCII.GetBytes("RIFF")); $w.Write([int](36 + $octets))
    $w.Write([System.Text.Encoding]::ASCII.GetBytes("WAVEfmt ")); $w.Write([int]16)
    $w.Write([int16]1); $w.Write([int16]1); $w.Write([int]$TAUX); $w.Write([int]($TAUX * 2))
    $w.Write([int16]2); $w.Write([int16]16)
    $w.Write([System.Text.Encoding]::ASCII.GetBytes("data")); $w.Write([int]$octets)
    foreach ($v in $s) { $w.Write([int16][math]::Round([math]::Max(-1, [math]::Min(1, $v * $k)) * 32767)) }
    $w.Close()
    Write-Output ("{0} : {1:N2} s" -f $nom, ($s.Length / $TAUX))
}

$DEUXPI = 2 * [math]::PI

# 1) TOUCHE (50 dégâts) : « tock » sec et court
$n = [int]($TAUX * 0.12); $s = New-Object double[] $n
for ($i = 0; $i -lt $n; $i++) {
    $t = $i / $TAUX
    $s[$i] = [math]::Sin($DEUXPI * 950 * $t) * [math]::Exp(-$t * 45) * 0.8 `
           + [math]::Sin($DEUXPI * 1900 * $t) * [math]::Exp(-$t * 70) * 0.3 `
           + ($alea.NextDouble() * 2 - 1) * [math]::Exp(-$t * 260) * 0.5
}
Ecrire-Wav "touche.wav" $s

# 2) TÊTE (100 dégâts) : « ding » métallique satisfaisant + petit « thunk »
$n = [int]($TAUX * 0.7); $s = New-Object double[] $n
for ($i = 0; $i -lt $n; $i++) {
    $t = $i / $TAUX
    $cloche = [math]::Sin($DEUXPI * 1568 * $t) * 0.6 + [math]::Sin($DEUXPI * 2352 * $t) * 0.35 + [math]::Sin($DEUXPI * 3140 * $t) * 0.2 + [math]::Sin($DEUXPI * 4705 * $t) * 0.08
    $s[$i] = $cloche * [math]::Exp(-$t * 6) `
           + [math]::Sin($DEUXPI * 210 * $t) * [math]::Exp(-$t * 32) * 0.55 `
           + ($alea.NextDouble() * 2 - 1) * [math]::Exp(-$t * 300) * 0.45
}
Ecrire-Wav "tete.wav" $s

# 3) KILL : petit carillon de 3 notes qui monte + souffle grave
$n = [int]($TAUX * 0.6); $s = New-Object double[] $n
$notes = @(@(0.0, 784), @(0.06, 988), @(0.12, 1319))
for ($i = 0; $i -lt $n; $i++) {
    $t = $i / $TAUX
    $v = [math]::Sin($DEUXPI * 120 * $t) * [math]::Exp(-$t * 14) * 0.35
    foreach ($note in $notes) {
        $d = $t - $note[0]
        if ($d -ge 0) {
            $f = $note[1]
            $v += ([math]::Sin($DEUXPI * $f * $d) + 0.3 * [math]::Sin($DEUXPI * $f * 3 * $d)) * [math]::Exp(-$d * 9) * 0.5
        }
    }
    $s[$i] = $v
}
Ecrire-Wav "kill.wav" $s

# 4) TIR DU SHERIFF : claquement + corps de bruit + basse qui descend + écho
$n = [int]($TAUX * 0.6); $s = New-Object double[] $n
$bas = 0.0; $prec = 0.0
for ($i = 0; $i -lt $n; $i++) {
    $t = $i / $TAUX
    $bruit = $alea.NextDouble() * 2 - 1
    $bas += 0.22 * ($bruit - $bas)              # bruit grave (corps de l'explosion)
    $aigu = $bruit - $prec; $prec = $bruit       # bruit aigu (claquement)
    $freq = 95 * [math]::Exp(-$t * 6) + 38
    $basse = [math]::Sin($DEUXPI * $freq * $t) * [math]::Exp(-$t * 11)
    $s[$i] = $aigu * [math]::Exp(-$t * 70) * 0.7 `
           + $bas * [math]::Exp(-$t * 16) * 2.2 `
           + $basse * 0.9 `
           + $bas * [math]::Exp(-$t * 4.5) * 0.35
}
# écho léger
$retard = [int]($TAUX * 0.085)
for ($i = $n - 1; $i -ge $retard; $i--) { $s[$i] += $s[$i - $retard] * 0.25 }
Ecrire-Wav "tir.wav" $s
