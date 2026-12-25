param([Parameter(Mandatory=$true)][string]$RunDirectory)
$ErrorActionPreference = 'Stop'
$dir = (Resolve-Path -LiteralPath $RunDirectory).Path
$first = Get-Content -Raw -LiteralPath (Join-Path $dir 'performance-with-captures.json') | ConvertFrom-Json
$second = Get-Content -Raw -LiteralPath (Join-Path $dir 'performance.json') | ConvertFrom-Json
foreach ($field in @('device','graphicsDevice','unityVersion','quality','targetFps')) {
    if ($first.$field -ne $second.$field) { throw "Inconsistent $field between passes" }
}
foreach ($report in @($first,$second)) {
    if ($report.frames -lt 1 -or $report.gameplaySeconds -lt 1 -or $report.qualityChanged -or
        $report.worstFrame.intervalMs -ne $report.worstMs -or
        $report.firstSlowFrames.Count -ne [Math]::Min(64,[int]$report.slowFrameCount)) {
        throw 'Inconsistent performance report'
    }
}
if ($second.worstFrame.framesSinceScreenshot -ne -1) { throw 'Unexpected screenshot in timing pass' }
$results=@(Select-String -LiteralPath (Join-Path $dir 'player.log') -Pattern '^RACE_RESULT_SAVED;.*? time=([0-9.]+);')
if ($results.Count -ne 2) { throw 'Two scored races required' }
$scores=@($results | ForEach-Object { $_.Matches[0].Groups[1].Value })
$summary=[ordered]@{
    device=$second.device
    graphicsDevice=$second.graphicsDevice
    quality=$second.quality
    raceSeconds=$scores
    captureRaceSlowFrames=$first.slowFrameCount
    captureRaceDetailsCount=$first.firstSlowFrames.Count
    immediatelyAfterScreenshot=@($first.firstSlowFrames | Where-Object { $_.framesSinceScreenshot -eq 1 }).Count
    captureWorstMs=$first.worstMs
    timingRaceSlowFrames=$second.slowFrameCount
    timingWorstMs=$second.worstMs
    timingAverageFPS=$second.averageFps
    timingP95Ms=$second.p95Ms
    timingP99Ms=$second.p99Ms
    timingFrames=$second.frames
    limits='Development player. First race also collects stance data. Second race runs after replay with warmed resources. No phone or sustained performance inference.'
}
$summary | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $dir 'comparison.json') -Encoding utf8
Write-Output "PAIRED_TIMING=PASS $dir"
