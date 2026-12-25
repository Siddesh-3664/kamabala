using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

/// <summary>Imports the separate MakeHuman-based jockey and validates deformation.</summary>
public static class JockeyAnatomicalPipeline
{
    const string Folder = "Assets/Art/Jockey/Anatomical";
    const string ModelPath = Folder + "/KambalaJockeyAnatomical.fbx";
    const string ControllerPath = Folder + "/JockeyRun.controller";
    const string PrefabPath = Folder + "/JockeyAnatomical.prefab";

    [MenuItem("Kambala/Import anatomical jockey candidate")]
    public static void ImportAndValidate()
    {
        AssetDatabase.Refresh();
        var importer = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (!importer) throw new System.Exception("Anatomical jockey FBX is missing.");
        importer.animationType = ModelImporterAnimationType.Generic;
        importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        importer.importAnimation = true;
        importer.importCameras = false;
        importer.importLights = false;
        importer.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
        var settings = importer.defaultClipAnimations;
        if (settings == null || settings.Length == 0)
            throw new System.Exception("Anatomical jockey FBX has no animation take.");
        foreach (var setting in settings) setting.loopTime = true;
        importer.clipAnimations = settings;
        importer.SaveAndReimport();

        var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        var clip = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<AnimationClip>()
            .Where(c => !c.name.StartsWith("__preview__")).OrderByDescending(c => c.length).FirstOrDefault();
        if (!model || !clip || clip.length < .35f || clip.length > .8f)
            throw new System.Exception("Anatomical jockey model or run clip failed import.");

        var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
        if (!controller) controller = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);
        var machine = controller.layers[0].stateMachine;
        var state = machine.states.Select(s => s.state).FirstOrDefault(s => s.name == "Run");
        if (!state) state = machine.AddState("Run");
        state.motion = clip;
        machine.defaultState = state;
        EditorUtility.SetDirty(controller);

        var root = new GameObject("Anatomical jockey candidate");
        var character = Object.Instantiate(model, root.transform, false);
        var animator = character.GetComponent<Animator>();
        if (!animator) animator = character.AddComponent<Animator>();
        animator.runtimeAnimatorController = controller;
        animator.applyRootMotion = false;
        animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;

        // Persist local materials so the prefab has no dependency on transient
        // Blender shader nodes. Colors are authored in the Blender source.
        foreach (var renderer in character.GetComponentsInChildren<Renderer>(true))
        {
            var materials = renderer.sharedMaterials;
            for (int i = 0; i < materials.Length; i++)
            {
                var source = materials[i];
                if (!source) throw new System.Exception("Jockey renderer has an empty material slot.");
                string safeName = string.Concat(source.name.Select(c => char.IsLetterOrDigit(c) || c == '_' ? c : '_'));
                string path = Folder + "/" + safeName + ".mat";
                var material = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (!material)
                {
                    material = new Material(Shader.Find("Standard"));
                    material.name = safeName;
                    material.color = source.HasProperty("_Color") ? source.color : Color.gray;
                    material.SetFloat("_Glossiness", .25f);
                    AssetDatabase.CreateAsset(material, path);
                }
                if (safeName == "Jockey_Skin_Warm_Brown")
                {
                    var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(Folder + "/JockeySkinAlbedo.png");
                    if (!texture) throw new System.Exception("Jockey skin albedo is missing.");
                    material.color = Color.white;
                    material.mainTexture = texture;
                    EditorUtility.SetDirty(material);
                }
                materials[i] = material;
            }
            renderer.sharedMaterials = materials;
        }
        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();

        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        var instance = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
        if (!instance) throw new System.Exception("Anatomical jockey prefab did not serialize.");
        animator = instance.GetComponentInChildren<Animator>(true);
        var body = instance.GetComponentsInChildren<SkinnedMeshRenderer>(true)
            .FirstOrDefault(r => r.name.Contains("Anatomical_Body"));
        var names = instance.GetComponentsInChildren<Transform>(true).Select(t => t.name).ToArray();
        foreach (var name in new[] { "Hips", "Head", "Hand_L", "Hand_R", "UpperLeg_L", "LowerLeg_R" })
            if (!names.Contains(name)) throw new System.Exception("Missing jockey bone " + name);
        if (!animator || !body || !body.sharedMesh) throw new System.Exception("Missing jockey animator or body.");
        var baked = new Mesh();
        animator.Play("Run", 0, 0);
        animator.Update(0);
        body.BakeMesh(baked);
        var initial = baked.vertices;
        float maxDelta = 0;
        var report = new StringBuilder();
        foreach (float phase in new[] { .25f, .5f, .75f })
        {
            animator.Play("Run", 0, phase);
            animator.Update(0);
            body.BakeMesh(baked);
            var vertices = baked.vertices;
            float delta = 0;
            for (int i = 0; i < vertices.Length; i++)
                delta = Mathf.Max(delta, Vector3.Distance(initial[i], vertices[i]));
            maxDelta = Mathf.Max(maxDelta, delta);
            report.AppendLine($"phase={phase:F2}; maxVertexDelta={delta:F4}m");
        }
        if (maxDelta < .08f) throw new System.Exception("Jockey run animation does not deform the body.");
        string evidence = Path.GetFullPath(Path.Combine(Application.dataPath, "../../evidence/S04/S04-T04-makehuman-jockey"));
        Directory.CreateDirectory(evidence);
        report.AppendLine($"unity={Application.unityVersion}; clipSeconds={clip.length:F3}; bodyVertices={body.sharedMesh.vertexCount}; maxDelta={maxDelta:F4}; prefab={PrefabPath}");
        File.WriteAllText(Path.Combine(evidence, "unity-validation.txt"), report.ToString());
        Debug.Log($"JOCKEY_ANATOMICAL_UNITY_PASS; clip={clip.length:F3}; maxDelta={maxDelta:F4}; prefab={PrefabPath}");
        Object.DestroyImmediate(baked);
        Object.DestroyImmediate(instance);
    }
}
