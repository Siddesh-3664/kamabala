using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>Imports a CC0 real-scale coconut palm FBX and packages its three mesh LODs.</summary>
public static class CoconutPalmPipeline
{
    static int DisableExtraGeometry(GameObject root)
    {
        var group=root.GetComponent<LODGroup>();
        var managed=group.GetLODs().SelectMany(l=>l.renderers).ToArray();
        if(managed.Length!=12 || managed.Any(r=>!r)) throw new System.Exception("Incomplete palm LOD set");
        int disabled=0;
        foreach(var r in root.GetComponentsInChildren<Renderer>(true))
            if(!managed.Contains(r) && r.enabled) { r.enabled=false; disabled++; }
        return disabled;
    }

    public static void ValidatePalm()
    {
        var root=PrefabUtility.LoadPrefabContents(PrefabPath);
        try
        {
            int changed=DisableExtraGeometry(root);
            if(changed>0) PrefabUtility.SaveAsPrefabAsset(root,PrefabPath);
            Debug.Log($"PALM_GEOMETRY=PASS disabled={changed} managed=12");
        }
        finally { PrefabUtility.UnloadPrefabContents(root); }
    }

    const string ModelPath = "Assets/Art/Environment/CoconutPalm/CoconutPalm_LODs.fbx";
    const string PrefabPath = "Assets/Resources/Environment/CoconutPalmCandidate_LOD.prefab";
    const string MaterialFolder = "Assets/Art/Environment/CoconutPalm/Materials";

    public static void ImportValidateAndCreatePrefab()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var importer = AssetImporter.GetAtPath(ModelPath) as ModelImporter;
        if (importer == null) throw new System.Exception("Coconut palm FBX did not import as a Unity ModelImporter.");
        importer.animationType = ModelImporterAnimationType.None;
        importer.importAnimation = false;
        importer.importCameras = false;
        importer.importLights = false;
        importer.globalScale = 1f;
        importer.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
        importer.SaveAndReimport();

        var model = AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath);
        if (!model) throw new System.Exception("Coconut palm FBX has no imported GameObject.");
        var importedMeshes = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<Mesh>().ToArray();
        var materials = AssetDatabase.LoadAllAssetsAtPath(ModelPath).OfType<Material>().ToArray();
        var textures = AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/Art/Environment/CoconutPalm/PalmTextures" })
            .Select(AssetDatabase.GUIDToAssetPath).Select(AssetDatabase.LoadAssetAtPath<Texture2D>).Where(t => t != null).ToArray();
        if (importedMeshes.Length < 12) throw new System.Exception($"Expected 12 mesh variants across three LODs; found {importedMeshes.Length}.");
        if (materials.Length != 8 || textures.Length != 8)
            throw new System.Exception($"Expected 8 FBX materials and extracted albedo maps; found materials={materials.Length}; textures={textures.Length}.");
        var imageByMaterial = new System.Collections.Generic.Dictionary<string, string>
        {
            { "Coconut bunch stalks, straw", "0db4fdd0b31cac34.png" },
            { "Coconut fronds, rachis yellow-green", "fd19977a22df2f3c.png" },
            { "Coconut leaflets, yellow-green", "5b29712925ab4e64.png" },
            { "Coconut palm leaf scars, darker grey-brown", "24b1b1131759e761.png" },
            { "Coconut palm trunk, grey-brown", "d96d12d7e3777381.png" },
            { "Coconuts, green", "a6387a9b330a6b28.png" },
            { "Coconuts, ripening yellow-orange", "bd317f167dcc2183.png" },
            { "Palm root boss, orange-brown roots", "388e4bd0a23c337b.png" }
        };
        Directory.CreateDirectory(MaterialFolder);
        var candidateMaterials = new System.Collections.Generic.Dictionary<string, Material>();
        Shader standard = Shader.Find("Standard");
        if (!standard) throw new System.Exception("Unity Standard shader is unavailable for palm PBR material reconstruction.");
        foreach (Material sourceMaterial in materials)
        {
            if (!imageByMaterial.TryGetValue(sourceMaterial.name, out string textureName))
                throw new System.Exception("No source image mapping recorded for material " + sourceMaterial.name);
            string texturePath = "Assets/Art/Environment/CoconutPalm/PalmTextures/" + textureName;
            var textureImporter = AssetImporter.GetAtPath(texturePath) as TextureImporter;
            if (!textureImporter) throw new System.Exception("Extracted palm albedo texture is missing: " + texturePath);
            if (!textureImporter.sRGBTexture || textureImporter.textureType != TextureImporterType.Default || textureImporter.maxTextureSize != 1024)
            {
                textureImporter.sRGBTexture = true;
                textureImporter.textureType = TextureImporterType.Default;
                textureImporter.maxTextureSize = 1024;
                textureImporter.textureCompression = TextureImporterCompression.Compressed;
                textureImporter.mipmapEnabled = true;
                textureImporter.SaveAndReimport();
            }
            var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
            string materialPath = MaterialFolder + "/" + sourceMaterial.name.Replace(",", "").Replace(" ", "_") + ".mat";
            var candidate = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (!candidate)
            {
                candidate = new Material(standard);
                AssetDatabase.CreateAsset(candidate, materialPath);
            }
            candidate.shader = standard;
            candidate.color = sourceMaterial.color;
            candidate.mainTexture = texture;
            candidate.SetFloat("_Metallic", 0f);
            candidate.SetFloat("_Glossiness", .28f);
            EditorUtility.SetDirty(candidate);
            candidateMaterials[sourceMaterial.name] = candidate;
        }

        var root = Object.Instantiate(model);
        root.name = "Coconut Palm • CC0 • 15m LOD candidate";
        root.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
        root.transform.localScale = Vector3.one;
        var lodRenderers = new Renderer[3][];
        string[] names = { "LOD0", "LOD1", "LOD2" };
        for (int lod = 0; lod < names.Length; lod++)
        {
            Transform lodRoot = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name.Contains(names[lod]) && t.name.Contains("CoconutPalm_15m"));
            if (!lodRoot) throw new System.Exception("FBX import hierarchy is missing LOD root " + names[lod] + ". Hierarchy: " + string.Join(" | ", root.GetComponentsInChildren<Transform>(true).Select(t => t.name)));
            lodRenderers[lod] = lodRoot.GetComponentsInChildren<Renderer>(true);
            if (lodRenderers[lod].Length != 4) throw new System.Exception($"{names[lod]} must contain four mesh renderers; found {lodRenderers[lod].Length}.");
            foreach (Renderer renderer in lodRenderers[lod])
                if (renderer.sharedMaterials == null || renderer.sharedMaterials.Length == 0 || renderer.sharedMaterials.Any(m => m == null))
                    throw new System.Exception($"{names[lod]} renderer {renderer.name} has a missing imported material.");
                else
                    renderer.sharedMaterials = renderer.sharedMaterials.Select(m => candidateMaterials[m.name]).ToArray();
        }

        Bounds bounds = lodRenderers[0][0].bounds;
        foreach (Renderer renderer in lodRenderers[0]) bounds.Encapsulate(renderer.bounds);
        if (bounds.size.y < 12f || bounds.size.y > 18f)
            throw new System.Exception($"Palm should import near its authored 15m scale; measured bounds are {bounds.size}.");
        var group = root.GetComponent<LODGroup>();
        if (!group) group = root.AddComponent<LODGroup>();
        group.localReferencePoint = root.transform.InverseTransformPoint(bounds.center);
        group.size = Mathf.Max(bounds.size.x, bounds.size.y, bounds.size.z);
        group.fadeMode = LODFadeMode.None;
        group.SetLODs(new[]
        {
            new LOD(.45f, lodRenderers[0]),
            new LOD(.16f, lodRenderers[1]),
            new LOD(.025f, lodRenderers[2])
        });
        DisableExtraGeometry(root);
        group.RecalculateBounds();
        string prefabDir = Path.GetDirectoryName(PrefabPath);
        Directory.CreateDirectory(prefabDir);
        PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
        Object.DestroyImmediate(root);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();
        int[] lodTriangles = importedMeshes.Select(m => m.triangles.Length / 3).OrderByDescending(x => x).ToArray();
        Debug.Log($"COCONUT_PALM_UNITY_IMPORT_PASS; meshes={importedMeshes.Length}; materials={materials.Length}; albedoTextures={textures.Length}; reconstructedPBRMaterials={candidateMaterials.Count}; lodTriangleMeshes={string.Join(",", lodTriangles)}; lodRenderers=4,4,4; size={bounds.size}; prefab={PrefabPath}");
    }
}
