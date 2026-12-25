using UnityEngine;
using System.Linq;

public static class GroundValidation
{
    public static void Run()
    {
        foreach(float lane in new[]{-2.1f,2.1f})
            foreach(float phase in new[]{0f,.25f,.5f,.75f}) Check(lane,phase);
    }

    static void Check(float lane, float phase)
    {
        var root=Object.Instantiate(Resources.Load<GameObject>("AnalyticHaggaPairCandidate"));
        root.transform.position=new Vector3(lane,0,0);
        var m=root.GetComponent<PrototypePairMotion>();
        try {
            foreach(var a in m.buffaloAnimators) { a.Rebind(); a.Play("Base Layer.Locomotion",0,phase); a.Update(0); }
            m.jockeyAnimator.Rebind();
            m.SetupStance();
            m.SynchronizeJockey();
            var ik=root.GetComponent<BuffaloHoofContactIK>();
            ik.Initialize(m);
            ik.ApplyContact();
            float peak=0;
            int count=0;
            foreach(var a in m.buffaloAnimators.Append(m.jockeyAnimator))
            {
                bool human=a==m.jockeyAnimator;
                var bones=a.GetComponentsInChildren<Transform>().Where(t=>human?t.name.StartsWith("Foot_"):t.name.EndsWith("_hoof")).ToArray();
                var skin=a.GetComponentsInChildren<SkinnedMeshRenderer>().OrderByDescending(r=>r.sharedMesh.vertexCount).First();
                var mesh=new Mesh();
                skin.BakeMesh(mesh);
                Debug.Log($"GROUND_BOX {skin.name} scale={skin.transform.lossyScale} pos={skin.transform.position} rot={skin.transform.eulerAngles} bounds={mesh.bounds} world={skin.bounds}"); var points=mesh.vertices.Select(v=>skin.transform.position+skin.transform.rotation*v).ToArray();
                if(phase==0 && lane<0)
                {
                    float floor=points.Min(v=>v.y);
                    var back=points.Where(v=>v.z>.12f && v.z<.44f && Mathf.Abs(v.x-a.transform.position.x)<.1f);
                    float height=human ? points.Max(v=>v.y)-floor : back.Max(v=>v.y)-floor;
                    Debug.Log($"SIZE_TEST human={human} height={height:F3} width={points.Max(v=>v.x)-points.Min(v=>v.x):F3} totalLength={points.Max(v=>v.z)-points.Min(v=>v.z):F3}");
                    if(Mathf.Abs(height-(human?1.72f:1.19f))>.045f)
                        throw new System.Exception("Staged height outside the reference range");
                }
                foreach(var b in bones)
                {
                    Debug.Log($"GROUND_RANGE {b.name} {b.position:F3} {points.Min(v=>v.y)}"); var sole=points.Where(v=>Vector2.Distance(new Vector2(v.x,v.z),new Vector2(b.position.x,b.position.z))<.23f).OrderBy(v=>v.y).First();
                    peak=Mathf.Max(peak,Mathf.Abs(sole.y-MudTrackSurface.HeightAt(sole.x,sole.z)));
                    count++;
                    Debug.Log($"GROUND_POINT {b.name} joint={b.position:F3} sole={sole:F3} gap={sole.y-MudTrackSurface.HeightAt(sole.x,sole.z):F3}");
                }
                Debug.Log($"GROUND_MESH {a.name} origin={a.transform.position:F3} min={points.Min(v=>v.y):F3} bones={bones.Length}");
                Object.DestroyImmediate(mesh);
            }
            if(count!=10 || peak>.035f) throw new System.Exception($"GROUND_FAIL count={count} peak={peak}");
            Debug.Log($"GROUND_PASS lane={lane} phase={phase} count={count} peak={peak}");
        } finally { Object.DestroyImmediate(root); }
    }
}





