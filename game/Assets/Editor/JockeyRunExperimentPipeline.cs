using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Imports and render-checks the experimental Hagga runner without changing the live jockey prefab.</summary>
public static class JockeyRunExperimentPipeline
{
    const string ModelPath = "Assets/Art/Jockey/HaggaRunExperiment/HaggaJockeyRun_Experiment.fbx";
    const string ControllerPath = "Assets/Art/Jockey/HaggaRunExperiment/HaggaJockeyRun_Experiment.controller";
    const string PrefabPath = "Assets/Art/Jockey/HaggaRunExperiment/HaggaJockeyRun_Experiment.prefab";
    const string RuntimePrefabPath = "Assets/Resources/PrototypeHaggaJockeyRunCandidate.prefab";
    const string MaterialPath = "Assets/Art/Jockey/ProvisionalCandidate/IndianJockey_PBR.mat";
    const string EvidencePath = "../evidence/S04/S04-T03";

    [MenuItem("Kambala/Validate Hagga Runner Experiment")]
    public static void ImportValidateAndRender()
    {
        AssetDatabase.Refresh();
        var modelImporter = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (modelImporter == null) throw new System.Exception("Experimental Hagga runner FBX is missing: " + ModelPath);
        modelImporter.animationType = ModelImporterAnimationType.Generic;
        modelImporter.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        modelImporter.importAnimation = true;
        modelImporter.materialImportMode = ModelImporterMaterialImportMode.None;
        modelImporter.importCameras = false;
        var clipSettings = modelImporter.defaultClipAnimations;
        if (clipSettings == null || clipSettings.Length == 0)
            throw new System.Exception("Hagga running FBX contains no baked animation take.");
        foreach (var setting in clipSettings) setting.loopTime = true;
        modelImporter.clipAnimations = clipSettings;
        modelImporter.SaveAndReimport();

        var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        var clips = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<AnimationClip>()
            .Where(clip => !clip.name.StartsWith("__preview__"))
            .OrderByDescending(clip => clip.length).ToArray();
        if (!model || clips.Length == 0) throw new System.Exception("Unity could not import the experimental runner mesh/clip.");
        var clip = clips[0];
        var bindings = AnimationUtility.GetCurveBindings(clip);
        var transformCurves = bindings.Count(binding => binding.type == typeof(Transform));
        if (clip.length < .35f || clip.length > .8f || transformCurves < 20)
            throw new System.Exception($"Unexpected run animation import: duration={clip.length:F3}s; transformCurves={transformCurves}.");

        var material = AssetDatabase.LoadAssetAtPath<Material>(MaterialPath);
        if (!material) throw new System.Exception("Licensed human PBR test material missing: " + MaterialPath);
        var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
        if (controller) AssetDatabase.DeleteAsset(ControllerPath);
        controller = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);
        var stateMachine = controller.layers[0].stateMachine;
        var state = stateMachine.AddState(clip.name);
        state.motion = clip;
        stateMachine.defaultState = state;
        EditorUtility.SetDirty(controller);

        var prefabRoot = new GameObject("Experimental Hagga running jockey • review only");
        var character = Object.Instantiate(model, prefabRoot.transform, false);
        var animator = character.GetComponent<Animator>();
        if (!animator) animator = character.AddComponent<Animator>();
        animator.runtimeAnimatorController = controller;
        animator.applyRootMotion = false;
        animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        foreach (var renderer in character.GetComponentsInChildren<Renderer>(true))
            renderer.sharedMaterials = Enumerable.Repeat(material, renderer.sharedMaterials.Length).ToArray();
        PrefabUtility.SaveAsPrefabAsset(prefabRoot, PrefabPath);
        PrefabUtility.SaveAsPrefabAsset(prefabRoot, RuntimePrefabPath);
        AssetDatabase.SaveAssets();
        var runtimePrefab = AssetDatabase.LoadAssetAtPath<GameObject>(RuntimePrefabPath);
        if (!runtimePrefab || runtimePrefab.GetComponentInChildren<Animator>(true) == null || runtimePrefab.GetComponentInChildren<SkinnedMeshRenderer>(true) == null)
            throw new System.Exception("Run animation Resources candidate did not serialize with its animator and skinned mesh.");

        Scene scene = EditorSceneManager.NewPreviewScene();
        var actor = PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath), scene) as GameObject;
        if (!actor) throw new System.Exception("Could not instantiate experimental runner in preview scene.");
        var previewAnimator = actor.GetComponentInChildren<Animator>(true);
        previewAnimator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        previewAnimator.Rebind(); previewAnimator.Update(0f);
        var skinned = actor.GetComponentInChildren<SkinnedMeshRenderer>(true);
        if (!skinned) throw new System.Exception("Experimental runner has no skinned mesh renderer.");
        var boneNames = actor.GetComponentsInChildren<Transform>(true).Select(t => t.name).ToArray();
        string[] requiredBones = { "Hips", "Spine", "Head", "UpperLeg_L", "UpperLeg_R", "LowerLeg_L", "LowerLeg_R", "Hand_L", "Hand_R" };
        foreach (string bone in requiredBones)
            if (!boneNames.Contains(bone)) throw new System.Exception("Imported runner rig missing bone: " + bone);

        var baked = new Mesh();
        previewAnimator.Play(clip.name, 0, 0f); previewAnimator.Update(0f); skinned.BakeMesh(baked);
        Vector3[] bindVertices = baked.vertices;
        float maxDelta = 0f;
        var renderHashes = new System.Collections.Generic.List<string>();
        bool renderedInEditor = !Application.isBatchMode;
        var motionSummary = new StringBuilder();
        foreach (float sample in new[] { .0f, .25f, .5f, .75f })
        {
            previewAnimator.Play(clip.name, 0, sample); previewAnimator.Update(0f);
            skinned.BakeMesh(baked);
            Vector3[] vertices = baked.vertices;
            float sampleDelta = 0f;
            for (int i = 0; i < Mathf.Min(bindVertices.Length, vertices.Length); i++)
                sampleDelta = Mathf.Max(sampleDelta, Vector3.Distance(bindVertices[i], vertices[i]));
            maxDelta = Mathf.Max(maxDelta, sampleDelta);
            float leftKnee = Find(actor.transform, "LowerLeg_L").localRotation.eulerAngles.x;
            float rightKnee = Find(actor.transform, "LowerLeg_R").localRotation.eulerAngles.x;
            motionSummary.AppendLine($"sample={sample:F2}; bakedVertexDelta={sampleDelta:F5}m; lowerLegEulerX={leftKnee:F2}/{rightKnee:F2}");
            if (sample > 0f && renderedInEditor) renderHashes.Add(RenderPreviewFrame(scene, actor, previewAnimator, clip, sample));
        }
        if (maxDelta < .08f) throw new System.Exception($"Unity animation barely deforms imported runner mesh: {maxDelta:F5}m.");

        Bounds bounds = CalculateBounds(actor.GetComponentsInChildren<Renderer>(true));
        string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        string evidence = Path.GetFullPath(Path.Combine(project, EvidencePath));
        Directory.CreateDirectory(evidence);
        var report = new StringBuilder();
        report.AppendLine("status=Unity imported and validated separate running candidate; not integrated into gameplay");
        report.AppendLine("unity=" + Application.unityVersion);
        report.AppendLine("model=" + ModelPath);
        report.AppendLine("prefab=" + PrefabPath);
        report.AppendLine("runtimeResource=" + RuntimePrefabPath + "; still a provisional candidate");
        report.AppendLine("clip=" + clip.name + "; duration=" + clip.length.ToString("F3") + "s; transformCurves=" + transformCurves);
        report.AppendLine("avatar=" + (previewAnimator.avatar ? previewAnimator.avatar.name : "none") + "; valid=" + (previewAnimator.avatar && previewAnimator.avatar.isValid));
        report.AppendLine("skinnedRenderers=" + actor.GetComponentsInChildren<SkinnedMeshRenderer>(true).Length);
        report.AppendLine("maxBakedVertexDelta=" + maxDelta.ToString("F5") + "m");
        report.AppendLine("bounds=" + bounds.size);
        report.AppendLine("unityRenderCapture=" + (renderedInEditor ? "editor-mode only" : "skipped in batchmode; Blender pose renders are the visual evidence"));
        report.AppendLine("distinctUnityRenderedSamples=" + renderHashes.Distinct().Count() + "/" + renderHashes.Count);
        report.AppendLine("renderHashes=" + string.Join(";", renderHashes));
        report.Append(motionSummary);
        report.AppendLine("limitations=standing-frame arms remain clasped; casual outfit; custom nearest-bone weights; IK knee/contact not accepted by animator or local Kambala expert");
        File.WriteAllText(Path.Combine(evidence, "unity-run-experiment-validation.txt"), report.ToString());
        Debug.Log($"HAGGA_JOCKEY_RUN_UNITY_PASS; clip={clip.name}; duration={clip.length:F3}s; transformCurves={transformCurves}; bakedDelta={maxDelta:F5}m; prefab={PrefabPath}; runtimeResource={RuntimePrefabPath}; renderCapture={(renderedInEditor ? "editor" : "skipped_batchmode")}; provisional=YES");

        Object.DestroyImmediate(baked);
        Object.DestroyImmediate(actor);
        Object.DestroyImmediate(prefabRoot);
        EditorSceneManager.ClosePreviewScene(scene);
    }

    static string RenderPreviewFrame(Scene scene, GameObject actor, Animator animator, AnimationClip clip, float sample)
    {
        var cameraObject = new GameObject("Hagga run experiment camera " + sample);
        SceneManager.MoveGameObjectToScene(cameraObject, scene);
        var camera = cameraObject.AddComponent<Camera>();
        camera.orthographic = true; camera.orthographicSize = 1.12f; camera.aspect = 1f;
        camera.nearClipPlane = .03f; camera.farClipPlane = 50f;
        camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.20f,.23f,.25f);
        camera.transform.position = new Vector3(1.6f,1.15f,3.2f); camera.transform.LookAt(new Vector3(0f,.83f,0f));
        var lightObject = new GameObject("Run experiment key light"); SceneManager.MoveGameObjectToScene(lightObject, scene);
        var light = lightObject.AddComponent<Light>(); light.type = LightType.Directional; light.intensity = 1.2f; light.transform.rotation = Quaternion.Euler(38f,-28f,0f);
        var floor = GameObject.CreatePrimitive(PrimitiveType.Plane); SceneManager.MoveGameObjectToScene(floor, scene);
        floor.transform.position = new Vector3(0f,-.02f,0f); floor.transform.localScale = new Vector3(.5f,.5f,.5f);
        var floorMat = new Material(Shader.Find("Standard")); floorMat.color = new Color(.12f,.105f,.09f); floorMat.SetFloat("_Glossiness",.14f); floor.GetComponent<Renderer>().sharedMaterial = floorMat;

        animator.Play(clip.name, 0, sample); animator.Update(.001f);
        var skinned = actor.GetComponentInChildren<SkinnedMeshRenderer>(true);
        var sampledMesh = new Mesh { name = "Hagga_Jockey_Sampled_Pose_" + Mathf.RoundToInt(sample * 100f) };
        skinned.BakeMesh(sampledMesh);
        var skinnedTransform = skinned.transform;
        skinned.enabled = false;
        var bakedActor = new GameObject("Rendered sampled runner pose");
        bakedActor.transform.SetParent(skinnedTransform.parent, false);
        bakedActor.transform.localPosition = skinnedTransform.localPosition;
        bakedActor.transform.localRotation = skinnedTransform.localRotation;
        bakedActor.transform.localScale = skinnedTransform.localScale;
        bakedActor.AddComponent<MeshFilter>().sharedMesh = sampledMesh;
        bakedActor.AddComponent<MeshRenderer>().sharedMaterials = skinned.sharedMaterials;
        var target = new RenderTexture(1024,1024,24,RenderTextureFormat.ARGB32); target.Create();
        camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
        var image = new Texture2D(1024,1024,TextureFormat.RGBA32,false); image.ReadPixels(new Rect(0,0,1024,1024),0,0); image.Apply();
        Color32 reference = image.GetPixels32()[0]; int varied = 0;
        Color32[] pixels = image.GetPixels32();
        for (int i=1;i<pixels.Length;i+=97)
        {
            Color32 p=pixels[i];
            if (Mathf.Abs(p.r-reference.r)+Mathf.Abs(p.g-reference.g)+Mathf.Abs(p.b-reference.b)>18) varied++;
        }
        if (varied < 100) throw new System.Exception("Run preview contains no character rendering; sample=" + sample + "; varied=" + varied);
        string project=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
        string evidence=Path.GetFullPath(Path.Combine(project,EvidencePath)); Directory.CreateDirectory(evidence);
        string fileName="hagga-jockey-unity-run-"+Mathf.RoundToInt(sample*100).ToString("D2")+".png";
        byte[] png=image.EncodeToPNG();
        File.WriteAllBytes(Path.Combine(evidence,fileName),png);
        string renderedHash=Hash128.Compute(png).ToString();
        RenderTexture.active=null;camera.targetTexture=null;
        skinned.enabled = true;
        Object.DestroyImmediate(image); Object.DestroyImmediate(target); Object.DestroyImmediate(floorMat);
        Object.DestroyImmediate(bakedActor); Object.DestroyImmediate(sampledMesh);
        Object.DestroyImmediate(cameraObject); Object.DestroyImmediate(lightObject); Object.DestroyImmediate(floor);
        return renderedHash;
    }

    static Transform Find(Transform root,string name) => root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t=>t.name==name);
    static Bounds CalculateBounds(Renderer[] renderers)
    {
        if(renderers.Length==0) return new Bounds(Vector3.zero,Vector3.one);
        Bounds bounds=renderers[0].bounds; for(int i=1;i<renderers.Length;i++) bounds.Encapsulate(renderers[i].bounds); return bounds;
    }
}
