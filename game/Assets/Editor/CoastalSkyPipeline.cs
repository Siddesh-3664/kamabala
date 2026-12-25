using UnityEditor;
using UnityEngine;

public static class CoastalSkyPipeline
{
    public static void Generate()
    {
        const string texturePath = "Assets/Art/Environment/CoastalCloudNoise.png";
        const string materialPath = "Assets/Resources/Environment/CoastalSky.mat";
        var importer = AssetImporter.GetAtPath(texturePath) as TextureImporter;
        if (!importer) throw new System.Exception("Coastal cloud texture is missing.");
        if (importer.sRGBTexture || importer.wrapMode != TextureWrapMode.Repeat)
        {
            importer.sRGBTexture = false;
            importer.wrapMode = TextureWrapMode.Repeat;
            importer.maxTextureSize = 512;
            importer.SaveAndReimport();
        }
        var shader = Shader.Find("Kambala/Coastal Sky");
        var texture = AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);
        if (!shader || !texture) throw new System.Exception("Coastal sky shader or texture is missing.");
        var material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
        if (!material)
        {
            material = new Material(shader);
            AssetDatabase.CreateAsset(material, materialPath);
        }
        material.shader = shader;
        material.SetTexture("_CloudNoise", texture);
        EditorUtility.SetDirty(material);
    }
}
