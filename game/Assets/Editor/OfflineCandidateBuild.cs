using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>Build a local, non-development candidate for offline sideload review.</summary>
public static class OfflineCandidateBuild
{
    const string Scene = "Assets/Scenes/PrototypeRace.unity";
    const string Output = "Builds/OfflineCandidate/KambalaLegends";

    public static void Validate()
    {
        var spray = Resources.Load<Shader>("SiltSpray");
        if (!spray || ShaderUtil.ShaderHasError(spray))
            throw new System.Exception("Missing or invalid hoof spray shader");
        CoastalSkyPipeline.Generate();
        RaceViewValidation.Run();
        ScreenLayoutValidation.Run();
        GroundValidation.Run();
        RunnerValidation.Run();
        HoofTravelValidation.Run();
        RhythmValidation.Run();
        RaceFlowValidation.Run();
        RaceRecordsValidation.Run();
        PrototypeRaceFlowValidation.Run();
        CareerSeriesValidation.Run();
        FieldSurfaceValidation.Run();
        CrowdValidation.Run();
        HaggaEquipmentValidation.Run();
        HaggaPairPipeline.ValidateAnalyticResource();
        BuffaloAnalyticPipeline.ValidateContactEvents();
        Debug.Log("OFFLINE_CANDIDATE_VALIDATION=PASS");
    }

    static void Configure()
    {
        PlayerSettings.companyName = "Kambala Legends";
        PlayerSettings.productName = "Kambala Legends";
        PlayerSettings.bundleVersion = "0.9.0";
        PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.kambalalegends.game");
        PlayerSettings.Android.bundleVersionCode = 1;
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        PrototypeSetup.CreatePrototypeMaterials();
    }

    public static void Windows()
    {
        Configure();
        MudTrackPipeline.Generate();
        Build(BuildTarget.StandaloneWindows64, Output + ".exe");
    }

    [MenuItem("Kambala/Build Android offline APK")]
    public static void Android()
    {
        Configure();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        Build(BuildTarget.Android, Output + ".apk");
    }

    static void Build(BuildTarget target, string path)
    {
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { Scene }, locationPathName = path,
            target = target, options = BuildOptions.None
        });
        Debug.Log($"OFFLINE_CANDIDATE_BUILD={report.summary.result}; target={target}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Offline candidate build failed.");
    }
}




