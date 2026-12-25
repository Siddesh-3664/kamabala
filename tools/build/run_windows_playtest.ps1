param([string]$Executable,[int]$Width=1280,[int]$Height=720,[switch]$TouchPreview,[switch]$TimeTrial,[switch]$Night)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$exe = if ($Executable) { (Resolve-Path -LiteralPath $Executable).Path } else { Join-Path $root 'game/Builds/CareerReview/KambalaLegendsCareerReview.exe' }
if (!(Test-Path -LiteralPath $exe)) { throw 'Build the Windows review player first.' }
$run = Join-Path $root ('evidence/S07/windows-playtest-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $run | Out-Null
$log = Join-Path $run 'player.log'
$arguments = @('-screen-width',$Width,'-screen-height',$Height,'-screen-fullscreen','0',
    '-logFile', ('"' + $log + '"'), '-kambala-playtest', ('"' + $run + '"'))
if ($TouchPreview) { $arguments += "-touch-preview" }
if ($TimeTrial) { $arguments += "-time-trial-playtest" }
if ($Night) { $arguments += "-night-playtest" }
# A visible graphics surface is required for the player screenshot test.
$process = Start-Process -FilePath $exe -ArgumentList $arguments -Wait -PassThru
if ($process.ExitCode -ne 0) { throw "Player exited with $($process.ExitCode). See $log" }
if (!(Test-Path -LiteralPath $log) -or !(Select-String -LiteralPath $log -SimpleMatch 'KAMBALA_PLAYTEST_RESULT=PASS' -Quiet)) {
    throw "Playtest did not pass. See $log"
}
if (Select-String -LiteralPath $log -Pattern '^([a-zA-Z0-9_.]+Exception:|Shader error|Error:)' -Quiet) { throw "Runtime errors during playtest. See $log" }
if ($TimeTrial) {
    if (!(Select-String -LiteralPath $log -SimpleMatch 'PLAYTEST_CONFIGURATION=TIME_TRIAL; rivalActive=False' -Quiet)) { throw 'Time trial mode did not hide the rival.' }
    $trialResults = @(Select-String -LiteralPath $log -Pattern '^RACE_RESULT_SAVED; mode=time-trial; won=False;.*wins=(\d+);')
    if ($trialResults.Count -ne 2 -or $trialResults[0].Matches[0].Groups[1].Value -ne $trialResults[1].Matches[0].Groups[1].Value) {
        throw 'Expected two time trial finishes without new wins.'
    }
}
if ($Night -and !(Select-String -LiteralPath $log -SimpleMatch 'PLAYTEST_LIGHTING=NIGHT' -Quiet)) { throw 'Night lighting was not loaded.' }
$requiredShots = @('race.png','result.png')
if ($exe -like '*AnalyticGaitV2Review.exe') {
    $captured = Join-Path $run 'performance-with-captures.json'
    if (!(Test-Path -LiteralPath $captured)) { throw 'Missing screenshot race frame report.' }
    $firstRace = Get-Content -LiteralPath $captured -Raw | ConvertFrom-Json
    if ($firstRace.frames -le 0 -or $firstRace.gameplaySeconds -le 0) { throw 'Empty screenshot race.' }
    $requiredShots += @('title.png','help.png','settings.png','achievements.png','start.png','SIDE.png','LOW.png','WIDE.png','replay.png')
    if (@(Select-String -LiteralPath $log -Pattern '^RACE_RESULT_SAVED;').Count -ne 2) { throw 'Expected exactly two scored races including replay review.' }
}
foreach ($name in $requiredShots) {
    $path = Join-Path $run $name
    if (!(Test-Path -LiteralPath $path) -or (Get-Item -LiteralPath $path).Length -lt 1000) { throw "Missing screenshot $path" }
}
$performancePath = Join-Path $run 'performance.json'
if (!(Test-Path -LiteralPath $performancePath)) { throw 'Missing performance report.' }
$performance = Get-Content -LiteralPath $performancePath -Raw | ConvertFrom-Json
if ($performance.frames -le 0 -or $performance.gameplaySeconds -le 0) { throw 'Invalid performance report.' }
if ($firstRace) {
    & (Join-Path $PSScriptRoot 'compare_race_timing.ps1') -RunDirectory $run
    if ($performance.worstFrame.framesSinceScreenshot -ne -1 -or $performance.worstFrame.intervalMs -ne $performance.worstMs) { throw 'Clean race measurement mismatch.' }
    Write-Output "Screenshot race FPS $($firstRace.averageFps) worst ms $($firstRace.worstMs)"
    Write-Output "Timing race FPS $($performance.averageFps) worst ms $($performance.worstMs)"
}
Write-Output "WINDOWS_PLAYTEST=PASS $run"



