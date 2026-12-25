using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;
using System;

public static class PrototypeSetup
{
    [MenuItem("Kambala/Build Playable Prototype Scene")]
    public static void CreateScene()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject("Kambala Legends Prototype Race");
        root.AddComponent<PrototypeRace>();
        EditorSceneManager.SaveScene(scene, "Assets/Scenes/PrototypeRace.unity");
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Scenes/PrototypeRace.unity", true) };
        AssetDatabase.SaveAssets();
        Debug.Log("Created Assets/Scenes/PrototypeRace.unity and set it as the only build scene.");
    }

    [MenuItem("Kambala/Create Prototype Materials")]
    public static void CreatePrototypeMaterials()
    {
        const string folder = "Assets/Resources/PrototypeMaterials";
        Directory.CreateDirectory(folder);
        var shader = Shader.Find("Standard");
        if (shader == null) throw new System.Exception("Unity Standard shader is unavailable.");
        CreateMaterial(folder + "/Mud.mat", shader, new Color(.24f,.14f,.08f), .88f);
        CreateMaterial(folder + "/Hide.mat", shader, new Color(.13f,.15f,.14f), .64f);
        CreateMaterial(folder + "/Head.mat", shader, new Color(.12f,.13f,.12f), .58f);
        CreateMaterial(folder + "/Leg.mat", shader, new Color(.09f,.1f,.095f), .7f);
        CreateMaterial(folder + "/Horn.mat", shader, new Color(.45f,.4f,.31f), .5f);
        CreateMaterial(folder + "/Vegetation.mat", shader, new Color(.065f,.19f,.055f), .28f);
        CreateMaterial(folder + "/Wood.mat", shader, new Color(.25f,.16f,.08f), .82f);
        CreateMaterial(folder + "/Yoke.mat", shader, new Color(.28f,.17f,.08f), .75f);
        CreateMaterial(folder + "/HaggaRope.mat", shader, new Color(.22f,.15f,.085f), .34f);
        CreateGrassGroundMaterial(folder, shader);
        CreateGreenGrassCandidateMaterial(folder, shader);
        var leaf=AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Environment/CoconutPalm/Materials/Coconut_leaflets_yellow-green.mat");
        if(leaf)
        {
            leaf.SetFloat("_Glossiness",.1f);
            leaf.SetFloat("_SpecularHighlights",0);
            leaf.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
            leaf.SetFloat("_GlossyReflections",0);
            leaf.EnableKeyword("_GLOSSYREFLECTIONS_OFF");
            EditorUtility.SetDirty(leaf);
        }
        CreateWaterDropletMaterial();
        CreateWaterRippleMaterial();
        CoastalSkyPipeline.Generate();
        var groveShader=Shader.Find("Kambala/Grove");
        if(!groveShader || ShaderUtil.ShaderHasError(groveShader)) throw new Exception("Invalid grove shader");
        const string grovePath=folder+"/Grove.mat";
        var grove=AssetDatabase.LoadAssetAtPath<Material>(grovePath);
        if(!grove) {grove=new Material(groveShader);AssetDatabase.CreateAsset(grove,grovePath);}
        grove.SetTexture("_Noise",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environment/CoastalCloudNoise.png"));
        EditorUtility.SetDirty(grove);
        BuffaloAnalyticPipeline.ApplyHide();
        CoconutPalmPipeline.ValidatePalm();
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
    }

    static void CreateWaterRippleMaterial()
    {
        const string path = "Assets/Resources/PrototypeMaterials/WaterRipple.mat";
        Shader shader = Shader.Find("Kambala/Water Droplet");
        if (shader == null) throw new Exception("Kambala/Water Droplet shader is missing.");
        var material = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (material == null)
        {
            material = new Material(shader);
            AssetDatabase.CreateAsset(material, path);
        }
        material.shader = shader;
        material.color = new Color(.46f, .50f, .49f, .46f);
        material.SetFloat("_Glossiness", .96f);
        material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
        EditorUtility.SetDirty(material);
        Debug.Log("WATER_RIPPLE_MATERIAL=PASS; shader=Kambala/Water Droplet; mode=transparent PBR; geometry=pooled expanding 3D annulus");
    }

    static void CreateWaterDropletMaterial()
    {
        const string path = "Assets/Resources/PrototypeMaterials/WaterDroplet.mat";
        Shader shader = Shader.Find("Kambala/Water Droplet");
        if (shader == null) throw new Exception("Kambala/Water Droplet shader is missing.");
        var material = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (material == null)
        {
            material = new Material(shader);
            AssetDatabase.CreateAsset(material, path);
        }
        material.shader = shader;
        material.color = new Color(.42f, .35f, .28f, .72f);
        material.SetFloat("_Glossiness", .9f);
        material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
        EditorUtility.SetDirty(material);
        Debug.Log("WATER_DROPLET_MATERIAL=PASS; shader=Kambala/Water Droplet; mode=transparent PBR; procedural=generated 3D particle mesh");
    }

    static void CreateGrassGroundMaterial(string materialFolder, Shader shader)
    {
        const string textureFolder = "Assets/Resources/PrototypeTextures/GrassGround";
        const string diffusePath = textureFolder + "/grass_ground_diff_2k.jpg";
        const string normalPath = textureFolder + "/grass_ground_nor_dx_2k.jpg";
        const string roughnessPath = textureFolder + "/grass_ground_rough_2k.jpg";
        if (!File.Exists(diffusePath) || !File.Exists(normalPath) || !File.Exists(roughnessPath))
        {
            Debug.LogWarning("GrassGround PBR source maps are incomplete; skipping generated field material.");
            return;
        }
        ConfigureTexture(diffusePath, TextureImporterType.Default, true, false);
        ConfigureTexture(normalPath, TextureImporterType.NormalMap, false, false);
        ConfigureTexture(roughnessPath, TextureImporterType.Default, false, true);
        string smoothnessPath = textureFolder + "/grass_ground_smoothness.png";
        if (!File.Exists(smoothnessPath) || File.GetLastWriteTimeUtc(smoothnessPath) < File.GetLastWriteTimeUtc(roughnessPath))
            GenerateSmoothnessMap(roughnessPath, smoothnessPath);
        ConfigureTexture(smoothnessPath, TextureImporterType.Default, false, false);

        var diffuse = AssetDatabase.LoadAssetAtPath<Texture2D>(diffusePath);
        var normal = AssetDatabase.LoadAssetAtPath<Texture2D>(normalPath);
        var smoothness = AssetDatabase.LoadAssetAtPath<Texture2D>(smoothnessPath);
        if (!diffuse || !normal || !smoothness) throw new Exception("GrassGround textures failed to import.");
        string matPath = materialFolder + "/GrassGround.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(matPath);
        if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, matPath); }
        mat.shader = shader;
        mat.color = Color.white;
        mat.SetTexture("_MainTex", diffuse);
        mat.SetTexture("_BumpMap", normal);
        mat.SetFloat("_BumpScale", .72f);
        mat.SetFloat("_Metallic", 0f);
        mat.SetTexture("_MetallicGlossMap", smoothness);
        mat.SetFloat("_SmoothnessTextureChannel", 0f);
        mat.SetFloat("_GlossMapScale", 1f);
        mat.SetFloat("_Glossiness", .4f);
        EditorUtility.SetDirty(mat);
        Debug.Log("GRASS_GROUND_PBR=PASS; maps=albedo+normal+roughness-derived-smoothness; source=PolyHaven-CC0");
    }

    static void CreateGreenGrassCandidateMaterial(string materialFolder, Shader shader)
    {
        const string textureFolder = "Assets/Resources/PrototypeTextures/GrassGreenCandidate";
        const string diffusePath = textureFolder + "/grass003_color_1k.jpg";
        const string normalPath = textureFolder + "/grass003_normal_dx_1k.jpg";
        const string roughnessPath = textureFolder + "/grass003_roughness_1k.jpg";
        if (!File.Exists(diffusePath) || !File.Exists(normalPath) || !File.Exists(roughnessPath))
            throw new Exception("Grass003 CC0 candidate maps are incomplete.");
        ConfigureTexture(diffusePath, TextureImporterType.Default, true, false);
        ConfigureTexture(normalPath, TextureImporterType.NormalMap, false, false);
        ConfigureTexture(roughnessPath, TextureImporterType.Default, false, true);
        string smoothnessPath = textureFolder + "/grass003_smoothness.png";
        if (!File.Exists(smoothnessPath) || File.GetLastWriteTimeUtc(smoothnessPath) < File.GetLastWriteTimeUtc(roughnessPath))
            GenerateSmoothnessMap(roughnessPath, smoothnessPath);
        ConfigureTexture(smoothnessPath, TextureImporterType.Default, false, false);
        var mat = AssetDatabase.LoadAssetAtPath<Material>(materialFolder + "/GrassGreenCandidate.mat");
        if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, materialFolder + "/GrassGreenCandidate.mat"); }
        mat.shader = shader;
        mat.color = new Color(.55f,.64f,.48f);
        mat.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(diffusePath));
        mat.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(normalPath));
        mat.SetFloat("_BumpScale", .55f);
        mat.SetTexture("_MetallicGlossMap", AssetDatabase.LoadAssetAtPath<Texture2D>(smoothnessPath));
        mat.SetFloat("_Metallic", 0f);
        mat.SetFloat("_GlossMapScale", .19f);
        mat.SetFloat("_Glossiness", .3f);
        mat.EnableKeyword("_NORMALMAP");
        mat.EnableKeyword("_METALLICGLOSSMAP");
        EditorUtility.SetDirty(mat);
        Debug.Log("GRASS_GREEN_CANDIDATE_PBR=PASS; maps=albedo+DirectX-normal+roughness-derived-smoothness; source=ambientCG-Grass003-CC0");
    }

    static void ConfigureTexture(string path, TextureImporterType type, bool srgb, bool readable)
    {
        AssetDatabase.ImportAsset(path);
        var importer = AssetImporter.GetAtPath(path) as TextureImporter;
        if (importer == null) throw new Exception("Texture importer unavailable: " + path);
        bool changed = importer.textureType != type || importer.sRGBTexture != srgb || importer.isReadable != readable ||
            !importer.mipmapEnabled || importer.wrapMode != TextureWrapMode.Repeat || importer.maxTextureSize != 2048 ||
            importer.textureCompression != TextureImporterCompression.Compressed;
        if (changed)
        {
            importer.textureType = type;
            importer.sRGBTexture = srgb;
            importer.isReadable = readable;
            importer.mipmapEnabled = true;
            importer.wrapMode = TextureWrapMode.Repeat;
            importer.maxTextureSize = 2048;
            importer.textureCompression = TextureImporterCompression.Compressed;
            importer.SaveAndReimport();
        }
    }

    static void GenerateSmoothnessMap(string roughnessPath, string outputPath)
    {
        var roughness = AssetDatabase.LoadAssetAtPath<Texture2D>(roughnessPath);
        if (!roughness || !roughness.isReadable) throw new Exception("Readable roughness map unavailable.");
        var src = roughness.GetPixels32();
        var packed = new Color32[src.Length];
        for (int i = 0; i < src.Length; i++) packed[i] = new Color32(0, 0, 0, (byte)(255 - src[i].r));
        var output = new Texture2D(roughness.width, roughness.height, TextureFormat.RGBA32, false, true);
        output.SetPixels32(packed);
        output.Apply(false, false);
        File.WriteAllBytes(outputPath, output.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(output);
        AssetDatabase.ImportAsset(outputPath);
    }

    static void CreateMaterial(string path, Shader shader, Color color, float smoothness)
    {
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, path); }
        mat.shader = shader;
        mat.color = color;
        mat.SetFloat("_Glossiness", smoothness);
        EditorUtility.SetDirty(mat);
    }

    public static void BuildWindowsCareerReview()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/CareerReview/KambalaLegendsCareerReview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"CAREER_WINDOWS_BUILD_RESULT={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded) throw new System.Exception("Career Windows build failed.");
    }

    public static void BuildWindows()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/KambalaLegendsPrototype.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"WINDOWS_BUILD_RESULT={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded) throw new System.Exception("Prototype Windows build failed.");
    }

    public static void BuildWindowsGrassGroundPreview()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/GrassGroundPreview/KambalaLegendsGrassGroundPreview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"GRASS_GROUND_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Grass-ground Windows preview build failed.");
    }

    public static void BuildAndroidGrassGroundPreview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Android/GrassGroundPreview/KambalaLegendsGrassGroundPreview.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"GRASS_GROUND_ANDROID_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Grass-ground Android preview build failed.");
    }

    public static void BuildWindowsBuffaloCandidate()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/BuffaloCandidate/KambalaLegendsBuffaloCandidate.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"BUFFALO_CANDIDATE_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Buffalo candidate Windows build failed.");
    }

    public static void BuildWindowsBuffaloCandidateRuntimeCheck()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/BuffaloCandidateRuntimeCheck/KambalaLegendsBuffaloCandidateCheck.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"BUFFALO_CANDIDATE_RUNTIME_CHECK_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Buffalo candidate runtime check build failed.");
    }

    public static void BuildWindowsBuffaloCandidateResourceProbe()
    {
        CreatePrototypeMaterials();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/BuffaloCandidateResourceProbe/KambalaLegendsBuffaloResourceProbe.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"BUFFALO_RESOURCE_PROBE_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new System.Exception("Buffalo resource probe build failed.");
    }

    public static void BuildWindowsBuffaloLocomotionPreview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/BuffaloLocomotionPreview/KambalaLegendsBuffaloLocomotionPreview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"BUFFALO_LOCOMOTION_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Buffalo locomotion Windows preview build failed.");
    }

    public static void BuildWindowsGreenFieldReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/GreenFieldReview/KambalaLegendsGreenFieldReview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"GREEN_FIELD_REVIEW_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Green field review Windows build failed.");
    }

    public static void BuildWindowsCoconutPalmReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/CoconutPalmReview/KambalaLegendsCoconutPalmReview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"COCONUT_PALM_REVIEW_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Coconut palm review Windows build failed.");
    }

    public static void BuildWindowsCameraReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/CameraReview/KambalaLegendsCameraReview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"GAMEPLAY_CAMERA_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Gameplay camera review Windows build failed.");
    }

    public static void BuildWindowsRaceCompositionReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Windows/RaceCompositionReview/KambalaLegendsRaceCompositionReview.exe",
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.Development
        });
        Debug.Log($"RACE_COMPOSITION_WINDOWS_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Race composition review Windows build failed.");
    }

    public static void BuildAndroidRaceCompositionReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Android/RaceCompositionReview/KambalaLegendsRaceCompositionReview.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"RACE_COMPOSITION_ANDROID_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Race composition review Android build failed.");
    }

    public static void BuildAndroidCoconutPalmReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Android/CoconutPalmReview/KambalaLegendsCoconutPalmReview.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"COCONUT_PALM_REVIEW_ANDROID_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Coconut palm review Android build failed.");
    }

    public static void BuildAndroidBuffaloLocomotionPreview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Android/BuffaloLocomotionPreview/KambalaLegendsBuffaloLocomotionPreview.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"BUFFALO_LOCOMOTION_ANDROID_BUILD={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded)
            throw new Exception("Buffalo locomotion Android preview build failed.");
    }

    public static void BuildAndroidCareerReview()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/CareerReview/KambalaLegendsCareerReview.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"CAREER_ANDROID_BUILD_RESULT={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded) throw new System.Exception("Career Android build failed.");
    }

    public static void BuildAndroid()
    {
        CreatePrototypeMaterials();
        MudTrackPipeline.Generate();
        EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
        PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
        PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/PrototypeRace.unity" },
            locationPathName = "Builds/Android/KambalaLegendsPrototype.apk",
            target = BuildTarget.Android,
            options = BuildOptions.Development
        });
        Debug.Log($"ANDROID_BUILD_RESULT={report.summary.result}; errors={report.summary.totalErrors}; output={report.summary.outputPath}");
        if (report.summary.result != BuildResult.Succeeded) throw new System.Exception("Prototype Android build failed.");
    }
}
