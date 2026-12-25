using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;

public static class CrowdBake
{
    const string Folder="Assets/Resources/FieldCrowd/";
    static void Save(Object item,string file)
    {
        var old=AssetDatabase.LoadMainAssetAtPath(Folder+file);
        if(!old) AssetDatabase.CreateAsset(item,Folder+file);
        else {EditorUtility.CopySerialized(item,old);EditorUtility.SetDirty(old);Object.DestroyImmediate(item);}
    }

    public static void Generate()
    {
        if(!AssetDatabase.IsValidFolder("Assets/Resources/FieldCrowd"))
            AssetDatabase.CreateFolder("Assets/Resources","FieldCrowd");
        var shader=Shader.Find("Kambala/Rail spectator");
        if(!shader || ShaderUtil.ShaderHasError(shader)) throw new System.Exception("Crowd shader missing");
        for(int pose=0;pose<4;pose++)
        {
            var root=Object.Instantiate(Resources.Load<GameObject>("PrototypeJockeyCandidate"));
            try
            {
                var skin=root.GetComponentInChildren<SkinnedMeshRenderer>();
                var bones=root.GetComponentsInChildren<Transform>().ToDictionary(t=>t.name);
                if(pose==0) Save(new Material(shader){name="Rail clothing",enableInstancing=true,mainTexture=skin.sharedMaterial.mainTexture},"Fabric.mat");
                var mesh=new Mesh{name="Spectator gesture "+pose};
                skin.BakeMesh(mesh);
                var rot=skin.transform.rotation;
                var points=mesh.vertices.Select(p=>rot*p).ToArray();
                float scale=1.70f/(points.Max(p=>p.y)-points.Min(p=>p.y));
                var origin=new Vector3(0,points.Min(p=>p.y),0);
                var start=points.Select(p=>(p-origin)*scale).ToArray();
                var normals=mesh.normals.Select(n=>rot*n).ToArray();
                // The source shirt shares automatic arm weights. Move the chest and head
                // as a unit so the sleeve and torso keep the original fitted silhouette.
                var t=bones["Chest"];
                t.rotation=Quaternion.Euler(new[]{4f,11f,5f,8f}[pose],pose*7-10,pose%2==0?4:-4)*t.rotation;
                var head=bones["Head"];
                head.rotation=Quaternion.Euler(pose==2?-7:3,pose%2==0?18:-15,0)*head.rotation;
                var other=new Mesh();
                skin.BakeMesh(other);
                var end=other.vertices.Select(p=>(rot*p-origin)*scale).ToArray();
                Object.DestroyImmediate(other);
                // Limit shader interpolation to small watching and leaning motions.
                var delta=new List<Vector3>();
                for(int i=0;i<start.Length;i++)
                {
                    var d=end[i]-start[i];
                    float amount=.54f;
                    start[i]=end[i]-d*amount;
                    delta.Add(d*amount);
                }
                mesh.vertices=start; mesh.normals=normals; mesh.SetUVs(1,delta);
                mesh.RecalculateNormals(); mesh.RecalculateBounds();
                var bounds=mesh.bounds; bounds.Expand(.35f); mesh.bounds=bounds;
                var low=Reduce(mesh,start,delta);
                Save(mesh,"Pose"+pose+".asset");
                Save(low,"Far"+pose+".asset");
            }
            finally { Object.DestroyImmediate(root); }
        }
        AssetDatabase.SaveAssets();
        CrowdValidation.Run();
    }

    static Mesh Reduce(Mesh src,Vector3[] v,List<Vector3> delta)
    {
        var lookup=new Dictionary<(Vector3Int,int,int),int>();
        var positions=new List<Vector3>(); var uvs=new List<Vector2>(); var movement=new List<Vector3>();
        var map=new int[v.Length]; var uv=src.uv;
        for(int i=0;i<v.Length;i++)
        {
            var key=(Vector3Int.RoundToInt(v[i]*20),Mathf.FloorToInt(uv[i].x*10),Mathf.FloorToInt(uv[i].y*10));
            if(!lookup.TryGetValue(key,out int j))
            {
                lookup[key]=j=positions.Count;
                positions.Add(v[i]); uvs.Add(uv[i]); movement.Add(delta[i]);
            }
            map[i]=j;
        }
        var tris=new List<int>(); var indices=src.triangles;
        for(int i=0;i<indices.Length;i+=3)
        {
            int a=map[indices[i]],b=map[indices[i+1]],c=map[indices[i+2]];
            if(a==b || b==c || c==a) continue;
            tris.Add(a); tris.Add(b); tris.Add(c);
        }
        var mesh=new Mesh{name=src.name+" distant"};
        mesh.SetVertices(positions);mesh.SetUVs(0,uvs);mesh.SetUVs(1,movement);mesh.SetTriangles(tris,0);
        mesh.RecalculateNormals();mesh.bounds=src.bounds;
        return mesh;
    }
}
