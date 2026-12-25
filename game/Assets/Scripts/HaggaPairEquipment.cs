using UnityEngine;

/// <summary>Prototype-only physical Hagga rope pair and jockey lead, built as braided 3D mesh.</summary>
public sealed class HaggaPairEquipment : MonoBehaviour
{
    const int PathSteps = 32;
    const int RadialSides = 6;
    const int StrandCount = 3;
    const float BraidRadius = .006f;
    const float StrandRadius = .0045f;

    [SerializeField] Transform leftHead, rightHead, leftGrip, rightGrip;
    [SerializeField] Material ropeMaterial;
    RopeMesh pairTie, jockeyLead;
    float refreshIn;
    public JockeyGripIK RunnerGrip { get; set; }
    public RacingFit Fit { get; internal set; }

    public int RopeCount => (pairTie != null ? 1 : 0) + (jockeyLead != null ? 1 : 0);
    public int TotalTriangleCount => (pairTie != null ? pairTie.Mesh.triangles.Length / 3 : 0) +
                                     (jockeyLead != null ? jockeyLead.Mesh.triangles.Length / 3 : 0);
    public Mesh PairTieMesh => pairTie != null ? pairTie.Mesh : null;
    public Mesh JockeyLeadMesh => jockeyLead != null ? jockeyLead.Mesh : null;
    public int PersistedRopeMeshCount
    {
        get
        {
            int count = 0;
            foreach (Transform child in GetComponentsInChildren<Transform>(true))
            {
                if (!child.name.StartsWith("Hagga rope ")) continue;
                var filter = child.GetComponent<MeshFilter>();
                if (filter && filter.sharedMesh && filter.sharedMesh.vertexCount > 0) count++;
            }
            return count;
        }
    }

    public void Initialize(Transform buffaloHeadLeft, Transform buffaloHeadRight,
                           Transform jockeyGripLeft, Transform jockeyGripRight, Material material)
    {
        leftHead = buffaloHeadLeft;
        rightHead = buffaloHeadRight;
        leftGrip = jockeyGripLeft;
        rightGrip = jockeyGripRight;
        ropeMaterial = material;
        EnsureRopes();
        RefreshNow();
    }

    public void ApplyTeamStyle()
    {
        var block = new MaterialPropertyBlock();
        block.SetColor("_Color", TeamStyle.Tint);
        foreach (var renderer in GetComponentsInChildren<MeshRenderer>(true))
            if (renderer.name.StartsWith("Hagga rope")) renderer.SetPropertyBlock(block);
    }

    void Awake()
    {
        if (Application.isPlaying)
        {
            if (!leftHead || !rightHead || !leftGrip || !rightGrip) ResolveAnchors();
            if (!ropeMaterial) ropeMaterial = Resources.Load<Material>("PrototypeMaterials/HaggaRope");
            EnsureRopes();
        }
    }

    void OnDestroy()
    {
        Fit?.Dispose();
        if (pairTie != null) pairTie.Dispose();
        if (jockeyLead != null) jockeyLead.Dispose();
    }

    void ResolveAnchors()
    {
        var heads = transform.GetComponentsInChildren<Transform>(true);
        foreach (Transform candidate in heads)
        {
            if (!leftHead && candidate.name == "head") leftHead = candidate;
            else if (leftHead && !rightHead && candidate.name == "head" && candidate != leftHead) rightHead = candidate;
            else if (!leftGrip && candidate.name == "Hand_L") leftGrip = candidate;
            else if (!rightGrip && candidate.name == "Hand_R") rightGrip = candidate;
        }
    }

    void EnsureRopes()
    {
        if (pairTie == null) pairTie = new RopeMesh(transform, "Hagga rope • joins buffalo pair", ropeMaterial);
        if (jockeyLead == null) jockeyLead = new RopeMesh(transform, "Hagga rope • jockey grip lead", ropeMaterial);
    }

    void LateUpdate()
    {
        if (pairTie == null || jockeyLead == null) return;
        if (Fit != null)
        {
            RefreshNow();
            return;
        }
        refreshIn -= Time.deltaTime;
        if (refreshIn > 0f) return;
        refreshIn = 1f / 20f;
        RefreshNow();
    }

    public void RefreshNow()
    {
        if (pairTie == null || jockeyLead == null || !leftHead || !rightHead || !leftGrip || !rightGrip) return;
        Vector3 front = transform.forward;
        Vector3 left = leftHead.position + front * .035f;
        Vector3 right = rightHead.position + front * .035f;
        Vector3 junction = (left + right) * .5f;
        Vector3 hands = RunnerGrip && RunnerGrip.HasGrip ? RunnerGrip.LeadPoint : (leftGrip.position + rightGrip.position) * .5f;
        if (Fit != null)
        {
            Fit.Sample();
            pairTie.Hide();
            junction = Fit.LeadOrigin;
        }
        else pairTie.Update(left, right, .018f);
        jockeyLead.Update(junction, hands, Mathf.Min(Fit?.LeadSag ?? .055f, Vector3.Distance(junction, hands) * .035f));
    }

    /// <summary>Populate test mesh with a continuous three-strand rope and shared braid.</summary>
    public static void PopulateRopeMesh(Mesh target, Vector3 start, Vector3 end, float sag)
    {
        int verticesPerStrand = (PathSteps + 1) * (RadialSides + 1);
        var vertices = new Vector3[verticesPerStrand * StrandCount];
        var uv = new Vector2[vertices.Length];
        var triangles = new int[PathSteps * RadialSides * 6 * StrandCount];
        Fill(vertices, uv, triangles, start, end, sag);
        target.Clear();
        target.vertices = vertices;
        target.uv = uv;
        target.triangles = triangles;
        target.RecalculateNormals();
        target.RecalculateBounds();
    }

    static readonly Vector2[] Circle=BuildCircle();
    static Vector2[] BuildCircle()
    {
        var result=new Vector2[RadialSides+1];
        for(int j=0;j<RadialSides;j++)
        {
            float angle=j*Mathf.PI*2f/RadialSides;
            result[j]=new Vector2(Mathf.Cos(angle),Mathf.Sin(angle));
        }
        result[RadialSides]=result[0];
        return result;
    }
    static void Fill(Vector3[] vertices, Vector2[] uv, int[] triangles, Vector3 start, Vector3 end, float sag, Vector3[] normals=null)
    {
        Vector3 control = (start + end) * .5f + Vector3.down * Mathf.Max(0f, sag);
        float length = Vector3.Distance(start, end);
        float twistTurns = Mathf.Max(3f, length * 8f);
        int ringSize = RadialSides + 1;
        int pathSize = PathSteps + 1;
        int tri = 0;

        for (int strand = 0; strand < StrandCount; strand++)
        {
            int strandOffset = strand * pathSize * ringSize;
            float strandPhase = strand * Mathf.PI * 2f / StrandCount;
            for (int i = 0; i <= PathSteps; i++)
            {
                float t = i / (float)PathSteps;
                float oneMinus = 1f - t;
                Vector3 center = oneMinus * oneMinus * start + 2f * oneMinus * t * control + t * t * end;
                Vector3 tangent = (2f * oneMinus * (control - start) + 2f * t * (end - control)).normalized;
                if (tangent.sqrMagnitude < .0001f) tangent = Vector3.forward;
                Vector3 side = Vector3.Cross(tangent, Vector3.up);
                if (side.sqrMagnitude < .0001f) side = Vector3.Cross(tangent, Vector3.forward);
                side.Normalize();
                Vector3 binormal = Vector3.Cross(tangent, side).normalized;
                float twist = t * twistTurns * Mathf.PI * 2f + strandPhase;
                Vector3 braid = side * Mathf.Cos(twist) + binormal * Mathf.Sin(twist);
                Vector3 strandCenter = center + braid * BraidRadius;
                for (int j = 0; j <= RadialSides; j++)
                {
                    Vector3 radial=side*Circle[j].x+binormal*Circle[j].y;
                    int index = strandOffset + i * ringSize + j;
                    vertices[index] = strandCenter + radial * StrandRadius;
                    if(normals!=null) normals[index]=radial;
                    if(uv==null) continue;
                    uv[index] = new Vector2(t * length * 4f, j / (float)RadialSides);
                    if (i == PathSteps || j == RadialSides) continue;
                    int a = index, b = index + 1, c = index + ringSize, d = c + 1;
                    triangles[tri++] = a; triangles[tri++] = b; triangles[tri++] = c;
                    triangles[tri++] = b; triangles[tri++] = d; triangles[tri++] = c;
                }
            }
        }
    }

    sealed class RopeMesh
    {
        public Mesh Mesh { get; }
        readonly Vector3[] vertices, normals;
        readonly Vector2[] uv;
        readonly int[] triangles;
        readonly Transform owner;
        readonly MeshFilter filter;

        public RopeMesh(Transform parent, string objectName, Material material)
        {
            owner = parent;
            Transform existing = parent.Find(objectName);
            GameObject go;
            if (existing)
            {
                go = existing.gameObject;
                filter = go.GetComponent<MeshFilter>();
                if (!filter) filter = go.AddComponent<MeshFilter>();
                var existingRenderer = go.GetComponent<MeshRenderer>();
                if (!existingRenderer) existingRenderer = go.AddComponent<MeshRenderer>();
                existingRenderer.sharedMaterial = material;
                Mesh = filter.sharedMesh ? Object.Instantiate(filter.sharedMesh) : new Mesh { name = objectName.Replace(' ', '_') };
                Mesh.name = objectName.Replace(' ', '_');
                filter.sharedMesh = Mesh;
            }
            else
            {
                go = new GameObject(objectName);
                go.transform.SetParent(parent, false);
                filter = go.AddComponent<MeshFilter>();
                var renderer = go.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = material;
                Mesh = new Mesh { name = objectName.Replace(' ', '_') };
                filter.sharedMesh = Mesh;
            }
            Mesh.MarkDynamic();
            int vertexCount = (PathSteps + 1) * (RadialSides + 1) * StrandCount;
            normals = new Vector3[vertexCount];
            vertices = Mesh.vertexCount == vertexCount ? Mesh.vertices : new Vector3[vertexCount];
            uv = Mesh.uv.Length == vertexCount ? Mesh.uv : new Vector2[vertexCount];
            triangles = Mesh.triangles.Length == PathSteps * RadialSides * 6 * StrandCount ? Mesh.triangles : new int[PathSteps * RadialSides * 6 * StrandCount];
            // Triangle indices are the same on each refresh, initialize once with a straight test span.
            Fill(vertices, uv, triangles, Vector3.zero, Vector3.forward, 0f);
            if (Mesh.vertexCount != vertexCount || Mesh.triangles.Length != triangles.Length)
            {
                Mesh.vertices = vertices;
                Mesh.uv = uv;
                Mesh.triangles = triangles;
                Mesh.RecalculateNormals();
                Mesh.RecalculateBounds();
            }
            filter.sharedMesh = Mesh;
        }

        public void Hide()
        {
            if (filter.gameObject.activeSelf) filter.gameObject.SetActive(false);
        }

        public void Update(Vector3 start, Vector3 end, float sag)
        {
            Fill(vertices, null, null, owner.InverseTransformPoint(start), owner.InverseTransformPoint(end), sag, normals);
            Mesh.vertices = vertices;
            Mesh.normals = normals;
            Mesh.RecalculateBounds();
        }

        public void Dispose()
        {
            if (!Mesh) return;
            if (Application.isPlaying) Object.Destroy(Mesh);
            else Object.DestroyImmediate(Mesh);
        }
    }
}
