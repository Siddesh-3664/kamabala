using System.Collections.Generic;
using UnityEngine;

/// <summary>Shared bamboo and thatch shelter meshes for the field perimeter.</summary>
public static class CoastalFieldShelters
{
    public static void BuildFloodlightFrames(Transform parent)
    {
        var wood = Resources.Load<Material>("PrototypeMaterials/Wood");
        if (!wood) return;
        var metal = new Material(wood) { color = new Color(.14f, .16f, .17f) };
        metal.SetFloat("_Glossiness", .3f);
        var frame = new MeshData();
        var lenses = new MeshData();
        for (int station = 0; station < 4; station++)
        foreach (float side in new[] { -1f, 1f })
        {
            float z = 5f + station * 46f;
            var foot = new Vector3(side * 14f, -.4f, z);
            var top = new Vector3(side * 14f, 8.55f, z);
            var lamp = top + Vector3.left * side * 2.25f;
            frame.Pole(foot, top, .12f);
            frame.Pole(top, lamp, .065f);
            frame.Pole(top - Vector3.up * 1.2f, lamp, .04f);
            Vector3 aim = new Vector3(-side * 14f, -6.5f, 1.5f).normalized;
            lenses.Disc(lamp + aim * .181f, aim, .19f);
            frame.Pole(lamp - aim * .13f, lamp + aim * .18f, .20f);
        }
        var glass = new Material(metal) { color = Color.white };
        glass.EnableKeyword("_EMISSION");
        glass.SetColor("_EmissionColor", new Color(1.6f, 1.4f, 1.15f));
        AddMesh(parent, lenses.Finish("Lamp glass"), glass, "Floodlight lenses");
        AddMesh(parent, frame.Finish("Festival floodlight supports"), metal, "Floodlight supports and housings");
    }

    public static void Build()
    {
        var wood = Resources.Load<Material>("PrototypeMaterials/Wood");
        if (!wood) return;
        var straw = new Material(wood) { color = new Color(.53f, .38f, .19f) };
        straw.SetFloat("_Glossiness", .08f);
        var frame = new MeshData();
        var roof = new MeshData();
        foreach (float x in new[] { -1.25f, 1.25f })
        foreach (float z in new[] { -2f, 0f, 2f })
        {
            frame.Pole(new Vector3(x, -.08f, z), new Vector3(x, 2.18f, z), .055f);
            frame.Pole(new Vector3(x, 1.72f, z), new Vector3(x * .65f, 2.2f, z), .035f);
        }
        foreach (float x in new[] { -1.25f, 1.25f })
        {
            frame.Pole(new Vector3(x, 2.17f, -2.2f), new Vector3(x, 2.17f, 2.2f), .055f);
            frame.Pole(new Vector3(x * .8f, .57f, -2f), new Vector3(x * .8f, .57f, 2f), .10f);
        }
        frame.Pole(new Vector3(0, 2.85f, -1.7f), new Vector3(0, 2.85f, 1.7f), .06f);
        foreach (float z in new[] { -1.6f, 0f, 1.6f })
        foreach (float side in new[] { -1f, 1f })
            frame.Pole(new Vector3(0, 2.85f, z), new Vector3(side * 1.55f, 2.08f, z), .04f);

        // Overlapping narrow thatch bundles follow the pitched roof.
        var random = new System.Random(319);
        foreach (float side in new[] { -1f, 1f })
        for (int row = 0; row < 4; row++)
        for (int i = 0; i < 83; i++)
        {
            float z = -2.35f + i * 4.7f / 82f;
            float start = row * .37f;
            float end = start + .53f + (float)random.NextDouble() * .10f;
            float y = 2.94f + (float)random.NextDouble() * .018f;
            float width = .028f + (float)random.NextDouble() * .018f;
            roof.Ribbon(new Vector3(side * start, y - start * .49f, z),
                new Vector3(side * end, y - end * .49f, z), width);
        }
        // Close the gable ends with the same layered thatch.
        foreach (float end in new[] { -1f, 1f })
        for (int i = 0; i < 54; i++)
        {
            float x = -1.55f + i * 3.1f / 53f;
            float top = 2.94f - Mathf.Abs(x) * .49f;
            roof.Ribbon(new Vector3(x, top, end * 2.28f),
                new Vector3(x, 2.08f - (float)random.NextDouble() * .06f, end * 2.36f), .04f);
        }
        Mesh frameMesh = frame.Finish("Field shelter bamboo");
        Mesh roofMesh = roof.Finish("Field shelter thatch");
        int index = 0;
        foreach (float side in new[] { -1f, 1f })
        foreach (float z in new[] { 23f, 69f, 115f, 138f })
        {
            var root = new GameObject("Field shelter " + (++index));
            float x = side * 12.1f;
            root.transform.position = new Vector3(x, FieldSurface.HeightAt(x, z), z);
            AddMesh(root.transform, frameMesh, wood, "Bamboo frame");
            AddMesh(root.transform, roofMesh, straw, "Layered thatch");
        }
    }

    static void AddMesh(Transform parent, Mesh mesh, Material material, string name)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.AddComponent<MeshFilter>().sharedMesh = mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial = material;
    }

    sealed class MeshData
    {
        readonly List<Vector3> vertices = new List<Vector3>();
        readonly List<int> triangles = new List<int>();
        public void Disc(Vector3 center, Vector3 normal, float radius)
        {
            Vector3 u = Vector3.Cross(normal, Vector3.up).normalized;
            Vector3 v = Vector3.Cross(normal, u);
            int first = vertices.Count;
            vertices.Add(center);
            for (int i = 0; i < 8; i++)
            {
                float angle = i * Mathf.PI / 4;
                vertices.Add(center + radius * (u * Mathf.Cos(angle) + v * Mathf.Sin(angle)));
                triangles.AddRange(new[] { first, first + 1 + i, first + 1 + (i+1)%8 });
            }
        }
        public void Pole(Vector3 a, Vector3 b, float radius)
        {
            Vector3 axis = (b-a).normalized;
            Vector3 u = Vector3.Cross(axis, Mathf.Abs(axis.y) > .9f ? Vector3.right : Vector3.up).normalized;
            Vector3 v = Vector3.Cross(axis, u);
            int first = vertices.Count;
            for (int ring = 0; ring < 2; ring++)
            for (int i = 0; i < 8; i++)
            {
                float angle = i * Mathf.PI / 4;
                vertices.Add((ring == 0 ? a : b) + radius * (u * Mathf.Cos(angle) + v * Mathf.Sin(angle)));
            }
            for (int i = 0; i < 8; i++)
            {
                int n = (i+1)%8;
                triangles.AddRange(new[] { first+i, first+n, first+8+i, first+n, first+8+n, first+8+i });
            }
        }
        public void Ribbon(Vector3 a, Vector3 b, float width)
        {
            int i = vertices.Count;
            Vector3 across = Mathf.Abs(a.x-b.x) > .01f ? Vector3.forward * width : Vector3.right * width;
            vertices.Add(a-across); vertices.Add(a+across); vertices.Add(b-across); vertices.Add(b+across);
            vertices.Add(a-across); vertices.Add(a+across); vertices.Add(b-across); vertices.Add(b+across);
            triangles.AddRange(new[] { i, i+1, i+2, i+1, i+3, i+2, i+6, i+5, i+4, i+6, i+7, i+5 });
        }
        public Mesh Finish(string name)
        {
            var mesh = new Mesh { name = name };
            mesh.SetVertices(vertices); mesh.SetTriangles(triangles, 0);
            mesh.RecalculateNormals(); mesh.RecalculateBounds();
            return mesh;
        }
    }
}
