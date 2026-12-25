param([string]$Sdk = 'G:\Kamabala\Toolchain\Unity\6000.7.0f1\Editor\Data\DotNetSdk')
$ErrorActionPreference='Stop'
$runtime = Get-ChildItem "$Sdk/shared/Microsoft.NETCore.App/10.*" -Directory | Select-Object -First 1
$refs=Get-ChildItem "$runtime/*.dll" | Where-Object Name -Match '^(System.Private.CoreLib|System.Runtime|System.Console|netstandard)\.dll$' | ForEach-Object {"-r:$($_.FullName)"}
$out='game/Logs/RivalTests'
& "$Sdk/dotnet.exe" "$Sdk/sdk/10.0.303/Roslyn/bincore/csc.dll" -nologo -nostdlib @refs "-out:$out.dll" tools/build/RivalTests.cs game/Assets/Scripts/RivalRacePacer.cs game/Assets/Scripts/RaceStepClock.cs game/Assets/Scripts/RaceRhythm.cs game/Assets/Scripts/LaneBalance.cs game/Assets/Scripts/RaceLaunchTiming.cs game/Assets/Scripts/TeamPace.cs game/Assets/Scripts/Championship.cs
if ($LASTEXITCODE) {exit $LASTEXITCODE}
'{"runtimeOptions":{"tfm":"net10.0","framework":{"name":"Microsoft.NETCore.App","version":"10.0.0"}}}' | Set-Content "$out.runtimeconfig.json" -Encoding ascii
& "$Sdk/dotnet.exe" "$out.dll"
exit $LASTEXITCODE


