$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$android = 'G:\Kamabala\Toolchain\Unity\6000.7.0f1\Editor\Data\PlaybackEngines\AndroidPlayer'
$buildTools = Join-Path $android 'SDK/build-tools/36.0.0'
$apk = Join-Path $root 'game/Builds/OfflineCandidate/KambalaLegends.apk'
$exe = Join-Path $root 'game/Builds/OfflineCandidate/KambalaLegends.exe'
if (!(Test-Path -LiteralPath $apk) -or !(Test-Path -LiteralPath $exe)) { throw 'Build both offline candidates first.' }
$previousJava = $env:JAVA_HOME
try {
    $env:JAVA_HOME = Join-Path $android 'OpenJDK'
    $signature = @(& (Join-Path $buildTools 'apksigner.bat') verify --verbose --print-certs $apk 2>&1)
    if ($LASTEXITCODE -ne 0) { throw 'APK signature verification failed.' }
    $manifest = @(& (Join-Path $buildTools 'aapt.exe') dump badging $apk 2>&1)
    if ($LASTEXITCODE -ne 0) { throw 'APK manifest inspection failed.' }
    $manifestText = $manifest -join "`n"
    if ($manifestText -notmatch "name='com.kambalalegends.game'" -or
        $manifestText -notmatch "native-code: 'arm64-v8a'" -or
        $manifestText -match "uses-permission: name='android.permission.INTERNET'") {
        throw 'Offline package identity, architecture or permissions failed verification.'
    }
    $report = [ordered]@{
        verifiedUtc = [DateTime]::UtcNow.ToString('o')
        apk = [ordered]@{ path = 'game/Builds/OfflineCandidate/KambalaLegends.apk'; bytes = (Get-Item -LiteralPath $apk).Length; sha256 = (Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash }
        windows = [ordered]@{ path = 'game/Builds/OfflineCandidate/KambalaLegends.exe'; bytes = (Get-Item -LiteralPath $exe).Length; sha256 = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash }
        signature = @($signature | ForEach-Object { "$_" })
        manifest = @($manifest | Where-Object { $_ -match '^(package:|sdkVersion:|targetSdkVersion:|uses-permission:|native-code:|application-label:)' } | ForEach-Object { "$_" })
        deviceGameplay = 'Not verified by this script'
    }
    $destination = Join-Path $root 'evidence/S05/offline-candidate-artifacts.json'
    $report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $destination -Encoding UTF8
    Write-Output "OFFLINE_ARTIFACTS=PASS $destination"
}
finally { $env:JAVA_HOME = $previousJava }
