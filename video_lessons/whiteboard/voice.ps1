param([Parameter(Mandatory)][string]$Work)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speaker = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $speaker.SelectVoice('Microsoft Hazel Desktop')
    $speaker.Rate = 1
    $items = Get-Content (Join-Path $Work 'script.json') -Raw | ConvertFrom-Json
    for ($i = 0; $i -lt $items.Count; $i++) {
        $speaker.SetOutputToWaveFile((Join-Path $Work "hazel-$i.wav"))
        $speaker.Speak($items[$i][2])
        $speaker.SetOutputToNull()
    }
} finally {
    $speaker.Dispose()
}
