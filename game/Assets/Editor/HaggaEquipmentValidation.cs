using UnityEditor;
using UnityEngine;

/// <summary>Checks generated Hagga rope geometry and runtime pair attachment.</summary>
public static class HaggaEquipmentValidation
{
    [MenuItem("Kambala/Validate Hagga Equipment")]
    public static void Run()
    {
        ValidateRacingFit();
        int checks = 0;
        var standalone = new Mesh { name = "HaggaValidationMesh" };
        HaggaPairEquipment.PopulateRopeMesh(standalone, new Vector3(-.6f, 1.1f, 1.2f), new Vector3(.6f, 1.1f, 1.2f), .03f);
        Check(standalone.vertexCount > 500, "rope is a tubular 3D mesh"); checks++;
        Check(standalone.triangles.Length > 1800 && standalone.triangles.Length < 12000, "rope triangle count is bounded"); checks++;
        Check(Contains(standalone.bounds, new Vector3(-.6f, 1.1f, 1.2f), .03f) && Contains(standalone.bounds, new Vector3(.6f, 1.1f, 1.2f), .03f), "rope bounds cover both endpoints"); checks++;
        foreach (Vector3 vertex in standalone.vertices)
            Check(!float.IsNaN(vertex.x) && !float.IsNaN(vertex.y) && !float.IsNaN(vertex.z) && !float.IsInfinity(vertex.sqrMagnitude), "rope vertices are finite");
        checks++;

        var root = new GameObject("Hagga equipment validation root");
        var left = Child(root.transform, "left buffalo head", new Vector3(-.5f, 1.1f, .6f));
        var right = Child(root.transform, "right buffalo head", new Vector3(.5f, 1.1f, .6f));
        var handL = Child(root.transform, "Hand_L", new Vector3(-.08f, 1.0f, -.3f));
        var handR = Child(root.transform, "Hand_R", new Vector3(.08f, 1.0f, -.3f));
        var rendererMaterial = new Material(Shader.Find("Standard"));
        var equipment = root.AddComponent<HaggaPairEquipment>();
        equipment.Initialize(left, right, handL, handR, rendererMaterial);
        equipment.RefreshNow();
        Check(equipment.RopeCount == 2, "pair bind and jockey lead are both generated"); checks++;
        Check(equipment.TotalTriangleCount > 2000 && equipment.TotalTriangleCount < 10000, "runtime rope meshes remain within prototype geometry budget"); checks++;
        Check(root.GetComponentsInChildren<MeshRenderer>(true).Length == 2, "both Hagga meshes have renderers"); checks++;
        Check(root.GetComponentsInChildren<MeshCollider>(true).Length == 0, "decorative ropes add no unnecessary physics colliders"); checks++;

        Object.DestroyImmediate(root);
        Object.DestroyImmediate(rendererMaterial);
        Object.DestroyImmediate(standalone);
        Debug.Log($"HAGGA_EQUIPMENT_VALIDATION_PASS checks={checks}");
    }

    static void ValidateRacingFit()
    {
        var root = Object.Instantiate(Resources.Load<GameObject>("AnalyticHaggaPairCandidate"));
        try
        {
            var motion = root.GetComponent<PrototypePairMotion>();
            motion.SetupStance();
            foreach (var animator in motion.buffaloAnimators) animator.Rebind();
            var fit = RacingFit.Attach(motion);
            Check(fit != null, "fitted racing skin and gear");
            for (int frame = 0; frame < 12; frame++)
            {
                foreach (var animator in motion.buffaloAnimators)
                {
                    animator.SetFloat("Speed", .7f);
                    animator.Play("Base Layer.Locomotion", 0, frame / 12f);
                    animator.Update(0f);
                    Check(animator.GetComponentInChildren<SkinnedMeshRenderer>().sharedMesh.blendShapeCount == 4,
                          "four contractions per animal");
                }
                fit.Sample();
                Check(fit.Aligned(), "yoke and muzzle tie at phase " + frame);
            }
        }
        finally { Object.DestroyImmediate(root); }
    }

    static Transform Child(Transform parent, string name, Vector3 position)
    {
        var child = new GameObject(name).transform;
        child.SetParent(parent, false);
        child.localPosition = position;
        return child;
    }

    static bool Contains(Bounds bounds, Vector3 point, float padding)
    {
        bounds.Expand(padding * 2f);
        return bounds.Contains(point);
    }

    static void Check(bool condition, string label)
    {
        if (!condition) throw new System.Exception("Hagga equipment validation failed: " + label);
    }
}
