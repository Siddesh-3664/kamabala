$ErrorActionPreference = 'Stop'
$rootDir = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$unityExe = 'G:\Kamabala\Toolchain\Unity\6000.7.0f1\Editor\Unity.exe'
$projectDir = Join-Path $rootDir 'game'
$evidenceDir = Join-Path $rootDir 'evidence/S05'

function Invoke-UnityStep($method, $target, $logName, $marker) {
    $logPath = Join-Path $evidenceDir $logName
    $unityArgs = @('-batchmode','-nographics','-quit','-projectPath',$projectDir,'-buildTarget',$target,'-executeMethod',$method,'-logFile',$logPath)
    $process = Start-Process -FilePath $unityExe -ArgumentList $unityArgs -WindowStyle Hidden -Wait -PassThru
    if ($process.ExitCode -ne 0 -or !(Select-String -LiteralPath $logPath -SimpleMatch $marker -Quiet)) {
        throw "Unity step $method failed (exit $($process.ExitCode)); see $logPath"
    }
    Write-Output "$method passed: $logPath"
}

Invoke-UnityStep 'CareerSeriesValidation.Run' 'Win64' 'career-training-audio-validation.log' 'TRAINING_DRILL_VALIDATION=PASS'
Invoke-UnityStep 'PrototypeSetup.BuildWindowsCareerReview' 'Win64' 'career-training-audio-windows-build.log' 'CAREER_WINDOWS_BUILD_RESULT=Succeeded; errors=0'
Invoke-UnityStep 'PrototypeSetup.BuildAndroidCareerReview' 'Android' 'career-training-audio-android-build.log' 'CAREER_ANDROID_BUILD_RESULT=Succeeded; errors=0'

