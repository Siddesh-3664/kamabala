using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Builds, previews, and checks a licensed-asset Hagga equipment pair prefab.</summary>
public static class HaggaPairPipeline
{
    const string PairPrefabPath = "Assets/Resources/PrototypeHaggaPairCandidate.prefab";
    const string BuffaloPrefabPath = "Assets/Resources/PrototypeBuffaloCandidate.prefab";
    const string JockeyPrefabPath = "Assets/Resources/PrototypeJockeyCandidate.prefab";
    const string RopeMaterialPath = "Assets/Resources/PrototypeMaterials/HaggaRope.mat";
    const string PairTieMeshPath = "Assets/Art/Equipment/HaggaPrototype/Hagga_PairTie.asset";
    const string JockeyLeadMeshPath = "Assets/Art/Equipment/HaggaPrototype/Hagga_JockeyLead.asset";
    const string RunnerPairPrefabPath = "Assets/Resources/PrototypeHaggaRunnerPairCandidate.prefab";
    const string RunnerJockeyPrefabPath = "Assets/Resources/PrototypeHaggaJockeyRunCandidate.prefab";
    const string RunnerPairTieMeshPath = "Assets/Art/Equipment/HaggaRunnerPrototype/Hagga_RunnerPairTie.asset";
    const string RunnerJockeyLeadMeshPath = "Assets/Art/Equipment/HaggaRunnerPrototype/Hagga_RunnerJockeyLead.asset";

    [MenuItem("Kambala/Build Hagga Pair Candidate")]
    public static void BuildAndPreview()
    {
        BuildAndPreview(false);
    }

    [MenuItem("Kambala/Build Hagga Runner Pair Candidate")]
    public static void BuildRunnerAndPreview()
    {
        BuildAndPreview(true);
        ValidateRunnerResource();
    }

    [MenuItem("Kambala/Build anatomical jockey pair candidate")]
    public static void BuildAnatomicalAndPreview()
    {
        BuildAndPreview(true, true);
    }

    public static void BuildRefinedAndPreview()
    {
        BuildAndPreview(true, true, true);
        ValidateRefinedResource();
    }

    public static void BuildAnalyticAndPreview()
    {
        BuildAndPreview(true, true, true, true);
        ValidateAnalyticResource();
    }

    public static void ValidateAnalyticResource()
    {
        var prefab = Resources.Load<GameObject>("AnalyticHaggaPairCandidate");
        if (!prefab || prefab.GetComponentsInChildren<Animator>(true).Length != 3)
            throw new System.Exception("Analytic pair or its animators are missing.");
        var eyes = prefab.GetComponentsInChildren<Transform>(true)
            .Where(t => t.name == "Buffalo eye details").ToArray();
        if (eyes.Length != 2 || eyes.Any(t => !t.parent || t.parent.name != "head"))
            throw new System.Exception("Analytic pair eye attachments are missing.");
        var skins = prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        if (skins.Length < 3 || !prefab.GetComponent<PrototypePairMotion>() ||
            !prefab.GetComponent<HaggaPairEquipment>() || !prefab.GetComponent<BuffaloHoofContactIK>())
            throw new System.Exception("Analytic pair is missing skin, motion or equipment.");
        var instance = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
        var grip = instance.GetComponent<JockeyGripIK>();
        if (!grip || !grip.Resolve()) throw new System.Exception("Jockey grip IK is missing.");
        var jockey = instance.GetComponent<PrototypePairMotion>().jockeyAnimator;
        var motion = instance.GetComponent<PrototypePairMotion>();
        if (!motion.synchronizeJockey || !motion.matchTravelSpeed)
            throw new System.Exception("Jockey phase or buffalo travel synchronization is disabled.");
        motion.buffaloAnimators[0].Play("Base Layer.Locomotion", 0, .37f);
        motion.buffaloAnimators[0].Update(0f);
        motion.SynchronizeJockey();
        float jockeyPhase = Mathf.Repeat(jockey.GetCurrentAnimatorStateInfo(0).normalizedTime, 1f);
        if (Mathf.Abs(Mathf.DeltaAngle(jockeyPhase * 360f, .49f * 360f)) > 3f)
            throw new System.Exception($"Jockey phase failed to synchronize: {jockeyPhase:F3}.");
        Debug.Log($"JOCKEY_PHASE_SYNC=PASS; buffaloPhase=0.370; jockeyPhase={jockeyPhase:F3}");
        jockey.Rebind(); jockey.Update(.12f);
        float before = grip.HandSpan;
        grip.ApplyGrip();
        float after = grip.HandSpan;
        if (after < 0 || after > before + .001f)
            throw new System.Exception($"Jockey grip failed to converge: {before:F3} -> {after:F3}.");
        Debug.Log($"JOCKEY_GRIP_IK=PASS; handSpanBefore={before:F3}; handSpanAfter={after:F3}");
        Object.DestroyImmediate(instance);
        ValidateRuntimeInstance(prefab, "Assets/Art/Equipment/HaggaAnalyticGait/Hagga_JockeyLead.asset");
        Debug.Log("ANALYTIC_HAGGA_RESOURCE=PASS; animators=3; headAttachments=2; equipment=PASS");
    }

    public static void ValidateRefinedResource()
    {
        var prefab = Resources.Load<GameObject>("RefinedHaggaPairCandidate");
        if (!prefab || prefab.GetComponentsInChildren<Animator>(true).Length != 3)
            throw new System.Exception("Refined pair or its three animators are missing.");
        var eyes = prefab.GetComponentsInChildren<Transform>(true)
            .Where(t => t.name == "Buffalo eye details").ToArray();
        if (eyes.Length != 2 || eyes.Any(t => !t.parent || t.parent.name != "head"))
            throw new System.Exception("Refined buffalo eyes must follow both head bones.");
        var equipment = prefab.GetComponent<HaggaPairEquipment>();
        if (!equipment || !prefab.GetComponent<PrototypePairMotion>())
            throw new System.Exception("Refined pair has no equipment or motion driver.");
        ValidateRuntimeInstance(prefab, "Assets/Art/Equipment/HaggaRefined/Hagga_JockeyLead.asset");
        Debug.Log("REFINED_HAGGA_RESOURCE=PASS; animators=3; headAttachments=2; equipment=PASS");
    }

    static void BuildAndPreview(bool runner, bool anatomical = false, bool refined = false, bool analytic = false)
    {
        string pairPrefabPath = refined ? "Assets/Resources/RefinedHaggaPairCandidate.prefab" : anatomical ? "Assets/Resources/AnatomicalHaggaPairCandidate.prefab" : runner ? RunnerPairPrefabPath : PairPrefabPath;
        string jockeyPrefabPath = anatomical ? "Assets/Art/Jockey/Anatomical/JockeyAnatomical.prefab" : runner ? RunnerJockeyPrefabPath : JockeyPrefabPath;
        string pairTieMeshPath = refined ? "Assets/Art/Equipment/HaggaRefined/Hagga_PairTie.asset" : anatomical ? "Assets/Art/Equipment/HaggaAnatomical/Hagga_PairTie.asset" : runner ? RunnerPairTieMeshPath : PairTieMeshPath;
        string jockeyLeadMeshPath = refined ? "Assets/Art/Equipment/HaggaRefined/Hagga_JockeyLead.asset" : anatomical ? "Assets/Art/Equipment/HaggaAnatomical/Hagga_JockeyLead.asset" : runner ? RunnerJockeyLeadMeshPath : JockeyLeadMeshPath;
        if (analytic)
        {
            pairPrefabPath = "Assets/Resources/AnalyticHaggaPairCandidate.prefab";
            pairTieMeshPath = "Assets/Art/Equipment/HaggaAnalyticGait/Hagga_PairTie.asset";
            jockeyLeadMeshPath = "Assets/Art/Equipment/HaggaAnalyticGait/Hagga_JockeyLead.asset";
        }
        PrototypeSetup.CreatePrototypeMaterials();
        AssetDatabase.Refresh();
        var buffaloPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(analytic ? "Assets/Art/Buffalo/Analytic/AnalyticBuffalo.prefab" : refined ? "Assets/Art/Buffalo/EyeStudy/RefinedBuffalo.prefab" : BuffaloPrefabPath);
        var jockeyPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(jockeyPrefabPath);
        var ropeMaterial = AssetDatabase.LoadAssetAtPath<Material>(RopeMaterialPath);
        if (!buffaloPrefab || !jockeyPrefab || !ropeMaterial)
            throw new System.Exception("Hagga pair dependency missing: expected licensed buffalo/jockey prefabs and local rope material.");

        var root = new GameObject("Kambala Hagga pair • prototype candidate");
        var buffaloLeft = InstantiateChild(buffaloPrefab, root.transform, "Water buffalo L • CC0 prototype", new Vector3(-.51f, 0f, 0f));
        var buffaloRight = InstantiateChild(buffaloPrefab, root.transform, "Water buffalo R • CC0 prototype", new Vector3(.51f, 0f, 0f));
        var jockey = InstantiateChild(jockeyPrefab, root.transform, "Jockey • CC0 prototype only", new Vector3(0f, 0f, -.92f));

        Transform headLeft = Find(buffaloLeft.transform, "head");
        Transform headRight = Find(buffaloRight.transform, "head");
        Transform gripLeft = Find(jockey.transform, "Hand_L");
        Transform gripRight = Find(jockey.transform, "Hand_R");
        if (!headLeft || !headRight || !gripLeft || !gripRight)
            throw new System.Exception($"Hagga rig anchors missing: buffalo heads={headLeft != null}/{headRight != null}; jockey hands={gripLeft != null}/{gripRight != null}.");

        var motion = root.AddComponent<PrototypePairMotion>();
        motion.jockey = jockey.transform;
        motion.jockeyAnimator = jockey.GetComponentInChildren<Animator>(true);
        motion.synchronizeJockey = analytic;
        motion.matchTravelSpeed = analytic;
        if (analytic) root.AddComponent<JockeyGripIK>().Initialize(motion.jockeyAnimator);
        motion.buffaloAnimators = new[] { buffaloLeft.GetComponentInChildren<Animator>(true), buffaloRight.GetComponentInChildren<Animator>(true) };
        if (analytic) root.AddComponent<BuffaloHoofContactIK>();
        var equipment = root.AddComponent<HaggaPairEquipment>();
        equipment.Initialize(headLeft, headRight, gripLeft, gripRight, ropeMaterial);
        equipment.RefreshNow();
        PersistRopeMesh(equipment.PairTieMesh, pairTieMeshPath, runner ? "Hagga_RunnerPairTie" : "Hagga_PairTie");
        PersistRopeMesh(equipment.JockeyLeadMesh, jockeyLeadMeshPath, runner ? "Hagga_RunnerJockeyLead" : "Hagga_JockeyLead");
        Find(root.transform, "Hagga rope • joins buffalo pair").GetComponent<MeshFilter>().sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(pairTieMeshPath);
        Find(root.transform, "Hagga rope • jockey grip lead").GetComponent<MeshFilter>().sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(jockeyLeadMeshPath);

        Bounds pairBounds = BoundsOf(root);
        int renderers = root.GetComponentsInChildren<Renderer>(true).Length;
        if (equipment.RopeCount != 2 || equipment.TotalTriangleCount < 2000 || renderers < 4)
            throw new System.Exception($"Hagga pair assembly invalid: ropes={equipment.RopeCount}; ropeTriangles={equipment.TotalTriangleCount}; renderers={renderers}.");
        foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
            if (child.name.Contains("Yoke") || child.name.Contains("Halage") || child.name.Contains("Plank"))
                throw new System.Exception("Hagga pair assembly contains equipment from another category: " + child.name);

        PrefabUtility.SaveAsPrefabAsset(root, pairPrefabPath);
        AssetDatabase.SaveAssets();
        if (!analytic)
            RenderReview(AssetDatabase.LoadAssetAtPath<GameObject>(pairPrefabPath), pairBounds, runner, anatomical, refined);
        Debug.Log($"HAGGA_PAIR_PREFAB_PASS; prefab={pairPrefabPath}; jockey={jockeyPrefabPath}; buffaloes=2; jockeyHands=2; ropes={equipment.RopeCount}; ropeTriangles={equipment.TotalTriangleCount}; rendererCount={renderers}; woodYoke=NONE; previewTask={(runner ? "S04-T03" : "S04-T02")}");
        Object.DestroyImmediate(root);
        AssetDatabase.Refresh();
    }

    public static void BuildAndValidate()
    {
        BuildAndPreview();
        ValidateResource();
        HaggaEquipmentValidation.Run();
    }

    [MenuItem("Kambala/Validate Hagga Pair Resource")]
    public static void ValidateResource()
    {
        AssetDatabase.Refresh();
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PairPrefabPath);
        if (!prefab) throw new System.Exception("Hagga pair Resources prefab is missing.");
        var equipment = prefab.GetComponent<HaggaPairEquipment>();
        var motion = prefab.GetComponent<PrototypePairMotion>();
        if (!equipment || !motion) throw new System.Exception("Hagga pair root is missing its pair equipment or motion driver.");
        var equipmentData = new SerializedObject(equipment);
        string[] referenceNames = { "leftHead", "rightHead", "leftGrip", "rightGrip", "ropeMaterial" };
        foreach (string referenceName in referenceNames)
        {
            var property = equipmentData.FindProperty(referenceName);
            if (property == null || property.objectReferenceValue == null)
                throw new System.Exception("Hagga pair prefab did not preserve its equipment reference: " + referenceName);
        }
        if (prefab.GetComponentsInChildren<Animator>(true).Length != 3)
            throw new System.Exception("Hagga pair must include two buffalo animators and one jockey animator.");
        if (prefab.GetComponentsInChildren<Renderer>(true).Length < 5)
            throw new System.Exception("Hagga pair is missing rope or animal mesh renderers.");
        string leftRopeName = "Hagga rope • joins buffalo pair";
        string leadRopeName = "Hagga rope • jockey grip lead";
        var leftRope = Find(prefab.transform, leftRopeName);
        var leadRope = Find(prefab.transform, leadRopeName);
        if (!leftRope || !leadRope || !leftRope.GetComponent<MeshFilter>().sharedMesh || !leadRope.GetComponent<MeshFilter>().sharedMesh || leftRope.GetComponent<MeshFilter>().sharedMesh.triangles.Length == 0 || leadRope.GetComponent<MeshFilter>().sharedMesh.triangles.Length == 0)
            throw new System.Exception("Saved Hagga rope meshes did not survive prefab serialization.");
        Debug.Log($"HAGGA_PAIR_RESOURCE_PASS; resource=PrototypeHaggaPairCandidate; animators={prefab.GetComponentsInChildren<Animator>(true).Length}; renderers={prefab.GetComponentsInChildren<Renderer>(true).Length}; serializedAnchors=5; ropeMeshes=2; ropeIndices={leftRope.GetComponent<MeshFilter>().sharedMesh.triangles.Length + leadRope.GetComponent<MeshFilter>().sharedMesh.triangles.Length}");
        ValidateRuntimeInstance(prefab, JockeyLeadMeshPath);
    }

    [MenuItem("Kambala/Validate Hagga Runner Pair Resource")]
    public static void ValidateRunnerResource()
    {
        AssetDatabase.Refresh();
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(RunnerPairPrefabPath);
        if (!prefab) throw new System.Exception("Hagga runner pair Resources prefab is missing.");
        var loadedPair = Resources.Load<GameObject>("PrototypeHaggaRunnerPairCandidate");
        var loadedJockey = Resources.Load<GameObject>("PrototypeHaggaJockeyRunCandidate");
        if (!loadedPair || !loadedJockey)
            throw new System.Exception("Unity Resources.Load could not resolve the runner pair and jockey prefabs.");
        var animators = prefab.GetComponentsInChildren<Animator>(true);
        var jockey = AssetDatabase.LoadAssetAtPath<GameObject>(RunnerJockeyPrefabPath);
        if (!jockey || !jockey.GetComponentInChildren<Animator>(true) || !jockey.GetComponentInChildren<SkinnedMeshRenderer>(true))
            throw new System.Exception("Running jockey resource is missing its Animator or SkinnedMeshRenderer.");
        var runAnimator = jockey.GetComponentInChildren<Animator>(true);
        if (!runAnimator.runtimeAnimatorController || runAnimator.runtimeAnimatorController.animationClips.Length == 0 || runAnimator.runtimeAnimatorController.animationClips[0].length < .35f)
            throw new System.Exception("Running jockey resource does not contain the imported run clip.");
        var equipment = prefab.GetComponent<HaggaPairEquipment>();
        var motion = prefab.GetComponent<PrototypePairMotion>();
        if (!equipment || !motion || animators.Length != 3 || prefab.GetComponentsInChildren<Renderer>(true).Length < 5)
            throw new System.Exception("Hagga runner pair is missing expected equipment, motion, or renderers.");
        ValidateRuntimeInstance(prefab, RunnerJockeyLeadMeshPath);
        Debug.Log($"HAGGA_RUNNER_PAIR_RESOURCE_PASS; prefab={RunnerPairPrefabPath}; jockey={RunnerJockeyPrefabPath}; ResourcesLoad=PASS; buffaloes=2; animators={animators.Length}; renderers={prefab.GetComponentsInChildren<Renderer>(true).Length}; runClipSeconds={runAnimator.runtimeAnimatorController.animationClips[0].length:F3}; persistedRopeMeshes=2; provisional=YES");
    }

    static void ValidateRuntimeInstance(GameObject prefab, string jockeyLeadMeshPath)
    {
        var instance = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
        if (!instance) throw new System.Exception("Unable to instantiate Hagga pair resource for runtime mesh check.");
        var runtimeEquipment = instance.GetComponent<HaggaPairEquipment>();
        var data = new SerializedObject(runtimeEquipment);
        var leftHead = data.FindProperty("leftHead").objectReferenceValue as Transform;
        var rightHead = data.FindProperty("rightHead").objectReferenceValue as Transform;
        var leftGrip = data.FindProperty("leftGrip").objectReferenceValue as Transform;
        var rightGrip = data.FindProperty("rightGrip").objectReferenceValue as Transform;
        var material = data.FindProperty("ropeMaterial").objectReferenceValue as Material;
        runtimeEquipment.Initialize(leftHead, rightHead, leftGrip, rightGrip, material);
        runtimeEquipment.RefreshNow();
        if (runtimeEquipment.RopeCount != 2 || runtimeEquipment.TotalTriangleCount != 2304)
            throw new System.Exception("Instantiated Hagga pair did not create both expected runtime ropes.");
        Mesh sourceMesh = AssetDatabase.LoadAssetAtPath<Mesh>(jockeyLeadMeshPath);
        if (runtimeEquipment.JockeyLeadMesh == sourceMesh)
            throw new System.Exception("Runtime rope must use an instance mesh so pairs do not mutate the shared imported asset.");
        Bounds before = runtimeEquipment.JockeyLeadMesh.bounds;
        rightGrip.position += Vector3.right * .12f;
        runtimeEquipment.RefreshNow();
        Bounds after = runtimeEquipment.JockeyLeadMesh.bounds;
        if (Mathf.Abs(after.center.x - before.center.x) < .005f)
            throw new System.Exception("Jockey lead did not follow the animated hand anchor.");
        Debug.Log($"HAGGA_PAIR_RUNTIME_INSTANCE_PASS; ropes={runtimeEquipment.RopeCount}; triangles={runtimeEquipment.TotalTriangleCount}; handAnchorResponse={Mathf.Abs(after.center.x - before.center.x):F4}m; instanceMesh=YES");
        Object.DestroyImmediate(runtimeEquipment.PairTieMesh);
        Object.DestroyImmediate(runtimeEquipment.JockeyLeadMesh);
        Object.DestroyImmediate(instance);
    }

    static GameObject InstantiateChild(GameObject prefab, Transform parent, string name, Vector3 position)
    {
        var instance = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
        if (!instance) instance = Object.Instantiate(prefab);
        instance.name = name;
        instance.transform.SetParent(parent, false);
        instance.transform.localPosition = position;
        instance.transform.localRotation = Quaternion.identity;
        return instance;
    }

    static void PersistRopeMesh(Mesh source, string path, string assetName)
    {
        string folder = Path.GetDirectoryName(path).Replace('\\', '/');
        EnsureAssetFolder(folder);
        if (AssetDatabase.LoadMainAssetAtPath(path)) AssetDatabase.DeleteAsset(path);
        var mesh = Object.Instantiate(source);
        mesh.name = assetName;
        AssetDatabase.CreateAsset(mesh, path);
    }

    static void EnsureAssetFolder(string folder)
    {
        folder = folder.Replace('\\', '/');
        if (folder == "Assets") return;
        if (AssetDatabase.IsValidFolder(folder)) return;
        string parent = Path.GetDirectoryName(folder).Replace('\\', '/');
        EnsureAssetFolder(parent);
        AssetDatabase.CreateFolder(parent, Path.GetFileName(folder));
    }

    static Transform Find(Transform root, string name)
    {
        foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
            if (child.name == name) return child;
        return null;
    }

    static Bounds BoundsOf(GameObject root)
    {
        var renderers = root.GetComponentsInChildren<Renderer>(true);
        if (renderers.Length == 0) throw new System.Exception("Hagga pair has no rendered meshes.");
        Bounds bounds = renderers[0].bounds;
        for (int i = 1; i < renderers.Length; i++) bounds.Encapsulate(renderers[i].bounds);
        return bounds;
    }

    static void RenderReview(GameObject pairPrefab, Bounds bounds, bool runner, bool anatomical = false, bool refined = false)
    {
        if (SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null)
        {
            string projectPath = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
            string evidencePath = Path.GetFullPath(Path.Combine(projectPath, "..", "evidence", "S04", refined ? "S04-T05-refined-pair" : anatomical ? "S04-T04-makehuman-jockey" : runner ? "S04-T03" : "S04-T02"));
            Directory.CreateDirectory(evidencePath);
            string reportFile = anatomical ? "pair-preview-skipped.txt" : runner ? "runner-pair-preview-validation.txt" : "preview-validation.txt";
            File.WriteAllText(Path.Combine(evidencePath, reportFile), "renderedContent=SKIPPED; reason=Unity batchmode has a Null graphics device; prefabs and meshes are validated separately; no screenshot claimed.\n");
            Debug.LogWarning("HAGGA_PAIR_PREVIEW_SKIPPED; graphicsDevice=Null; prefab and mesh validation continue without a screenshot.");
            return;
        }
        Scene scene = EditorSceneManager.NewPreviewScene();
        var pair = PrefabUtility.InstantiatePrefab(pairPrefab, scene) as GameObject;
        if (!pair) throw new System.Exception("Could not instantiate saved Hagga pair in the isolated preview scene.");
        GameObject cameraObject = new GameObject("Hagga pair review camera");
        SceneManager.MoveGameObjectToScene(cameraObject, scene);
        var camera = cameraObject.AddComponent<Camera>();
        camera.orthographic = true;
        camera.orthographicSize = 1.55f;
        camera.aspect = 4f / 3f;
        camera.nearClipPlane = .03f;
        camera.farClipPlane = 50f;
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.34f, .39f, .42f);
        camera.transform.position = bounds.center + new Vector3(2.8f, 1.3f, -3.8f);
        camera.transform.LookAt(bounds.center + Vector3.up * .05f);

        var lightObject = new GameObject("Hagga pair review key light");
        SceneManager.MoveGameObjectToScene(lightObject, scene);
        var light = lightObject.AddComponent<Light>();
        light.type = LightType.Directional;
        light.intensity = 1.45f;
        light.transform.rotation = Quaternion.Euler(38f, -26f, 0f);
        RenderSettings.ambientLight = new Color(.58f, .60f, .62f);

        var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
        floor.name = "Review floor (not an asset)";
        floor.transform.position = new Vector3(0f, -.02f, 0f);
        floor.transform.localScale = new Vector3(.4f, .4f, .4f);
        SceneManager.MoveGameObjectToScene(floor, scene);
        var floorMaterial = new Material(Shader.Find("Standard"));
        floorMaterial.color = new Color(.16f, .13f, .11f);
        floorMaterial.SetFloat("_Glossiness", .16f);
        floor.GetComponent<Renderer>().sharedMaterial = floorMaterial;

        var target = new RenderTexture(1280, 960, 24, RenderTextureFormat.ARGB32);
        target.Create();
        camera.targetTexture = target;
        camera.Render();
        RenderTexture.active = target;
        var image = new Texture2D(target.width, target.height, TextureFormat.RGBA32, false);
        image.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
        image.Apply();
        Color32[] pixels = image.GetPixels32();
        Color32 reference = pixels[0];
        int varied = 0;
        for (int i = 1; i < pixels.Length; i += 97)
        {
            Color32 pixel = pixels[i];
            if (Mathf.Abs(pixel.r - reference.r) + Mathf.Abs(pixel.g - reference.g) + Mathf.Abs(pixel.b - reference.b) > 18) varied++;
        }
        if (varied < 100) throw new System.Exception("Hagga pair preview contains no rendered content; varied sample count=" + varied);
        string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        string evidence = Path.GetFullPath(Path.Combine(project, "..", "evidence", "S04", refined ? "S04-T05-refined-pair" : anatomical ? "S04-T04-makehuman-jockey" : runner ? "S04-T03" : "S04-T02"));
        Directory.CreateDirectory(evidence);
        string screenshotName = refined ? "unity-refined-pair.png" : anatomical ? "unity-anatomical-pair.png" : runner ? "hagga-running-pair-candidate-preview.png" : "hagga-pair-equipment-preview.png";
        string reportName = anatomical ? "unity-pair-preview-validation.txt" : runner ? "runner-pair-preview-validation.txt" : "preview-validation.txt";
        File.WriteAllBytes(Path.Combine(evidence, screenshotName), image.EncodeToPNG());
        File.WriteAllText(Path.Combine(evidence, reportName), $"renderedContent=PASS; variedSamplePixels={varied}; resolution={target.width}x{target.height}; renderers={pair.GetComponentsInChildren<Renderer>(true).Length}; bounds={BoundsOf(pair).size}; ropeMeshes=2; runnerCandidate={runner};\n");

        RenderTexture.active = null;
        camera.targetTexture = null;
        Object.DestroyImmediate(image);
        Object.DestroyImmediate(target);
        Object.DestroyImmediate(floorMaterial);
        Object.DestroyImmediate(pair);
        Object.DestroyImmediate(cameraObject);
        Object.DestroyImmediate(lightObject);
        Object.DestroyImmediate(floor);
        EditorSceneManager.ClosePreviewScene(scene);
    }
}
