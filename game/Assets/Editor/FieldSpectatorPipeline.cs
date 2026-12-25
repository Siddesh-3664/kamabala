using UnityEditor;
using UnityEngine;

/// <summary>Bakes the existing neutral human rig into a reusable static crowd asset.</summary>
public static class FieldSpectatorPipeline
{
    public static void Generate()
    {
        const string folder = "Assets/Art/Environment/FieldSpectator";
        if (!AssetDatabase.IsValidFolder(folder)) AssetDatabase.CreateFolder("Assets/Art/Environment", "FieldSpectator");
        var source = Resources.Load<GameObject>("PrototypeJockeyCandidate");
        if (!source) throw new System.Exception("Neutral human source missing.");
        var sourceInstance = Object.Instantiate(source);
        var root = new GameObject("Field spectator");
        try
        {
            foreach (var animator in sourceInstance.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(animator);
            var skins = sourceInstance.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            if (skins.Length == 0) throw new System.Exception("Neutral human has no skinned meshes.");
            for (int i = 0; i < skins.Length; i++)
            {
                var skin = skins[i];
                var mesh = new Mesh { name = "Spectator part " + i };
                skin.BakeMesh(mesh);
                if (mesh.vertexCount == 0) throw new System.Exception("Empty spectator mesh " + i);
                string path = folder + "/Part" + i + ".asset";
                var existing = AssetDatabase.LoadAssetAtPath<Mesh>(path);
                if (existing) { EditorUtility.CopySerialized(mesh, existing); Object.DestroyImmediate(mesh); mesh = existing; }
                else AssetDatabase.CreateAsset(mesh, path);
                var materials = skin.sharedMaterials;
                bool shadows = skin.shadowCastingMode != UnityEngine.Rendering.ShadowCastingMode.Off;
                var go = new GameObject("Spectator part " + i);
                go.transform.SetParent(root.transform, false);
                go.transform.localPosition = sourceInstance.transform.InverseTransformPoint(skin.transform.position);
                go.transform.localRotation = Quaternion.Inverse(sourceInstance.transform.rotation) * skin.transform.rotation;
                go.transform.localScale = skin.transform.lossyScale;
                var filter = go.AddComponent<MeshFilter>(); filter.sharedMesh = mesh;
                var renderer = go.AddComponent<MeshRenderer>(); renderer.sharedMaterials = materials;
                renderer.shadowCastingMode = shadows ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            var parts = root.GetComponentsInChildren<MeshRenderer>();
            var bounds = parts[0].bounds;
            foreach (var part in parts) bounds.Encapsulate(part.bounds);
            if (bounds.size.y <= 0f) throw new System.Exception("Invalid spectator bounds.");
            float scale = 1.7f / bounds.size.y;
            var origin = new Vector3(bounds.center.x, bounds.min.y, bounds.center.z);
            foreach (Transform part in root.transform)
            {
                part.localPosition = (part.localPosition - origin) * scale;
                part.localScale *= scale;
            }
            Debug.Log("SPECTATOR_BOUNDS_NORMALIZED; original=" + bounds + "; scale=" + scale);
            PrefabUtility.SaveAsPrefabAsset(root, "Assets/Resources/Environment/FieldSpectator.prefab");
            AssetDatabase.SaveAssets();
            Debug.Log("FIELD_SPECTATOR_BAKE=PASS; parts=" + skins.Length);
        }
        finally { Object.DestroyImmediate(root); Object.DestroyImmediate(sourceInstance); }
    }
}
