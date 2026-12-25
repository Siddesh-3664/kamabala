using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Packages the independent analytic gait study for Unity review.</summary>
public static class BuffaloAnalyticPipeline
{
    public static void ApplyHide()
    {
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Folder+"/BuffaloAnalytic.mat");
        var shader=Shader.Find("Kambala/Buffalo Hide");
        var orm=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Buffalo/DomesticCandidate/buffalo_orm.png");
        var grain=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Buffalo/Analytic/RaceHide.png");
        if(!mat || !shader || ShaderUtil.ShaderHasError(shader) || !orm || !grain)
            throw new System.Exception("Missing or invalid buffalo material input.");
        mat.shader=shader;
        mat.SetTexture("_ORM",orm);
        mat.SetTexture("_Grain",grain);
        if(!mat.mainTexture || !mat.GetTexture("_BumpMap")) throw new System.Exception("Missing hide maps.");
        EditorUtility.SetDirty(mat);
    }

    const string Folder = "Assets/Art/Buffalo/Analytic";
    const string ModelPath = Folder + "/BuffaloAnalytic.fbx";
    const string ControllerPath = Folder + "/BuffaloAnalytic.controller";
    const string PrefabPath = Folder + "/AnalyticBuffalo.prefab";

    public static void ImportAndBuildPair()
    {
        ImportAndValidate();
        HaggaPairPipeline.BuildAnalyticAndPreview();
    }

    public static void ValidateContactEvents()
    {
        var clips = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<AnimationClip>()
            .Where(c => !c.name.StartsWith("__preview__") && !c.name.Contains("Idle_Breathing"));
        foreach (var clip in clips)
        {
            var expected = BuffaloContactSchedule.ForClip(clip.name);
            var events = AnimationUtility.GetAnimationEvents(clip);
            Debug.Log($"ANALYTIC_CONTACT_EVENTS; clip={clip.name}; length={clip.length:F4}; events=" +
                string.Join(",", events.Select(e => $"{e.stringParameter}@{e.time:F4}")));
            if (events.Length != expected.Length) throw new System.Exception("Contact event count mismatch: " + clip.name);
            foreach (var marker in expected)
                if (!events.Any(e => e.stringParameter == marker.HoofBone &&
                    Mathf.Abs(e.time - marker.NormalizedTime * clip.length) < .025f))
                    throw new System.Exception("Contact event timing mismatch: " + clip.name + " " + marker.HoofBone);
        }
        Debug.Log("ANALYTIC_CONTACT_EVENTS=PASS");
    }

    // Evaluate the imported skin in world space for deterministic editor previews.
    static void SampleWorldSkin(SkinnedMeshRenderer skin, Mesh destination)
    {
        var source = skin.sharedMesh;
        var vertices = source.vertices;
        var weights = source.boneWeights;
        var bind = source.bindposes;
        var bones = skin.bones;
        var matrices = new Matrix4x4[bind.Length];
        for (int i = 0; i < bind.Length; i++)
            matrices[i] = bones[i].localToWorldMatrix * bind[i];
        var world = new Vector3[vertices.Length];
        for (int i = 0; i < vertices.Length; i++)
        {
            var w = weights[i];
            var v = vertices[i];
            world[i] = matrices[w.boneIndex0].MultiplyPoint3x4(v) * w.weight0
                + matrices[w.boneIndex1].MultiplyPoint3x4(v) * w.weight1
                + matrices[w.boneIndex2].MultiplyPoint3x4(v) * w.weight2
                + matrices[w.boneIndex3].MultiplyPoint3x4(v) * w.weight3;
        }
        destination.Clear();
        destination.vertices = world;
        destination.uv = source.uv;
        destination.subMeshCount = source.subMeshCount;
        for (int i = 0; i < source.subMeshCount; i++)
            destination.SetTriangles(source.GetTriangles(i), i);
        destination.RecalculateNormals();
        destination.RecalculateBounds();
    }

    public static void RenderGaitReview()
    {
        var scene = EditorSceneManager.NewPreviewScene();
        var animal = PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), scene) as GameObject;
        var animator = animal.GetComponentInChildren<Animator>(true);
        var head = animal.GetComponentsInChildren<Transform>(true).First(t => t.name == "head");
        var eyeGroup = animal.GetComponentsInChildren<Transform>(true).First(t => t.name == "Buffalo eye details");
        animator.SetFloat("Speed", .70f);
        animator.Play("Base Layer.Locomotion", 0, 0); animator.Update(0);
        var renderers = animal.GetComponentsInChildren<Renderer>(true);
        Bounds bounds = renderers[0].bounds;
        foreach (var renderer in renderers) bounds.Encapsulate(renderer.bounds);
        var cameraObj = new GameObject("Analytic gait review camera");
        SceneManager.MoveGameObjectToScene(cameraObj, scene);
        var camera = cameraObj.AddComponent<Camera>();
        camera.scene = scene; camera.orthographic = true; camera.orthographicSize = 1.25f;
        camera.aspect = 1.6f; camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.34f,.39f,.42f);
        camera.transform.position = bounds.center + new Vector3(4f,1.0f,0);
        camera.transform.LookAt(bounds.center);
        var lightObj = new GameObject("Gait review key");
        SceneManager.MoveGameObjectToScene(lightObj, scene);
        var light = lightObj.AddComponent<Light>();
        light.type = LightType.Directional; light.intensity = 1.5f;
        light.transform.rotation = Quaternion.Euler(38,-26,0);
        RenderSettings.ambientLight = new Color(.58f,.60f,.62f);
        string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../evidence/S03/silhouette-v10"));
        var target = new RenderTexture(960,600,24);
        target.Create(); camera.targetTexture = target;
        var image = new Texture2D(960,600,TextureFormat.RGBA32,false);
        var skin = animal.GetComponentInChildren<SkinnedMeshRenderer>(true);
        var baked = new Mesh();
        var sampled = new GameObject("Baked gait preview");
        SceneManager.MoveGameObjectToScene(sampled, scene);
        sampled.AddComponent<MeshFilter>().sharedMesh = baked;
        sampled.AddComponent<MeshRenderer>().sharedMaterials = skin.sharedMaterials;
        skin.enabled = false;
        Vector3[] firstVertices = null;
        float largestDelta = 0;
        foreach (float phase in new[] { 0f, .25f, .5f, .75f })
        {
            animator.Rebind();
            animator.SetFloat("Speed", .70f);
            animator.Play("Base Layer.Locomotion", 0, phase); animator.Update(.001f);
            var eyeRenderers = eyeGroup.GetComponentsInChildren<Renderer>(true);
            Bounds eyeBounds = eyeRenderers[0].bounds;
            foreach (var r in eyeRenderers) eyeBounds.Encapsulate(r.bounds);
            Debug.Log($"EYE_ATTACHMENT phase={phase}; head={head.position}; eyes={eyeBounds}; distance={Vector3.Distance(head.position,eyeBounds.center):F3}; headScale={head.lossyScale}");
            SampleWorldSkin(skin, baked);
            sampled.GetComponent<MeshFilter>().sharedMesh = baked;
            Debug.Log($"GAIT_PREVIEW_SAMPLE phase={phase}; meshBounds={baked.bounds}; skinBounds={skin.bounds}");
            var vertices = baked.vertices;
            if (firstVertices == null) firstVertices = vertices;
            else for (int i=0;i<vertices.Length;i++)
                largestDelta = Mathf.Max(largestDelta, Vector3.Distance(firstVertices[i], vertices[i]));
            camera.Render(); RenderTexture.active = target;
            image.ReadPixels(new Rect(0,0,960,600),0,0); image.Apply();
            var pixels = image.GetPixels32();
            if (!pixels.Where((p,i) => i%97 == 0).Any(p =>
                Mathf.Abs(p.r-pixels[0].r)+Mathf.Abs(p.g-pixels[0].g)+Mathf.Abs(p.b-pixels[0].b)>18))
                throw new System.Exception("Analytic gait preview rendered blank.");
            File.WriteAllBytes(Path.Combine(dir, $"unity-gait-{Mathf.RoundToInt(phase*100):00}.png"), image.EncodeToPNG());
        }
        if (largestDelta < .025f) throw new System.Exception($"Gait review phases barely deform the mesh: {largestDelta:F4}m.");
        RenderTexture.active = null; camera.targetTexture = null;
        Object.DestroyImmediate(image); Object.DestroyImmediate(target); Object.DestroyImmediate(baked);
        Object.DestroyImmediate(sampled); Object.DestroyImmediate(animal); Object.DestroyImmediate(cameraObj); Object.DestroyImmediate(lightObj);
        EditorSceneManager.ClosePreviewScene(scene);
        Debug.Log($"BUFFALO_ANALYTIC_RENDER=PASS; phases=4; maxDelta={largestDelta:F4}");
    }

    public static void ImportAndValidate()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var importer = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (!importer) throw new System.Exception("Analytic buffalo FBX missing.");
        importer.animationType = ModelImporterAnimationType.Generic;
        importer.isReadable = true;
        importer.importAnimation = true;
        importer.materialImportMode = ModelImporterMaterialImportMode.None;
        importer.importCameras = false; importer.importLights = false;
        var clips = importer.defaultClipAnimations;
        foreach (var clip in clips)
        {
            clip.loopTime = !clip.name.Contains("Transition");
            var markers = BuffaloContactSchedule.ForClip(clip.name);
            clip.events = markers.Select(m => new AnimationEvent
            {
                time = Mathf.Clamp01(m.NormalizedTime), functionName = "OnHoofPlant",
                stringParameter = m.HoofBone
            }).ToArray();
        }
        importer.clipAnimations = clips;
        importer.SaveAndReimport();
        var imported = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<AnimationClip>()
            .Where(c => !c.name.StartsWith("__preview__")).ToArray();
        AnimationClip Find(string key) => imported.FirstOrDefault(c => c.name.Contains(key));
        var idle = Find("Idle_Breathing"); var walk = Find("Walk_Contact");
        var trot = Find("Trot_Cycle"); var run = Find("Run_Gallop"); var sprint = Find("Sprint_Gallop");
        var accel = Find("Acceleration_Transition"); var decel = Find("Deceleration_Transition");
        if (new[] { idle, walk, trot, run, sprint, accel, decel }.Any(c => !c || c.length <= 0))
            throw new System.Exception("Analytic animation bank incomplete. Imported: " + string.Join(", ", imported.Select(c => c.name)));
        var controller = BuffaloCandidatePipeline.CreateAnimatorController(idle, walk, trot, run, sprint, accel, decel, ControllerPath);
        var material = AssetDatabase.LoadAssetAtPath<Material>(Folder + "/BuffaloAnalytic.mat");
        if (!material)
        {
            material = new Material(Shader.Find("Standard"));
            AssetDatabase.CreateAsset(material, Folder + "/BuffaloAnalytic.mat");
        }
        material.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(Folder + "/BuffaloAnalyticAlbedo.png");
        material.color = new Color(.58f,.56f,.52f);
        material.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Buffalo/DomesticCandidate/buffalo_normal.png"));
        ApplyHide();
        EditorUtility.SetDirty(material);
        var original = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Resources/PrototypeBuffaloCandidate.prefab");
        var originalRig = original.GetComponentsInChildren<Transform>(true).First(t => t.name == "Water buffalo rig candidate");
        var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        var root = new GameObject("Analytic buffalo candidate");
        var rig = Object.Instantiate(model, root.transform, false);
        rig.name = "Water buffalo rig candidate";
        rig.transform.localPosition = originalRig.localPosition;
        rig.transform.localRotation = originalRig.localRotation;
        rig.transform.localScale = originalRig.localScale;
        var animator = rig.GetComponent<Animator>();
        if (!animator) animator = rig.AddComponent<Animator>();
        animator.runtimeAnimatorController = controller;
        animator.applyRootMotion = false;
        foreach (var renderer in rig.GetComponentsInChildren<Renderer>(true)) renderer.sharedMaterial = material;
        var head = rig.GetComponentsInChildren<Transform>(true).First(t => t.name == "head");
        var refined = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Buffalo/EyeStudy/RefinedBuffalo.prefab");
        var originalEyes = refined.GetComponentsInChildren<Transform>(true).First(t => t.name == "Buffalo eye details");
        var eyes = Object.Instantiate(originalEyes.gameObject, head, false);
        eyes.name = "Buffalo eye details";
        eyes.transform.localPosition = originalEyes.localPosition;
        eyes.transform.localRotation = originalEyes.localRotation;
        eyes.transform.localScale = originalEyes.localScale;
        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();

        var instance = PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath)) as GameObject;
        animator = instance.GetComponentInChildren<Animator>(true);
        var skin = instance.GetComponentInChildren<SkinnedMeshRenderer>(true);
        if (!animator || !skin) throw new System.Exception("Analytic buffalo missing skin or animator.");
        animator.Rebind(); animator.Play("Base Layer.Locomotion", 0, 0); animator.Update(0);
        var mesh = new Mesh(); skin.BakeMesh(mesh);
        var initial = mesh.vertices;
        animator.SetFloat("Speed", 1);
        animator.Play("Base Layer.Locomotion", 0, .5f); animator.Update(0);
        skin.BakeMesh(mesh);
        var vertices = mesh.vertices;
        float delta = 0;
        for (int i=0;i<vertices.Length;i++) delta = Mathf.Max(delta, Vector3.Distance(initial[i], vertices[i]));
        if (delta < .05f) throw new System.Exception("Analytic buffalo animation failed deformation check.");
        string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../evidence/S03/silhouette-v10"));
        File.WriteAllText(Path.Combine(dir, "unity-validation.txt"),
            $"clips={string.Join(",", imported.Select(c => c.name))}\nvertices={skin.sharedMesh.vertexCount}\nmaxDelta={delta:F4}\n");
        Debug.Log($"BUFFALO_ANALYTIC_UNITY=PASS; clips={imported.Length}; delta={delta:F4}; prefab={PrefabPath}");
        Object.DestroyImmediate(mesh); Object.DestroyImmediate(instance);
    }
}




