using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Fits the separate eye study to the existing animated buffalo prefab.</summary>
public static class BuffaloEyeStudyPipeline
{
    const string Folder = "Assets/Art/Buffalo/EyeStudy";
    const string ModelPath = Folder + "/BuffaloEyeDetails.fbx";
    const string PrefabPath = Folder + "/RefinedBuffalo.prefab";

    public static void BuildAndReview()
    {
        AssetDatabase.Refresh();
        var importer = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (!importer) throw new System.Exception("Eye details FBX missing.");
        importer.importAnimation = false;
        importer.materialImportMode = ModelImporterMaterialImportMode.None;
        importer.SaveAndReimport();
        var source = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Resources/PrototypeBuffaloCandidate.prefab");
        var details = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (!source || !details) throw new System.Exception("Buffalo or eye source missing.");
        var root = PrefabUtility.InstantiatePrefab(source) as GameObject;
        var rig = root.GetComponentsInChildren<Transform>(true).First(t => t.name == "Water buffalo rig candidate");
        var head = root.GetComponentsInChildren<Transform>(true).First(t => t.name == "head");
        var eyes = Object.Instantiate(details, rig, false);
        eyes.name = "Buffalo eye details";
        var renderers = eyes.GetComponentsInChildren<Renderer>(true);
        if (renderers.Length != 6) throw new System.Exception("Expected six fitted eye meshes.");
        var skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Buffalo/DomesticCandidate/BuffaloCandidate_PBR.mat");
        var brown = MaterialFor("Cornea", new Color(.035f,.015f,.006f), .8f);
        var pupil = MaterialFor("Pupil", new Color(.005f,.003f,.002f), .9f);
        foreach (var renderer in renderers)
        {
            string n = renderer.name;
            renderer.sharedMaterial = n.Contains("Eyelid") ? skin : n.Contains("Pupil") ? pupil : brown;
        }
        Bounds eyeBounds = renderers[0].bounds;
        foreach (var r in renderers) eyeBounds.Encapsulate(r.bounds);
        float headDistance = Vector3.Distance(eyeBounds.center, head.position);
        if (headDistance > 1f)
            throw new System.Exception($"Eyes are too far from the head: {eyeBounds.center} vs {head.position}.");
        eyes.transform.SetParent(head, true);
        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();
        Debug.Log($"BUFFALO_EYE_PREFAB=PASS; meshes=6; headDistance={headDistance:F3}");
        if (SystemInfo.graphicsDeviceType != UnityEngine.Rendering.GraphicsDeviceType.Null) RenderReview();
    }

    static Material MaterialFor(string name, Color color, float gloss)
    {
        string path = Folder + "/" + name + ".mat";
        var material = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (!material) { material = new Material(Shader.Find("Standard")); AssetDatabase.CreateAsset(material, path); }
        material.color = color;
        material.SetFloat("_Glossiness", gloss);
        EditorUtility.SetDirty(material);
        return material;
    }

    static void RenderReview()
    {
        var scene = EditorSceneManager.NewPreviewScene();
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
        var animal = PrefabUtility.InstantiatePrefab(prefab, scene) as GameObject;
        var animator = animal.GetComponentInChildren<Animator>(true);
        animator.Play("Base Layer.Locomotion", 0, 0f);
        animator.Update(0f);
        var head = animal.GetComponentsInChildren<Transform>(true).First(t => t.name == "head");
        var animalRenderers = animal.GetComponentsInChildren<Renderer>(true);
        Bounds bounds = animalRenderers[0].bounds;
        foreach (var renderer in animalRenderers) bounds.Encapsulate(renderer.bounds);
        var cameraObj = new GameObject("Buffalo eye review camera");
        SceneManager.MoveGameObjectToScene(cameraObj, scene);
        var camera = cameraObj.AddComponent<Camera>();
        camera.scene = scene;
        camera.orthographic = true; camera.orthographicSize = .70f;
        camera.aspect = 1000f / 700f;
        camera.nearClipPlane = .03f; camera.farClipPlane = 50f;
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.34f,.39f,.42f);
        camera.transform.position = head.position + new Vector3(1.7f,.7f,2.0f);
        camera.transform.LookAt(head.position + Vector3.up * .06f);
        var lightObj = new GameObject("Buffalo eye review light");
        SceneManager.MoveGameObjectToScene(lightObj, scene);
        var light = lightObj.AddComponent<Light>();
        light.type = LightType.Directional; light.intensity = 1.5f;
        light.transform.rotation = Quaternion.Euler(38,-26,0);
        RenderSettings.ambientLight = new Color(.58f,.60f,.62f);
        var target = new RenderTexture(1000, 700, 24);
        target.Create(); camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
        var image = new Texture2D(1000, 700, TextureFormat.RGBA32, false);
        image.ReadPixels(new Rect(0,0,1000,700),0,0); image.Apply();
        var pixels = image.GetPixels32();
        if (!pixels.Where((p, i) => i % 97 == 0).Any(p =>
                Mathf.Abs(p.r - pixels[0].r) + Mathf.Abs(p.g - pixels[0].g) + Mathf.Abs(p.b - pixels[0].b) > 18))
            throw new System.Exception($"Buffalo eye render is blank. Bounds={bounds}; head={head.position}");
        string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../evidence/S03/buffalo-eye-study"));
        File.WriteAllBytes(Path.Combine(dir, "unity-eye-review.png"), image.EncodeToPNG());
        RenderTexture.active = null; camera.targetTexture = null;
        Object.DestroyImmediate(image); Object.DestroyImmediate(target);
        Object.DestroyImmediate(animal); Object.DestroyImmediate(cameraObj); Object.DestroyImmediate(lightObj);
        EditorSceneManager.ClosePreviewScene(scene);
    }
}
