using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Deterministic, zero-budget PBR mud maps for the prototype course.</summary>
public static class MudTrackPipeline
{
    [MenuItem("Kambala/Build and Render Wet Mud Review")]
    public static void GenerateAndRenderWetCourseReview()
    {
        Generate();
        RenderRaceCoursePreview();
    }

    [MenuItem("Kambala/Generate Mud Course Textures")]
    public static void Generate()
    {
        const int size = 512;
        Directory.CreateDirectory("Assets/Art/Environment");
        var color = new Texture2D(size, size, TextureFormat.RGBA32, true, false) { name = "Kambala_Mud_BaseColor" };
        var normal = new Texture2D(size, size, TextureFormat.RGBA32, true, true) { name = "Kambala_Mud_Normal" };
        var packed = new Texture2D(size, size, TextureFormat.RGBA32, true, true) { name = "Kambala_Mud_MetallicSmoothness" };
        var colors = new Color[size * size];
        var normals = new Color[colors.Length];
        var maps = new Color[colors.Length];
        for (int y = 0; y < size; y++)
        for (int x = 0; x < size; x++)
        {
            float u = x / (float)size, v = y / (float)size;
            float broad = Noise(u * 8f, v * 8f, 0.37f, 8);
            float mid = Noise(u * 30f, v * 30f, 2.13f, 30);
            float fine = Noise(u * 140f, v * 140f, 4.71f, 140);
            float grain = Mathf.Clamp01(.50f * broad + .34f * mid + .16f * fine);
            float wet = Mathf.SmoothStep(.12f, .72f, Noise(u * 11f + 9f, v * 11f - 3f, 7.1f, 11));
            float value = Mathf.Clamp(.68f + .44f * (grain - .5f) - .19f * wet, .24f, 1f);
            Color soil = new Color(.30f, .185f, .105f) * value;
            soil = Color.Lerp(soil, new Color(.095f, .075f, .055f), wet * .52f);
            colors[y * size + x] = new Color(soil.r, soil.g, soil.b, 1f);
            float nx = (Noise((x + 1f) / size * 42f, v * 42f, 8f, 42) - Noise((x - 1f) / size * 42f, v * 42f, 8f, 42)) * 1.8f;
            float ny = (Noise(u * 42f, (y + 1f) / size * 42f, 8f, 42) - Noise(u * 42f, (y - 1f) / size * 42f, 8f, 42)) * 1.8f;
            Vector3 n = new Vector3(-nx * .6f, -ny * .6f, 1f).normalized;
            normals[y * size + x] = new Color(n.x * .5f + .5f, n.y * .5f + .5f, n.z * .5f + .5f, 1f);
            maps[y * size + x] = new Color(0f, 0f, 0f, Mathf.Lerp(.12f, .48f, wet));
        }
        color.SetPixels(colors); color.Apply(true, false);
        normal.SetPixels(normals); normal.Apply(true, false);
        packed.SetPixels(maps); packed.Apply(true, false);
        File.WriteAllBytes("Assets/Art/Environment/Kambala_Mud_BaseColor.png", color.EncodeToPNG());
        File.WriteAllBytes("Assets/Art/Environment/Kambala_Mud_Normal.png", normal.EncodeToPNG());
        File.WriteAllBytes("Assets/Art/Environment/Kambala_Mud_MetallicSmoothness.png", packed.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(color); UnityEngine.Object.DestroyImmediate(normal); UnityEngine.Object.DestroyImmediate(packed);
        AssetDatabase.Refresh();
        Configure("Assets/Art/Environment/Kambala_Mud_BaseColor.png", false, true);
        Configure("Assets/Art/Environment/Kambala_Mud_Normal.png", true, false);
        Configure("Assets/Art/Environment/Kambala_Mud_MetallicSmoothness.png", false, false);
        var shader = Shader.Find("Kambala/Wet Mud Mobile");
        if (shader == null) throw new InvalidOperationException("Kambala/Wet Mud Mobile shader failed to import; refusing to generate a flat fallback course.");
        var material = new Material(shader) { name = "Kambala_Mud_PBR" };
        material.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environment/Kambala_Mud_BaseColor.png"));
        material.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environment/Kambala_Mud_Normal.png"));
        material.SetFloat("_BumpScale", .24f);
        material.SetTexture("_MetallicGlossMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environment/Kambala_Mud_MetallicSmoothness.png"));
        material.SetFloat("_Metallic", 0f); material.SetFloat("_GlossMapScale", 1f); material.SetFloat("_Glossiness", .34f);
        material.SetFloat("_PuddleGloss", .76f);
        material.SetFloat("_PuddleCoverage", .53f);
        material.SetFloat("_WorldScale", .14f);
        material.SetFloat("_RippleSpeed", .035f);
        material.mainTextureScale = Vector2.one;
        const string materialPath = "Assets/Resources/PrototypeMaterials/MudCourse.mat";
        if (AssetDatabase.LoadAssetAtPath<Material>(materialPath) != null) AssetDatabase.DeleteAsset(materialPath);
        AssetDatabase.CreateAsset(material, materialPath);
        AssetDatabase.SaveAssets();
        Debug.Log("MUD_TRACK_GENERATION=PASS; size=512; maps=baseColor,normal,metallicSmoothness; shader=Kambala/Wet Mud Mobile; procedural=world-space puddle breakup+slow normal ripple; seed=deterministic; material=Assets/Resources/PrototypeMaterials/MudCourse.mat");
    }

    static void Configure(string path, bool isNormal, bool mipmaps)
    {
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureType = isNormal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        importer.sRGBTexture = !isNormal && path.EndsWith("BaseColor.png", StringComparison.Ordinal);
        importer.mipmapEnabled = mipmaps;
        importer.maxTextureSize = 512;
        importer.textureCompression = TextureImporterCompression.Compressed;
        importer.SaveAndReimport();
    }

    static float Noise(float x, float y, float seed, int period)
    {
        int ix = Mathf.FloorToInt(x), iy = Mathf.FloorToInt(y);
        float fx = Mathf.SmoothStep(0f, 1f, x - ix), fy = Mathf.SmoothStep(0f, 1f, y - iy);
        int x0 = (ix % period + period) % period, y0 = (iy % period + period) % period;
        int x1 = (x0 + 1) % period, y1 = (y0 + 1) % period;
        float a = Hash(x0, y0, seed), b = Hash(x1, y0, seed), c = Hash(x0, y1, seed), d = Hash(x1, y1, seed);
        return Mathf.Lerp(Mathf.Lerp(a, b, fx), Mathf.Lerp(c, d, fx), fy);
    }
    static float Hash(int x, int y, float seed)
    {
        float n = Mathf.Sin(x * 127.1f + y * 311.7f + seed * 74.7f) * 43758.5453f;
        return n - Mathf.Floor(n);
    }

    [MenuItem("Kambala/Render Race Course Preview")]
    public static void RenderRaceCoursePreview()
    {
        PrototypeSetup.CreatePrototypeMaterials();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var raceRoot = new GameObject("Race preview assembly");
        var race = raceRoot.AddComponent<PrototypeRace>();
        typeof(PrototypeRace).GetMethod("BuildTrack", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).Invoke(race, null);
        var buildPair = typeof(PrototypeRace).GetMethod("BuildPair", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
        var pair = (Transform)buildPair.Invoke(race, new object[] { "Player pair • preview", -2.1f });
        pair.position = new Vector3(-2.1f, 0f, 7f);
        var splashEmitters = pair.GetComponentsInChildren<BuffaloHoofSplashEmitter>(true);
        if (splashEmitters.Length != 2) throw new System.Exception($"Expected two buffalo splash pools in preview pair; found {splashEmitters.Length}.");
        string[] hoofBones = { "hind_L_hoof", "hind_R_hoof", "front_L_hoof", "front_R_hoof" };
        var cameraObject = new GameObject("Race course review camera");
        Camera camera = cameraObject.AddComponent<Camera>();
        camera.fieldOfView = 55f; camera.nearClipPlane = .05f; camera.farClipPlane = 220f;
        camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.49f, .60f, .67f);
        camera.transform.position = new Vector3(-2.3f, 4.2f, -3.2f);
        camera.transform.LookAt(new Vector3(-1.2f, .75f, 10f));
        var lightObject = new GameObject("Course preview sunlight");
        Light key = lightObject.AddComponent<Light>(); key.type = LightType.Directional; key.intensity = 1.2f;
        key.transform.rotation = Quaternion.Euler(43f, -27f, 0f);
        RenderSettings.ambientLight = new Color(.52f, .54f, .56f);
        string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        string output = Path.GetFullPath(Path.Combine(project, "..", "evidence", "S06", "S06-T05", "wet-mud-course-preview.png"));
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        var target = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32);
        target.Create();
        camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
        var image = new Texture2D(1280, 720, TextureFormat.RGBA32, false);
        image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); image.Apply();
        Color32[] pixels = image.GetPixels32();
        int varied = 0;
        for (int i = 1; i < pixels.Length; i += 97)
            if (Mathf.Abs(pixels[i].r - pixels[0].r) + Mathf.Abs(pixels[i].g - pixels[0].g) + Mathf.Abs(pixels[i].b - pixels[0].b) > 12) varied++;
        if (varied < 150) throw new System.Exception($"Race course preview failed visual-content check; variedPixels={varied}.");
        File.WriteAllBytes(output, image.EncodeToPNG());

        int pooledParticleCount = 0;
        foreach (BuffaloHoofSplashEmitter emitter in splashEmitters)
        {
            emitter.InitializeForReview();
            foreach (string hoof in hoofBones) emitter.OnHoofPlant(hoof);
            foreach (ParticleSystem particles in emitter.GetComponentsInChildren<ParticleSystem>(true))
                particles.Simulate(.08f, true, false, false);
            emitter.AdvanceReviewEffects(.08f);
            if (emitter.ActiveRippleCount != hoofBones.Length)
                throw new System.Exception($"Hoof ripple pool failed: active={emitter.ActiveRippleCount}, expected={hoofBones.Length}.");
            pooledParticleCount += emitter.CurrentParticleCount;
        }
        if (pooledParticleCount < splashEmitters.Length * hoofBones.Length * 10)
            throw new System.Exception($"Pooled splash preview emitted too few 3D droplets; particles={pooledParticleCount}.");
        camera.transform.position = new Vector3(-1.7f, 1.65f, 3.8f);
        camera.transform.LookAt(new Vector3(-2.1f, .48f, 7f));
        camera.Render();
        RenderTexture.active = target;
        image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
        image.Apply();
        string splashOutput = Path.Combine(Path.GetDirectoryName(output), "wet-mud-splash-preview.png");
        File.WriteAllBytes(splashOutput, image.EncodeToPNG());
        RenderTexture.active = null; camera.targetTexture = null;
        UnityEngine.Object.DestroyImmediate(image); UnityEngine.Object.DestroyImmediate(target);
        EditorSceneManager.CloseScene(scene, true);
        Debug.Log("BUFFALO_HOOF_SPLASH_PREVIEW=PASS; pools=" + splashEmitters.Length + "; manuallyTriggeredImpacts=" + (splashEmitters.Length * hoofBones.Length) + "; pooledParticles=" + pooledParticleCount + "; pooledRipples=" + (splashEmitters.Length * hoofBones.Length) + "; output=" + splashOutput + "; proceduralMesh=3D-droplets+annulus");
        Debug.Log("RACE_COURSE_HAGGA_PREVIEW=PASS; output=" + output + "; assembledPair=PrototypeHaggaRunnerPairCandidate");
    }
}
