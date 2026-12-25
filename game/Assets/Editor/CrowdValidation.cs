using UnityEngine;
using System.Linq;

public static class CrowdValidation
{
    public static void Run()
    {
        var crowd=FieldCrowd.Build(150);
        try
        {
            var groups=crowd.GetComponentsInChildren<LODGroup>();
            if(groups.Length!=192) throw new System.Exception("Crowd outside design budget");
            var stands=crowd.GetComponentsInChildren<MeshFilter>().Where(f=>f.name=="Covered rail").ToArray();
            if(stands.Length!=16 || stands.Select(f=>f.sharedMesh).Distinct().Count()!=1 ||
                stands.Any(f=>Mathf.Abs(f.transform.position.x)<7.7f || f.sharedMesh.vertexCount>5000))
                throw new System.Exception("Pavilion layout or mesh sharing failed");
            var detailed=groups.Where(g=>g.GetLODs()[0].renderers[0].shadowCastingMode==UnityEngine.Rendering.ShadowCastingMode.On).ToArray();
            if(detailed.Length!=64) throw new System.Exception("Crowd shadow budget exceeded");
            var meshes=detailed.Select(g=>g.GetLODs()[0].renderers[0].GetComponent<MeshFilter>().sharedMesh).Distinct().ToArray();
            if(meshes.Length<3) throw new System.Exception("Insufficient crowd pose variety");
            foreach(var mesh in meshes)
            {
                var v=mesh.vertices;
                var delta=new System.Collections.Generic.List<Vector3>();
                mesh.GetUVs(1,delta);
                for(int i=0;i<v.Length;i++)
                    if(Mathf.Abs(v[i].x)>.51f || Mathf.Abs(v[i].z)>.55f || delta[i].magnitude>.22f)
                        throw new System.Exception($"Crowd pose exceeds fitted envelope: {mesh.name} {v[i]} {delta[i]}");
            }
            foreach(var g in groups)
            {
                var lod=g.GetLODs();
                if (lod.Length != 2 || lod[0].renderers.Length != 2 || lod[1].renderers.Length != 1)
                    throw new System.Exception("Rear spectators must be limited to the near tier");
                var rear = lod[0].renderers[1];
                var pos = rear.transform.position;
                if (Mathf.Abs(pos.x) < Mathf.Abs(g.transform.position.x) + .6f ||
                    Mathf.Abs(pos.y - FieldSurface.HeightAt(pos.x,pos.z)) > .01f ||
                    rear.shadowCastingMode != UnityEngine.Rendering.ShadowCastingMode.Off)
                    throw new System.Exception("Rear spectator placement or shadow budget failed");
                var a=lod[0].renderers[0]; var b=lod[1].renderers[0];
                var hi=a.GetComponent<MeshFilter>().sharedMesh;
                var lo=b.GetComponent<MeshFilter>().sharedMesh;
                bool expensive=a.shadowCastingMode==UnityEngine.Rendering.ShadowCastingMode.On;
                if((expensive ? lo.triangles.Length>=hi.triangles.Length*.5f : hi!=lo) ||
                    lo.triangles.Length<300 || hi.uv2.Length!=hi.vertexCount ||
                    g.transform.localScale.y<.91f || g.transform.localScale.y>1.13f ||
                    Mathf.Abs(g.transform.position.x)<8 || !a.sharedMaterial || !a.sharedMaterial.mainTexture || !a.sharedMaterial.enableInstancing)
                    throw new System.Exception("Spectator asset or layout check failed");
            }
            Debug.Log($"CROWD_TEST count={groups.Length} poses={meshes.Length} triangles={meshes[0].triangles.Length/3} distant={detailed[0].GetLODs()[1].renderers[0].GetComponent<MeshFilter>().sharedMesh.triangles.Length/3}");
        }
        finally { Object.DestroyImmediate(crowd); }
    }
}
