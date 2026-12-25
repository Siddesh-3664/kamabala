using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Reproducibly imports and packages the CC0 buffalo rigging candidate.</summary>
public static class BuffaloCandidatePipeline
{
    const string Folder = "Assets/Art/Buffalo/DomesticCandidate";
    const string ModelPath = Folder + "/DomesticWaterBuffalo_CandidatePrototype.fbx";
    const string DiffusePath = Folder + "/buffalo_diffuse.png";
    const string NormalPath = Folder + "/buffalo_normal.png";
    const string OrmPath = Folder + "/buffalo_orm.png";
    const string MetallicPath = Folder + "/buffalo_metallic_smoothness.png";
    const string MaterialPath = Folder + "/BuffaloCandidate_PBR.mat";
    const string ControllerPath = Folder + "/BuffaloCandidate.controller";
    const string PrefabPath = "Assets/Resources/PrototypeBuffaloCandidate.prefab";

    public static void ImportValidateAndCreatePrefab()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        ConfigureTexture(DiffusePath, TextureImporterType.Default, true);
        ConfigureTexture(NormalPath, TextureImporterType.NormalMap, false);
        ConfigureTexture(OrmPath, TextureImporterType.Default, false, true);
        CreateMetallicSmoothnessMap();
        ConfigureTexture(MetallicPath, TextureImporterType.Default, false);

        var modelImporter = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (modelImporter == null) throw new System.Exception("Unity did not create a ModelImporter for the candidate FBX.");
        modelImporter.animationType = ModelImporterAnimationType.Generic;
        modelImporter.importAnimation = true;
        modelImporter.materialImportMode = ModelImporterMaterialImportMode.None;
        modelImporter.importCameras = false;
        modelImporter.importLights = false;
        modelImporter.globalScale = 1f;
        ModelImporterClipAnimation[] clips = modelImporter.defaultClipAnimations;
        if (clips == null || clips.Length < 8)
            throw new System.Exception("Expected the idle/walk/trot/run/sprint/transition bank in the exported FBX; Unity found " + (clips == null ? 0 : clips.Length));
        if (!BuffaloContactSchedule.Validate(out string scheduleError))
            throw new System.Exception("Hoof contact schedule validation failed: " + scheduleError);
        foreach (ModelImporterClipAnimation clip in clips)
        {
            clip.loopTime = !clip.name.Contains("Acceleration") && !clip.name.Contains("Deceleration");
            BuffaloContactSchedule.Marker[] markers = BuffaloContactSchedule.ForClip(clip.name);
            clip.events = markers.Select(marker => new AnimationEvent
            {
                // ModelImporterClipAnimation.events stores its time as a normalized clip phase.
                time = Mathf.Clamp01(marker.NormalizedTime),
                functionName = "OnHoofPlant",
                stringParameter = marker.HoofBone
            }).ToArray();
        }
        modelImporter.clipAnimations = clips;
        modelImporter.SaveAndReimport();

        var importedClips = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<AnimationClip>()
            .Where(c => !c.name.StartsWith("__preview__"))
            .ToArray();
        AnimationClip idle = importedClips.FirstOrDefault(c => c.name.Contains("Idle_Breathing"));
        AnimationClip walk = importedClips.FirstOrDefault(c => c.name.Contains("Walk_Contact"));
        AnimationClip trot = importedClips.FirstOrDefault(c => c.name.Contains("Trot_Cycle"));
        AnimationClip run = importedClips.FirstOrDefault(c => c.name.Contains("Run_Gallop"));
        AnimationClip sprint = importedClips.FirstOrDefault(c => c.name.Contains("Sprint_Gallop"));
        AnimationClip acceleration = importedClips.FirstOrDefault(c => c.name.Contains("Acceleration_Transition"));
        AnimationClip deceleration = importedClips.FirstOrDefault(c => c.name.Contains("Deceleration_Transition"));
        AnimationClip[] requiredClips = { idle, walk, trot, run, sprint, acceleration, deceleration };
        if (requiredClips.Any(c => c == null || c.length <= 0f))
            throw new System.Exception("Unity animation bank import failed. Clips found: " + string.Join(", ", importedClips.Select(c => c.name)));
        int importedContactEvents = 0;
        foreach (AnimationClip clip in importedClips.Where(c => BuffaloContactSchedule.ForClip(c.name).Length > 0))
        {
            BuffaloContactSchedule.Marker[] expected = BuffaloContactSchedule.ForClip(clip.name);
            AnimationEvent[] actual = clip.events;
            if (actual.Length != expected.Length)
                throw new System.Exception($"Hoof events failed to import for {clip.name}: expected={expected.Length}, actual={actual.Length}.");
            var matchedEvents = new bool[actual.Length];
            foreach (BuffaloContactSchedule.Marker marker in expected)
            {
                float expectedTime = marker.NormalizedTime * clip.length;
                int matched = -1;
                float bestError = float.MaxValue;
                for (int i = 0; i < actual.Length; i++)
                {
                    if (matchedEvents[i] || actual[i].functionName != "OnHoofPlant" || actual[i].stringParameter != marker.HoofBone) continue;
                    float error = Mathf.Abs(actual[i].time - expectedTime);
                    if (error < bestError) { bestError = error; matched = i; }
                }
                if (matched < 0 || bestError > .035f)
                    throw new System.Exception($"Invalid hoof event on {clip.name}: expectedHoof={marker.HoofBone}, expectedTime={expectedTime:F3}, nearestImportedError={bestError:F3}.");
                matchedEvents[matched] = true;
            }
            importedContactEvents += actual.Length;
        }
        float[] expectedSeconds = { 1.0f, .667f, .5f, .375f, .75f, .625f };
        AnimationClip[] locomotionClips = { walk, trot, run, sprint, acceleration, deceleration };
        for (int i = 0; i < locomotionClips.Length; i++)
            if (Mathf.Abs(locomotionClips[i].length - expectedSeconds[i]) > .08f)
                throw new System.Exception($"Unexpected locomotion clip length for {locomotionClips[i].name}: {locomotionClips[i].length:F3}s; expected about {expectedSeconds[i]:F3}s.");

        Material material = CreateBuffaloMaterial();
        AnimatorController controller = CreateAnimatorController(idle, walk, trot, run, sprint, acceleration, deceleration);
        GameObject model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (model == null) throw new System.Exception("Unity imported no FBX GameObject.");

        var root = new GameObject("Prototype Asian Water Buffalo • CC0 candidate");
        GameObject instance = Object.Instantiate(model, root.transform, false);
        instance.name = "Water buffalo rig candidate";
        instance.transform.localRotation = Quaternion.Euler(0f, 90f, 0f);
        Animator animator = instance.GetComponent<Animator>();
        if (animator == null) animator = instance.AddComponent<Animator>();
        animator.runtimeAnimatorController = controller;
        animator.applyRootMotion = false;
        foreach (Renderer renderer in instance.GetComponentsInChildren<Renderer>(true))
            renderer.sharedMaterial = material;
        animator.Rebind();
        animator.Play("Base Layer.Locomotion", 0, 0f);
        animator.Update(0f);

        Bounds rawBounds = CalculateBounds(instance.GetComponentsInChildren<Renderer>(true));
        float fitScale = 1.63f / rawBounds.size.y;
        instance.transform.localScale = Vector3.one * fitScale;
        instance.transform.localPosition = new Vector3(0f, -rawBounds.min.y * fitScale, 0f);
        Bounds bounds = CalculateBounds(instance.GetComponentsInChildren<Renderer>(true));
        int vertices = instance.GetComponentsInChildren<SkinnedMeshRenderer>(true).Sum(r => r.sharedMesh != null ? r.sharedMesh.vertexCount : 0);
        int triangles = instance.GetComponentsInChildren<SkinnedMeshRenderer>(true).Sum(r => r.sharedMesh != null ? r.sharedMesh.triangles.Length / 3 : 0);
        // FBX duplicates some vertices at material/normal seams; validate the
        // authored triangle budget and allow Unity's expected seam expansion.
        if (vertices < 8000 || vertices > 20000 || triangles < 15000 || triangles > 25000)
            throw new System.Exception($"Unexpected imported mesh budget: {vertices} vertices, {triangles} triangles.");
        // Skinned bounds include animated bone extents and are larger than the
        // undeformed Blender mesh AABB. Check sane scale/orientation, then keep
        // the measured values in evidence for visual review.
        if (bounds.size.x < .8f || bounds.size.x > 2.0f || bounds.size.y < 1.0f || bounds.size.y > 2.7f ||
            bounds.size.z < 1.3f || bounds.size.z > 2.7f || bounds.size.z <= bounds.size.x)
            throw new System.Exception($"Unexpected Unity-converted animal scale/orientation {bounds.size}; expected a roughly meter-scale animal facing +Z.");

        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
        WriteEvidence(importedClips, vertices, triangles, bounds, importedContactEvents);
        Debug.Log($"BUFFALO_CONTACT_SCHEDULE=PASS; importedEvents={importedContactEvents}; markers=all_four_hooves; transitions=acceleration+deceleration");
        Debug.Log($"BUFFALO_IMPORT_PASS vertices={vertices} triangles={triangles} clips={string.Join(";", importedClips.Select(c => c.name))} fittedBounds={bounds.size} prefab={PrefabPath}");
    }

    static void ConfigureTexture(string path, TextureImporterType type, bool srgb, bool readable = false)
    {
        var importer = AssetImporter.GetAtPath(path) as TextureImporter;
        if (importer == null) throw new System.Exception("Missing texture importer: " + path);
        importer.textureType = type;
        importer.sRGBTexture = srgb;
        importer.maxTextureSize = 2048;
        importer.textureCompression = TextureImporterCompression.Compressed;
        importer.isReadable = readable;
        importer.mipmapEnabled = true;
        importer.SaveAndReimport();
    }

    static void CreateMetallicSmoothnessMap()
    {
        Texture2D orm = AssetDatabase.LoadAssetAtPath<Texture2D>(OrmPath);
        if (orm == null || !orm.isReadable) throw new System.Exception("ORM source map is not CPU-readable.");
        Color32[] source = orm.GetPixels32();
        var packed = new Color32[source.Length];
        for (int i = 0; i < source.Length; i++)
            packed[i] = new Color32(source[i].b, 0, 0, (byte)(255 - source[i].g));
        var output = new Texture2D(orm.width, orm.height, TextureFormat.RGBA32, true, true);
        output.SetPixels32(packed);
        output.Apply(false, false);
        File.WriteAllBytes(MetallicPath, output.EncodeToPNG());
        Object.DestroyImmediate(output);
        AssetDatabase.ImportAsset(MetallicPath, ImportAssetOptions.ForceSynchronousImport);
    }

    static Material CreateBuffaloMaterial()
    {
        Shader shader = Shader.Find("Standard");
        if (shader == null) throw new System.Exception("Standard shader missing from project.");
        Material material = AssetDatabase.LoadAssetAtPath<Material>(MaterialPath);
        if (material == null)
        {
            material = new Material(shader);
            AssetDatabase.CreateAsset(material, MaterialPath);
        }
        material.shader = shader;
        material.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(DiffusePath);
        material.color = new Color(.58f, .56f, .52f, 1f); // darken the unusually pale source presentation while preserving map detail
        material.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(NormalPath));
        material.SetFloat("_BumpScale", .8f);
        material.EnableKeyword("_NORMALMAP");
        material.SetTexture("_MetallicGlossMap", AssetDatabase.LoadAssetAtPath<Texture2D>(MetallicPath));
        material.SetFloat("_Metallic", 1f);
        material.SetFloat("_GlossMapScale", .85f);
        material.SetFloat("_Glossiness", .35f);
        material.EnableKeyword("_METALLICGLOSSMAP");
        EditorUtility.SetDirty(material);
        return material;
    }

    public static AnimatorController CreateAnimatorController(AnimationClip idle, AnimationClip walk, AnimationClip trot,
        AnimationClip run, AnimationClip sprint, AnimationClip acceleration, AnimationClip deceleration,
        string controllerPath = ControllerPath)
    {
        AnimatorController controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(controllerPath);
        if (controller != null) AssetDatabase.DeleteAsset(controllerPath);
        controller = AnimatorController.CreateAnimatorControllerAtPath(controllerPath);
        controller.AddParameter("Speed", AnimatorControllerParameterType.Float);
        controller.AddParameter("Accelerate", AnimatorControllerParameterType.Trigger);
        controller.AddParameter("Decelerate", AnimatorControllerParameterType.Trigger);
        AnimatorStateMachine stateMachine = controller.layers[0].stateMachine;
        var tree = new BlendTree
        {
            name = "Buffalo Locomotion by Pace",
            blendType = BlendTreeType.Simple1D,
            blendParameter = "Speed",
            useAutomaticThresholds = false,
            minThreshold = 0f,
            maxThreshold = 1f
        };
        AssetDatabase.AddObjectToAsset(tree, controller);
        tree.AddChild(idle, 0f);
        tree.AddChild(walk, .20f);
        tree.AddChild(trot, .42f);
        tree.AddChild(run, .70f);
        tree.AddChild(sprint, 1f);
        var locomotion = stateMachine.AddState("Locomotion");
        locomotion.motion = tree;
        stateMachine.defaultState = locomotion;
        AnimatorState accel = stateMachine.AddState("Acceleration", new Vector3(440f, -80f));
        accel.motion = acceleration;
        AnimatorState decel = stateMachine.AddState("Deceleration", new Vector3(440f, 100f));
        decel.motion = deceleration;
        AddTriggerTransition(locomotion, accel, "Accelerate", .08f);
        AddTriggerTransition(locomotion, decel, "Decelerate", .08f);
        AddReturnTransition(accel, locomotion);
        AddReturnTransition(decel, locomotion);
        EditorUtility.SetDirty(tree);
        EditorUtility.SetDirty(controller);
        return controller;
    }

    static void AddTriggerTransition(AnimatorState from, AnimatorState to, string trigger, float duration)
    {
        AnimatorStateTransition transition = from.AddTransition(to);
        transition.hasExitTime = false;
        transition.duration = duration;
        transition.AddCondition(AnimatorConditionMode.If, 0f, trigger);
    }

    static void AddReturnTransition(AnimatorState from, AnimatorState to)
    {
        AnimatorStateTransition transition = from.AddTransition(to);
        transition.hasExitTime = true;
        transition.exitTime = .96f;
        transition.duration = .08f;
    }

    static Bounds CalculateBounds(Renderer[] renderers)
    {
        if (renderers.Length == 0) throw new System.Exception("Imported buffalo has no renderers.");
        Bounds bounds = renderers[0].bounds;
        for (int i = 1; i < renderers.Length; i++) bounds.Encapsulate(renderers[i].bounds);
        return bounds;
    }

    static void WriteEvidence(AnimationClip[] clips, int vertices, int triangles, Bounds bounds, int importedContactEvents)
    {
        string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        string path = Path.Combine(project, "..", "evidence", "S03", "S03-T11", "locomotion-bank", "unity", "unity-import-validation.txt");
        var report = new StringBuilder();
        report.AppendLine("status=Unity import and candidate prefab validation passed; visual/animation production gate remains open");
        report.AppendLine($"unity={Application.unityVersion}");
        report.AppendLine($"vertices={vertices}");
        report.AppendLine($"triangles={triangles}");
        report.AppendLine($"boundsUnityAfter90YRotationAnd1.63mHeightFit={bounds.size};center={bounds.center}");
        report.AppendLine("rootFit=uniformly scaled candidate to 1.63m skinned bounds and lifted lowest rendered hoof to course y=0");
        report.AppendLine("animationClips=" + string.Join(";", clips.Select(c => c.name + ":" + c.length.ToString("F3") + "s")));
        report.AppendLine("controller=Simple1D Speed BlendTree: idle 0; walk .20; trot .42; run .70; sprint 1; Accelerate/Decelerate one-shot trigger states");
        report.AppendLine($"hoofPlantEvents=imported and parameter-validated; total={importedContactEvents}; steadyGaits=4 markers per hoof cycle; acceleration/deceleration=cycle-phase markers");
        report.AppendLine("hoofContactQuality=not proven; animation events schedule visual splash timing but do not establish planted stance or eliminate foot skating");
        report.AppendLine("prefab=" + PrefabPath);
        report.AppendLine("textureWorkflow=diffuse sRGB; normal map imported as NormalMap; glTF ORM blue->metallic red, inverse green->smoothness alpha");
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        File.WriteAllText(path, report.ToString());
    }

    public static void RenderCandidatePreview()
    {
        GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        if (prefab == null) throw new System.Exception("Candidate prefab is missing; run ImportValidateAndCreatePrefab first.");
        Scene previewScene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        GameObject animal = Object.Instantiate(prefab);
        SceneManager.MoveGameObjectToScene(animal, previewScene);
        string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        Bounds previewBounds = CalculateBounds(animal.GetComponentsInChildren<Renderer>(true));
        Animator previewAnimator = animal.GetComponentInChildren<Animator>();
        if (previewAnimator == null) throw new System.Exception("Candidate preview prefab has no Animator.");
        string evidenceDir = Path.Combine(project, "..", "evidence", "S03", "S03-T11", "locomotion-bank", "unity");
        Directory.CreateDirectory(evidenceDir);
        const int layer = 0;
        int locomotionHash = Animator.StringToHash("Base Layer.Locomotion");
        previewAnimator.Play(locomotionHash, layer, 0f);
        previewAnimator.SetFloat("Speed", 0f);
        previewAnimator.Update(.1f);
        SkinnedMeshRenderer skinned = animal.GetComponentInChildren<SkinnedMeshRenderer>();
        var baked = new Mesh();
        skinned.BakeMesh(baked);
        Vector3[] idleVertices = baked.vertices;
        Transform[] poseBones = animal.GetComponentsInChildren<Transform>(true);
        Quaternion[] idleBoneRotations = poseBones.Select(t => t.localRotation).ToArray();
        var results = new System.Collections.Generic.List<string>();
        var gaitSpeeds = new[] { .20f, .42f, .70f, 1.0f };
        var gaitNames = new[] { "walk", "trot", "run", "sprint" };
        float maximumDelta = 0f;
        for (int gait = 0; gait < gaitSpeeds.Length; gait++)
        {
            previewAnimator.Play(locomotionHash, layer, 0f);
            previewAnimator.SetFloat("Speed", gaitSpeeds[gait]);
            previewAnimator.Update(0f);
            previewAnimator.Update(.18f);
            AnimatorStateInfo state = previewAnimator.GetCurrentAnimatorStateInfo(layer);
            if (!state.IsName("Base Layer.Locomotion") || previewAnimator.IsInTransition(layer))
                throw new System.Exception("Locomotion blend tree failed to remain in its expected state for " + gaitNames[gait]);
            skinned.BakeMesh(baked);
            float maxDelta = MaxVertexDelta(idleVertices, baked.vertices);
            float boneDelta = MaxBoneRotationDelta(poseBones, idleBoneRotations);
            if (maxDelta < .002f)
                throw new System.Exception($"Unity {gaitNames[gait]} blend did not deform the skinned mesh ({maxDelta:F6}m); state={state.fullPathHash}, normalized={state.normalizedTime:F3}, boneDelta={boneDelta:F3}deg.");
            maximumDelta = Mathf.Max(maximumDelta, maxDelta);
            results.Add($"{gaitNames[gait]}:speed={gaitSpeeds[gait]:F2};maxBakedVertexDelta={maxDelta:F5}m;maxBoneDelta={boneDelta:F2}deg");
        }

        previewAnimator.Play(locomotionHash, layer, 0f);
        previewAnimator.SetFloat("Speed", .45f);
        previewAnimator.Update(0f);
        previewAnimator.SetTrigger("Accelerate");
        string accelState = WaitForState(previewAnimator, layer, "Base Layer.Acceleration", .5f);
        if (accelState == null)
            throw new System.Exception("Accelerate trigger did not enter the acceleration clip. " + DescribeAnimator(previewAnimator, layer));
        skinned.BakeMesh(baked);
        if (WaitForState(previewAnimator, layer, "Base Layer.Locomotion", 1.5f) == null)
            throw new System.Exception("Acceleration clip did not return to locomotion after its one-shot.");

        previewAnimator.ResetTrigger("Decelerate");
        previewAnimator.Play(locomotionHash, layer, 0f);
        previewAnimator.Update(0f);
        previewAnimator.SetFloat("Speed", .8f);
        previewAnimator.Update(.04f);
        previewAnimator.SetTrigger("Decelerate");
        string decelState = WaitForState(previewAnimator, layer, "Base Layer.Deceleration", .5f);
        if (decelState == null)
            throw new System.Exception("Decelerate trigger did not enter the deceleration clip. " + DescribeAnimator(previewAnimator, layer));
        skinned.BakeMesh(baked);
        if (WaitForState(previewAnimator, layer, "Base Layer.Locomotion", 1.5f) == null)
            throw new System.Exception("Deceleration clip did not return to locomotion after its one-shot.");
        File.WriteAllLines(Path.Combine(evidenceDir, "unity-locomotion-validation.txt"), new[]
        {
            "status=PASS; Unity FBX import, controller transitions, and baked skinned-mesh pose deltas verified",
            "renderedScreenshots=not validated; no Unity pose images are included",
            "state=Locomotion BlendTree thresholds idle=0, walk=.20, trot=.42, run=.70, sprint=1",
            "transitions=Acceleration trigger -> one-shot -> Locomotion; Deceleration trigger -> one-shot -> Locomotion",
            "gaits=" + string.Join(";", results),
            $"maxBakedVertexDeltaAcrossGaits={maximumDelta:F5}m",
            "hoofContact=not proven; Blender weighted lower-envelope probe is diagnostic only",
            "evidence=" + evidenceDir
        });
        Debug.Log($"BUFFALO_LOCOMOTION_ANIMATOR_PASS renderers={animal.GetComponentsInChildren<Renderer>(true).Length} bounds={previewBounds.size}; {string.Join(";", results)}; transitions=Acceleration/Deceleration->Locomotion; renderedScreenshots=NOT_VALIDATED; hoofContact=NOT_PROVEN");
        Object.DestroyImmediate(baked);
        Object.DestroyImmediate(animal);
        EditorSceneManager.CloseScene(previewScene, true);
    }

    public static void BuildAndReviewLocomotionBank()
    {
        ImportValidateAndCreatePrefab();
        RenderCandidatePreview();
    }

    static float MaxVertexDelta(Vector3[] baseline, Vector3[] current)
    {
        float max = 0f;
        for (int i = 0; i < Mathf.Min(baseline.Length, current.Length); i++)
            max = Mathf.Max(max, Vector3.Distance(baseline[i], current[i]));
        return max;
    }

    static float MaxBoneRotationDelta(Transform[] bones, Quaternion[] baseline)
    {
        float max = 0f;
        for (int i = 0; i < Mathf.Min(bones.Length, baseline.Length); i++)
            max = Mathf.Max(max, Quaternion.Angle(baseline[i], bones[i].localRotation));
        return max;
    }

    static string WaitForState(Animator animator, int layer, string fullName, float timeout)
    {
        int target = Animator.StringToHash(fullName);
        for (float elapsed = 0f; elapsed < timeout; elapsed += .02f)
        {
            animator.Update(.02f);
            AnimatorStateInfo current = animator.GetCurrentAnimatorStateInfo(layer);
            if (current.fullPathHash == target) return fullName;
            if (animator.IsInTransition(layer) && animator.GetNextAnimatorStateInfo(layer).fullPathHash == target) return fullName;
        }
        return null;
    }

    static string DescribeAnimator(Animator animator, int layer)
    {
        AnimatorStateInfo current = animator.GetCurrentAnimatorStateInfo(layer);
        string next = animator.IsInTransition(layer) ? animator.GetNextAnimatorStateInfo(layer).fullPathHash.ToString() : "none";
        return $"currentHash={current.fullPathHash};currentTime={current.normalizedTime:F3};transition={animator.IsInTransition(layer)};nextHash={next}";
    }

    static float SampleBoneRotation(GameObject root, string boneName)
    {
        Transform bone = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == boneName);
        if (bone == null) return -1f;
        return bone.localRotation.eulerAngles.z;
    }
}
