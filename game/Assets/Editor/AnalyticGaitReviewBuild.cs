using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>Produces separate review builds with the analytic gait candidate.</summary>
public static class AnalyticGaitReviewBuild
{
    const string Scene = "Assets/Scenes/PrototypeRace.unity";
    const string Output = "Builds/AnalyticGaitV2Review/KambalaLegendsAnalyticGaitV2Review";

    [MenuItem("Kambala/Build Windows review")]
    public static void Windows()
    {
        RaceViewValidation.Run();
        PrototypeSetup.CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        Build(BuildTarget.StandaloneWindows64, Output + ".exe");
    }

    public static void Android()
    {
        PrototypeSetup.CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        Build(BuildTarget.Android, Output + ".apk");
    }

    static void Build(BuildTarget target, string path)
    {
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { Scene }, locationPathName = path,
            target = target, options = BuildOptions.Development
        });
        Debug.Log($"ANALYTIC_GAIT_BUILD={report.summary.result}; target={target}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Analytic gait review build failed.");
    }
}


