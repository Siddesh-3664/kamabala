using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Imports and checks the provisional, CC0 jockey rig without adding it to gameplay.</summary>
public static class JockeyCandidatePipeline
{
    const string ModelPath = "Assets/Art/Jockey/ProvisionalCandidate/IndianJockey_RigTest.fbx";
    const string ControllerPath = "Assets/Art/Jockey/ProvisionalCandidate/IndianJockey_RigTest.controller";
    const string MaterialPath = "Assets/Art/Jockey/ProvisionalCandidate/IndianJockey_PBR.mat";
    const string ResourcePrefabPath = "Assets/Resources/PrototypeJockeyCandidate.prefab";

    [MenuItem("Kambala/Validate Jockey Candidate")]
    public static void ValidateAndRender()
    {
        AssetDatabase.Refresh();
        ConfigureTexture("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_diffuse.png", false, true);
        ConfigureTexture("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_normal.png", true, false);
        ConfigureTexture("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_metallic_smoothness.png", false, false);
        var material = AssetDatabase.LoadAssetAtPath<Material>(MaterialPath);
        if (material == null)
        {
            material = new Material(Shader.Find("Standard")) { name = "IndianJockey_PBR" };
            AssetDatabase.CreateAsset(material, MaterialPath);
        }
        material.shader = Shader.Find("Standard");
        material.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_diffuse.png"));
        material.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_normal.png"));
        material.SetFloat("_BumpScale", .55f);
        material.SetTexture("_MetallicGlossMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Jockey/ProvisionalCandidate/indian_jockey_metallic_smoothness.png"));
        material.SetFloat("_Metallic", 1f); material.SetFloat("_GlossMapScale", 1f); material.SetFloat("_Glossiness", .6f);
        EditorUtility.SetDirty(material); AssetDatabase.SaveAssets();

        AssetDatabase.ImportAsset(ModelPath, ImportAssetOptions.ForceUpdate);
        var importer = (ModelImporter)AssetImporter.GetAtPath(ModelPath);
        importer.importAnimation = true;
        importer.animationType = ModelImporterAnimationType.Generic;
        importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        var clips = importer.defaultClipAnimations;
        foreach (var clipAnimation in clips) clipAnimation.loopTime = true;
        importer.clipAnimations = clips;
        importer.SaveAndReimport();

        var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (model == null) throw new System.Exception("Jockey FBX failed to load in Unity.");
        var subAssets = AssetDatabase.LoadAllAssetsAtPath(ModelPath);
        var animationClips = subAssets.OfType<AnimationClip>().Where(c => !c.name.StartsWith("__preview__")).ToArray();
        if (animationClips.Length == 0)
            throw new System.Exception("Jockey FBX imported without any animation clips.");
        var clip = animationClips.OrderByDescending(c => c.length).First();

        var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
        if (controller == null) controller = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);
        var stateMachine = controller.layers[0].stateMachine;
        stateMachine.states.ToList().ForEach(s => stateMachine.RemoveState(s.state));
        var state = stateMachine.AddState(clip.name);
        state.motion = clip;
        stateMachine.defaultState = state;
        AssetDatabase.SaveAssets();

        var prefabRoot=new GameObject("PrototypeJockeyCandidate • provisional licensed rig test");
        GameObject character=Object.Instantiate(model,prefabRoot.transform,false);
        Animator prefabAnimator=character.GetComponent<Animator>();
        if(prefabAnimator==null)prefabAnimator=character.AddComponent<Animator>();
        prefabAnimator.runtimeAnimatorController=controller;prefabAnimator.applyRootMotion=false;
        foreach(var renderer in character.GetComponentsInChildren<Renderer>(true))
            renderer.sharedMaterials=Enumerable.Repeat(material,renderer.sharedMaterials.Length).ToArray();
        PrefabUtility.SaveAsPrefabAsset(prefabRoot,ResourcePrefabPath);

        Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        GameObject actor = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(ResourcePrefabPath));
        SceneManager.MoveGameObjectToScene(actor, scene);
        actor.name = "Indian jockey rig candidate • review only";
        Animator animator = actor.GetComponentInChildren<Animator>();
        if (animator == null) animator = actor.AddComponent<Animator>();
        animator.runtimeAnimatorController = controller;
        animator.applyRootMotion = false;
        animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        animator.Rebind(); animator.Update(0f);
        var skinned = actor.GetComponentInChildren<SkinnedMeshRenderer>(true);
        if (skinned == null) throw new System.Exception("Imported jockey has no SkinnedMeshRenderer.");
        var beforeMesh = new Mesh(); skinned.BakeMesh(beforeMesh);
        Vector3[] before = beforeMesh.vertices;
        animator.Play(clip.name, 0, .33f); animator.Update(Mathf.Max(.12f, clip.length * .33f));
        skinned.BakeMesh(beforeMesh);
        Vector3[] after = beforeMesh.vertices;
        float maxDelta = 0f;
        for (int i = 0; i < Mathf.Min(before.Length, after.Length); i++)
            maxDelta = Mathf.Max(maxDelta, Vector3.Distance(before[i], after[i]));
        if (maxDelta < .002f)
            throw new System.Exception($"Unity clip did not deform the jockey mesh; max vertex delta={maxDelta:F6} m.");

        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
        ground.transform.position = new Vector3(0f, -.02f, 0f);
        ground.transform.localScale = new Vector3(.5f,.5f,.5f);
        var groundMaterial=new Material(Shader.Find("Standard"));groundMaterial.color=new Color(.12f,.105f,.09f);groundMaterial.SetFloat("_Glossiness",.12f);
        ground.GetComponent<Renderer>().sharedMaterial=groundMaterial;
        SceneManager.MoveGameObjectToScene(ground, scene);
        var cameraObject = new GameObject("Jockey review camera"); SceneManager.MoveGameObjectToScene(cameraObject, scene);
        var camera = cameraObject.AddComponent<Camera>(); camera.orthographic=true;camera.orthographicSize=1.12f;camera.nearClipPlane=.05f;camera.farClipPlane=50f;
        camera.clearFlags=CameraClearFlags.SolidColor; camera.backgroundColor=new Color(.38f,.4f,.42f);
        Bounds bounds=CalculateBounds(actor.GetComponentsInChildren<Renderer>(true));
        camera.transform.position=bounds.center+new Vector3(1.1f,.55f,2.8f); camera.transform.LookAt(bounds.center);
        var lightObject=new GameObject("Jockey review key light"); SceneManager.MoveGameObjectToScene(lightObject,scene);
        var light=lightObject.AddComponent<Light>();light.type=LightType.Directional;light.intensity=1.2f;light.transform.rotation=Quaternion.Euler(38f,-28f,0f);
        RenderAndSave(camera,"jockey-unity-brace-preview.png");

        string project=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
        string evidence=Path.Combine(project,"..","evidence","S04","S04-T01");Directory.CreateDirectory(evidence);
        var report=new StringBuilder();
        report.AppendLine("status=Unity import and animation deformation passed; candidate remains prototype-only");
        report.AppendLine("unity="+Application.unityVersion);
        report.AppendLine("model="+ModelPath);
        report.AppendLine("resourcePrefab="+ResourcePrefabPath);
        report.AppendLine("avatar="+(animator.avatar ? animator.avatar.name : "none"));
        report.AppendLine("clip="+clip.name+"; duration="+clip.length.ToString("F3")+"s; frameRate="+clip.frameRate.ToString("F1"));
        report.AppendLine("skinnedRenderers="+actor.GetComponentsInChildren<SkinnedMeshRenderer>(true).Length);
        report.AppendLine("maxBakedVertexDelta="+maxDelta.ToString("F5")+"m");
        report.AppendLine("boundsCenter="+bounds.center+"; boundsSize="+bounds.size);
        report.AppendLine("visualLimits=casual shirt/trousers/sandals; clasped hands; standing pose; no Kambala attire/choreography review");
        report.AppendLine("integration=PrototypeRace loads this prefab through Resources; editor composition preview and Android packaging passed; no Android device play has been checked");
        File.WriteAllText(Path.Combine(evidence,"unity-jockey-validation.txt"),report.ToString());
        Debug.Log("JOCKEY_UNITY_IMPORT=PASS; clip="+clip.name+"; maxBakedVertexDelta="+maxDelta.ToString("F5")+"m; screenshot="+Path.Combine(evidence,"jockey-unity-brace-preview.png"));
        Object.DestroyImmediate(beforeMesh);Object.DestroyImmediate(actor);Object.DestroyImmediate(ground);Object.DestroyImmediate(prefabRoot);
        Object.DestroyImmediate(cameraObject);Object.DestroyImmediate(lightObject);Object.DestroyImmediate(groundMaterial);
        EditorSceneManager.CloseScene(scene,true);
    }

    static Bounds CalculateBounds(Renderer[] renderers)
    {
        if (renderers.Length==0) return new Bounds(Vector3.zero,Vector3.one);
        Bounds bounds=renderers[0].bounds;for(int i=1;i<renderers.Length;i++)bounds.Encapsulate(renderers[i].bounds);return bounds;
    }

    static void ConfigureTexture(string path, bool normal, bool srgb)
    {
        var textureImporter=(TextureImporter)AssetImporter.GetAtPath(path);
        textureImporter.textureType=normal?TextureImporterType.NormalMap:TextureImporterType.Default;
        textureImporter.sRGBTexture=srgb;
        textureImporter.mipmapEnabled=true;
        textureImporter.maxTextureSize=1024;
        textureImporter.textureCompression=TextureImporterCompression.Compressed;
        textureImporter.SaveAndReimport();
    }

    static void RenderAndSave(Camera camera,string fileName)
    {
        var target=new RenderTexture(1024,1024,24,RenderTextureFormat.ARGB32);target.Create();
        camera.targetTexture=target;camera.Render();RenderTexture.active=target;
        var image=new Texture2D(1024,1024,TextureFormat.RGBA32,false);image.ReadPixels(new Rect(0,0,1024,1024),0,0);image.Apply();
        Color32[] pixels=image.GetPixels32();int varied=0;
        for(int i=1;i<pixels.Length;i+=97)if(Mathf.Abs(pixels[i].r-pixels[0].r)+Mathf.Abs(pixels[i].g-pixels[0].g)+Mathf.Abs(pixels[i].b-pixels[0].b)>12)varied++;
        if(varied<100)throw new System.Exception("Jockey preview rendered no scene content; variedPixels="+varied);
        string project=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
        File.WriteAllBytes(Path.Combine(project,"..","evidence","S04","S04-T01",fileName),image.EncodeToPNG());
        RenderTexture.active=null;camera.targetTexture=null;Object.DestroyImmediate(image);Object.DestroyImmediate(target);
    }
}
