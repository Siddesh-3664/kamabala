using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using System.IO;

[InitializeOnLoad]
public static class VerifiedAndroidBuild
{
    const string Request = "BuildRequests/android-verified.request";
    const string Output = "Builds/VerifiedAndroid/KambalaLegends.apk";
    static bool busy;
    static VerifiedAndroidBuild() { EditorApplication.update += Poll; }
    static void Poll()
    {
        if (busy || EditorApplication.isCompiling || EditorApplication.isUpdating ||
            EditorApplication.isPlayingOrWillChangePlaymode || !File.Exists(Request)) return;
        busy = true;
        File.Move(Request, Request + "." + System.DateTime.UtcNow.Ticks + ".started");
        EditorApplication.delayCall += Build;
    }
    [MenuItem("Kambala/Build verified Android APK")]
    public static void Build()
    {
        busy = true;
        try
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            if (!EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android))
                throw new System.Exception("Android target switch failed.");
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.kambalalegends.game");
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            EditorUserBuildSettings.buildAppBundle = false;
            Directory.CreateDirectory("Builds/VerifiedAndroid");
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
                locationPathName = Output, target = BuildTarget.Android, options = BuildOptions.None
            });
            string result = $"ANDROID_VERIFIED_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={Output}";
            File.WriteAllText("Builds/VerifiedAndroid/result.txt", result);
            Debug.Log(result);
        }
        catch (System.Exception e)
        {
            Directory.CreateDirectory("Builds/VerifiedAndroid");
            File.WriteAllText("Builds/VerifiedAndroid/result.txt", e.ToString());
            Debug.LogException(e);
        }
        finally { busy = false; }
    }
}
