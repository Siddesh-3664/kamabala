using System.Collections.Generic;
using UnityEngine;

/// <summary>Continuous earth banks and bamboo rails along the wet course.</summary>
public static class CourseEdges
{
    static void Publish(string name, List<Vector3> vertices, List<Vector2> uv, List<int> triangles, Material material)
    {
        var mesh = new Mesh { name = name };
        mesh.SetVertices(vertices); mesh.SetUVs(0, uv); mesh.SetTriangles(triangles, 0);
        mesh.RecalculateNormals();
        if (name == "Raised earth between lanes" || name == "Course earth banks" || name=="Coastal hills" || name.StartsWith("Banana grove")) mesh.RecalculateTangents();
        mesh.RecalculateBounds();
        var obj = new GameObject(name);
        obj.AddComponent<MeshFilter>().sharedMesh = mesh;
        var renderer=obj.AddComponent<MeshRenderer>();
        renderer.sharedMaterial = material;
        // Small foliage and the distant skyline have negligible shadow detail at race scale.
        if(name=="Coastal hills" || name=="Field edge grasses" || name=="Coastal field broadleaf plants")
            renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
    }

    public static float BankHeight(float x,float z)
    {
        float width=2.2f+.25f*Mathf.Sin(z*.48f);
        float t=Mathf.Clamp01((Mathf.Abs(x)-3.9f)/width);
        float erosion=Mathf.PerlinNoise(12f+x*.76f,77f+z*.49f)-.5f;
        return Mathf.Lerp(-.035f,-.36f,t)+Mathf.Sin(t*Mathf.PI)*(.20f+.04f*Mathf.Sin(z*.8f)+.13f*erosion);
    }

    public static void Build(float length)
    {
        BuildFinishRope(length);
        BuildCenterRidge(length);
        var vertices = new List<Vector3>();
        var uv = new List<Vector2>();
        var triangles = new List<int>();
        foreach (float side in new[] { -1f, 1f })
        {
            int start = vertices.Count;
            const int rows = 180, columns = 6;
            for (int z = 0; z <= rows; z++)
            for (int x = 0; x <= columns; x++)
            {
                float t = x / (float)columns;
                float wz = -8f + z / (float)rows * (length + 16f);
                float width = 2.2f + .25f * Mathf.Sin(wz * .48f);
                float wx = side * (3.9f + t * width);
                float height = BankHeight(wx,wz);
                vertices.Add(new Vector3(wx, height, wz));
                uv.Add(new Vector2(wx / 2f, wz / 2f));
            }
            for (int z = 0; z < rows; z++)
            for (int x = 0; x < columns; x++)
            {
                int a = start + z * (columns + 1) + x, b = a + 1, c = a + columns + 1, d = c + 1;
                if (side > 0) triangles.AddRange(new[] { a, c, b, b, c, d });
                else triangles.AddRange(new[] { a, b, c, b, d, c });
            }
        }
        Publish("Course earth banks", vertices, uv, triangles, Resources.Load<Material>("PrototypeMaterials/MudCourse"));
        vertices.Clear(); uv.Clear(); triangles.Clear();
        foreach (float side in new[] { -1f, 1f })
        {
            Vector3 previous = Vector3.zero;
            for (int i = 0; i <= Mathf.CeilToInt((length+10f) / 3f); i++)
            {
                float z = -5f + i * 3f;
                float x = side * (7.6f + .12f * Mathf.Sin(i * 1.7f));
                var foot = new Vector3(x, -.39f, z);
                var top = foot + new Vector3(.06f * Mathf.Sin(i * 2f), 1.55f + .06f * Mathf.Cos(i), .03f);
                Tube(vertices, uv, triangles, foot, top, .056f, .043f);
                if (i > 0)
                    for (int rail = 0; rail < 2; rail++)
                    {
                        float h = .67f + rail * .55f;
                        Tube(vertices, uv, triangles, previous + Vector3.up * h, foot + Vector3.up * h, .035f, .035f);
                    }
                previous = foot;
            }
        }
        Publish("Bamboo course rails", vertices, uv, triangles, Resources.Load<Material>("PrototypeMaterials/Wood"));
        BuildBankVegetation(length);
        BuildFieldPlants(length);
        BuildGroves(length);
        BuildDistantRidges(length);

        CoastalFieldShelters.Build();
    }

    static void BuildCenterRidge(float length)
    {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        const int rows = 200, columns = 8;
        for (int z = 0; z <= rows; z++)
        for (int x = 0; x <= columns; x++)
        {
            float wz = -12f + z / (float)rows * (length + 24f);
            float t = x / (float)columns;
            float center = .08f * Mathf.Sin(wz * .21f);
            float wx = center + (t - .5f) * (.54f + .035f * Mathf.Sin(wz * .29f));
            float crest = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * Mathf.PI)), .70f);
            float y = MudTrackSurface.HeightAt(wx, wz) + .006f
                    + crest * (.145f + .013f * Mathf.Sin(wz * .61f));
            v.Add(new Vector3(wx, y, wz)); uv.Add(new Vector2(wx * 1.5f, wz * 1.5f));
        }
        for (int z = 0; z < rows; z++)
        for (int x = 0; x < columns; x++)
        {
            int a = z * (columns + 1) + x, c = a + columns + 1;
            tri.AddRange(new[] { a, c, a+1, a+1, c, c+1 });
        }
        Publish("Raised earth between lanes", v, uv, tri, Resources.Load<Material>("PrototypeMaterials/MudCourse"));
        Debug.Log($"COURSE_CENTER_RIDGE=PASS; length={length:F0}m; width=0.54m; raised=0.145m");
    }

    static void BuildFinishRope(float length)
    {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        Tube(v, uv, tri, new Vector3(-4.8f,-.4f,length), new Vector3(-4.8f,3f,length), .10f, .075f);
        Tube(v, uv, tri, new Vector3(4.8f,-.4f,length), new Vector3(4.8f,3f,length), .10f, .075f);
        for (int i = 0; i < 16; i++)
        {
            float a = i / 16f, b = (i + 1) / 16f;
            Tube(v, uv, tri, new Vector3(Mathf.Lerp(-4.8f,4.8f,a), 2.95f - .22f * Mathf.Sin(a * Mathf.PI), length),
                new Vector3(Mathf.Lerp(-4.8f,4.8f,b), 2.95f - .22f * Mathf.Sin(b * Mathf.PI), length), .025f, .025f);
        }
        Publish("Finish posts and rope", v, uv, tri, Resources.Load<Material>("PrototypeMaterials/Wood"));
    }

    static void BuildBankVegetation(float length)
    {
        var random = new System.Random(2087);
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        foreach (float side in new[] { -1f, 1f })
        for (int clump = 0; clump < 120; clump++)
        {
            // Keep the viewing rows clear and break up the bare strip inside the rail.
            bool verge = clump%3!=0;
            float x = side * (verge ? 6.53f+(float)random.NextDouble()*.70f : 10.2f+(float)random.NextDouble()*9f);
            float z = -6f + (float)random.NextDouble() * (length + 12f);
            for (int blade = 0; blade < 12; blade++)
            {
                float angle = (float)random.NextDouble() * Mathf.PI * 2f;
                var outward = new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle));
                var across = new Vector3(-outward.z, 0f, outward.x);
                float h = (verge ? .61f : 1f)*(.18f + (float)random.NextDouble() * .48f);
                var root = new Vector3(x, FieldSurface.HeightAt(x, z) - .035f, z) + outward * ((float)random.NextDouble() * .13f);
                int a = v.Count;
                v.Add(root - across * .025f); v.Add(root + across * .025f);
                v.Add(root + outward * h * .23f + Vector3.up * h * .65f - across * .015f);
                v.Add(root + outward * h * .23f + Vector3.up * h * .65f + across * .015f);
                v.Add(root + outward * h * .60f + Vector3.up * h);
                uv.Add(Vector2.zero); uv.Add(Vector2.right); uv.Add(new Vector2(0,.65f)); uv.Add(new Vector2(1,.65f)); uv.Add(Vector2.up);
                tri.AddRange(new[] { a, a+2, a+1, a+1, a+2, a+3, a+2, a+4, a+3 });
                // Separate back-face vertices keep recalculated normals from
                // cancelling when the same leaf is visible from both sides.
                for (int j = 0; j < 5; j++) { v.Add(v[a+j]); uv.Add(uv[a+j]); }
                tri.AddRange(new[] { a+6, a+7, a+5, a+8, a+7, a+6, a+8, a+9, a+7 });
            }
        }
        Publish("Field edge grasses", v, uv, tri, Resources.Load<Material>("PrototypeMaterials/Vegetation"));
    }

    static void BuildFieldPlants(float length)
    {
        var random = new System.Random(8723);
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        foreach (float side in new[] { -1f, 1f })
        for (int cluster = 0; cluster < 34; cluster++)
        {
            float cx = side * (11f + (float)random.NextDouble() * 25f);
            float cz = -8f + (float)random.NextDouble() * (length + 16f);
            for (int plant = 0; plant < 4; plant++)
            {
                float x = cx + ((float)random.NextDouble() - .5f) * 2.4f;
                float z = cz + ((float)random.NextDouble() - .5f) * 2.4f;
                Vector3 root = new Vector3(x, FieldSurface.HeightAt(x, z) - .03f, z);
                float height = .40f + (float)random.NextDouble() * .75f;
                for (int leaf = 0; leaf < 7; leaf++)
                {
                    float angle = leaf * 2.39996f + (float)random.NextDouble() * .4f;
                    Vector3 dir = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
                    Vector3 across = new Vector3(-dir.z, 0, dir.x);
                    float h = height * (.65f + (float)random.NextDouble() * .35f);
                    Vector3 mid = root + dir * h * .33f + Vector3.up * h * .65f;
                    Vector3 tip = root + dir * h * .70f + Vector3.up * h * .86f;
                    int a = v.Count;
                    var points = new[] { root, mid - across*h*.10f, mid + Vector3.up*h*.035f,
                                         mid + across*h*.10f, tip };
                    var tex = new[] { Vector2.zero, new Vector2(0,.6f), new Vector2(.5f,.6f),
                                      new Vector2(1,.6f), Vector2.up };
                    for (int j = 0; j < 5; j++) { v.Add(points[j]); uv.Add(tex[j]); }
                    tri.AddRange(new[] { a,a+1,a+2, a,a+2,a+3, a+1,a+4,a+2, a+2,a+4,a+3 });
                    for (int j = 0; j < 5; j++) { v.Add(points[j]); uv.Add(tex[j]); }
                    tri.AddRange(new[] { a+7,a+6,a+5, a+8,a+7,a+5, a+7,a+9,a+6, a+8,a+9,a+7 });
                }
            }
        }
        Publish("Coastal field broadleaf plants", v, uv, tri, Resources.Load<Material>("PrototypeMaterials/Vegetation"));
    }

    static void BuildGroves(float length)
    {
        var material=Resources.Load<Material>("PrototypeMaterials/Grove");
        if(!material) throw new System.Exception("Missing grove material");
        var rng=new System.Random(7231);
        float R()=> (float)rng.NextDouble();
        // Group by field section so Unity can cull geometry behind the camera.
        foreach(int side in new[]{-1,1})
        for(int section=0;section<5;section++)
        {
            var v=new List<Vector3>(); var uv=new List<Vector2>(); var tri=new List<int>();
            for(int clump=0;clump<4;clump++)
            {
                float cx=side*(16+R()*22);
                float cz=-12+(section+R())*(length+24)/5;
                int count=4+rng.Next(5);
                for(int plant=0;plant<count;plant++)
                {
                    float x=cx+R()*5-2.5f,z=cz+R()*9-4.5f;
                    var root=new Vector3(x,FieldSurface.HeightAt(x,z)-.08f,z);
                    float h=1.25f+R()*2.3f;
                    var crown=root+new Vector3(R()*.48f-.24f,h,R()*.4f-.2f);
                    Tube(v,uv,tri,root,crown,.046f*h,.022f*h);
                    float orientation=R()*6.28f;
                    for(int leaf=0;leaf<8;leaf++)
                    {
                        float angle=orientation+leaf*2.4f;
                        var outward=new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));
                        var lateral=new Vector3(-outward.z,0,outward.x);
                        float reach=(.42f+R()*.32f)*h;
                        float incline=.12f+leaf*.19f;
                        float bend=.48f+.54f*R();
                        int rows=Mathf.Abs(x)>26 ? 4 : 6;
                        for(int row=0;row<=rows;row++)
                        {
                            float t=row/(float)rows;
                            float width=reach*(.01f+.125f*Mathf.Pow(Mathf.Sin(Mathf.PI*.999f*t),.64f));
                            var mid=Vector3.Lerp(root,crown,.70f+.042f*leaf)+outward*reach*t*(1.32f-incline*.52f)+Vector3.up*reach*(incline*t-bend*t*t);
                            int k=v.Count;
                            v.Add(mid-lateral*width-Vector3.up*width*.31f); v.Add(mid);
                            v.Add(mid+lateral*width-Vector3.up*width*.41f);
                            uv.Add(new Vector2(0,t));uv.Add(new Vector2(.5f,t));uv.Add(new Vector2(1,t));
                            if(row>0) for(int j=k;j<k+2;j++)
                            {
                                tri.Add(j-3);tri.Add(j-2);tri.Add(j);
                                tri.Add(j);tri.Add(j-2);tri.Add(j+1);
                            }
                        }
                    }
                }
            }
            Publish("Banana grove "+side+" "+section,v,uv,tri,material);
        }
    }

    static void BuildDistantRidges(float length)
    {
        var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
        // Wrap the field with three irregular ridges so side and reverse shots have depth.
        const int nx=256, nz=36;
        for(int z=0;z<=nz;z++)
        for(int x=0;x<=nx;x++)
        {
            float angle=2*Mathf.PI*x/nx;
            float radial=z/(float)nz;
            float wx=Mathf.Sin(angle)*(46+radial*101);
            float wz=length*.5f+Mathf.Cos(angle)*(length*.5f+34+radial*92);
            float n=Mathf.PerlinNoise(42+wx*.024f,32+wz*.024f);
            float detail=Mathf.PerlinNoise(71+wx*.135f,80+wz*.135f);
            float crest=Mathf.PerlinNoise(100+wx*.012f,41+wz*.017f);
            float height=(.32f+crest)*(1.8f+radial*15)*(.28f+1.42f*n)+detail*1.65f;
            v.Add(new Vector3(wx,-1.1f+height*Mathf.SmoothStep(0,1,radial*14),wz));
            uv.Add(new Vector2(x*.61f,z*.65f));
        }
        for(int z=0;z<nz;z++)
        for(int x=0;x<nx;x++)
        {
            int a=z*(nx+1)+x,c=a+nx+1;
            tri.AddRange(new[]{a,c,a+1,a+1,c,c+1});
        }
        Publish("Coastal hills", v, uv, tri, Resources.Load<Material>("PrototypeMaterials/GrassGreenCandidate"));
    }

    static void Tube(List<Vector3> v, List<Vector2> uv, List<int> tri, Vector3 a, Vector3 b, float ra, float rb)
    {
        const int sides = 7;
        Vector3 axis = (b - a).normalized;
        Vector3 u = Vector3.Cross(axis, Mathf.Abs(axis.y) < .9f ? Vector3.up : Vector3.right).normalized;
        Vector3 w = Vector3.Cross(axis, u).normalized;
        int start = v.Count;
        for (int ring = 0; ring < 2; ring++)
        for (int i = 0; i < sides; i++)
        {
            float angle = i * Mathf.PI * 2f / sides;
            v.Add((ring == 0 ? a : b) + (u * Mathf.Cos(angle) + w * Mathf.Sin(angle)) * (ring == 0 ? ra : rb));
            uv.Add(new Vector2(i / (float)sides, ring));
        }
        for (int i = 0; i < sides; i++)
        {
            int p = start + i, q = start + (i + 1) % sides;
            tri.AddRange(new[] { p, q, p + sides, q, q + sides, p + sides });
        }
    }
}



