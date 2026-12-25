$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$android = 'G:\Kamabala\Toolchain\Unity\6000.7.0f1\Editor\Data\PlaybackEngines\AndroidPlayer'
$tools = Join-Path $android 'SDK\build-tools\36.0.0'
$apk = Join-Path $root 'game\Builds\CareerReview\KambalaLegendsCareerReview.apk'
$exe = Join-Path $root 'game\Builds\CareerReview\KambalaLegendsCareerReview.exe'
$oldJava = $env:JAVA_HOME
try {
    $env:JAVA_HOME = Join-Path $android 'OpenJDK'
    $signature = & (Join-Path $tools 'apksigner.bat') verify --verbose $apk 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0 -or $signature -notmatch 'Verified using v2 scheme.*true') { throw 'APK signature verification failed.' }
    $badging = & (Join-Path $tools 'aapt.exe') dump badging $apk 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw 'APK manifest inspection failed.' }
    $manifest = @($badging -split "`n" | Where-Object { $_ -match '^(package:|sdkVersion:|targetSdkVersion:|native-code:)' } | ForEach-Object { $_.Trim() })
    $report = [ordered]@{
        verifiedUtc = [DateTime]::UtcNow.ToString('o')
        apk = [ordered]@{ path = $apk; bytes = (Get-Item -LiteralPath $apk).Length; sha256 = (Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash; signature = $signature.Trim(); manifest = $manifest }
        windows = [ordered]@{ path = $exe; bytes = (Get-Item -LiteralPath $exe).Length; sha256 = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash; hashScope = 'Executable only, accompanying data folder required' }
    }
    $output = Join-Path $root 'evidence\S05\review-artifacts.json'
    $report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $output -Encoding utf8
    Write-Output "REVIEW_ARTIFACT_VERIFICATION=PASS $output"
}
finally { $env:JAVA_HOME = $oldJava }
