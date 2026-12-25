using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public static class HoofTravelValidation
{
    public static void Run()
    {
        foreach(float speed in new[]{6f,7.5f,9f,10.5f,11.5f}) Check(speed);
    }

    static void Check(float speed)
    {
        var root=Object.Instantiate(Resources.Load<GameObject>("AnalyticHaggaPairCandidate"));
        var mesh=new Mesh();
        try
        {
            var pair=root.GetComponent<PrototypePairMotion>();
            pair.SetupStance();
            pair.animationRunning=true;
            pair.travelSpeed=speed;
            var ik=root.GetComponent<BuffaloHoofContactIK>();
            ik.Initialize(pair);
            float pace=BuffaloGaitTiming.PaceForSpeed(speed);
            var a=pair.buffaloAnimators[0];
            var skin=a.GetComponentsInChildren<SkinnedMeshRenderer>().OrderByDescending(r=>r.sharedMesh.vertexCount).First();
            a.Rebind();
            a.SetFloat("Speed",pace);
            a.Play("Base Layer.Locomotion",0,0);
            a.Update(0);
            float rate=BuffaloGaitTiming.PlaybackSpeed(pace,speed);
            var markers=BuffaloContactSchedule.ForClip(pace<.85f?"Run_Gallop":"Sprint_Gallop");
            var feet=markers.Select(m=>a.GetComponentsInChildren<Transform>().First(t=>t.name==m.HoofBone)).ToArray();
            var last=new Vector3[4];
            var active=new bool[4];
            var slides=new List<float>();
            var gaps=new List<float>();
            var vertices=new List<Vector3>();
            for(int frame=0;frame<120;frame++)
            {
                root.transform.position=new Vector3(-2.1f,0,speed*frame/60);
                a.Update(rate/60);
                ik.ApplyContact();
                float phase=a.GetCurrentAnimatorStateInfo(0).normalizedTime;
                if(frame%4==0) {skin.BakeMesh(mesh); mesh.GetVertices(vertices);}
                for(int i=0;i<4;i++)
                {
                    float t=Mathf.Repeat(phase-markers[i].NormalizedTime,1);
                    bool down=t>.04f && t<(pace<.85f?.38f:.30f);
                    var pos=feet[i].position;
                    if(down && active[i]) slides.Add(Vector3.Distance(pos,last[i])*60);
                    if(down && frame%4==0)
                    {
                        float min=float.PositiveInfinity;
                        var origin=skin.transform.position; var rotation=skin.transform.rotation;
                        foreach(var v in vertices)
                        {
                            var p=origin+rotation*v;
                            if((p-pos).sqrMagnitude<.04f) min=Mathf.Min(min,p.y-MudTrackSurface.HeightAt(p.x,p.z));
                        }
                        gaps.Add(Mathf.Abs(min));
                    }
                    last[i]=pos; active[i]=down;
                }
            }
            if(slides.Count<60 || gaps.Count<15) throw new System.Exception("Insufficient stance coverage");
            slides.Sort(); gaps.Sort();
            Debug.Log($"HOOF_TEST speed={speed} count={slides.Count} mean={slides.Average():F3} p95={slides[(int)(slides.Count*.95f)]:F3} max={slides.Last():F3} gap95={gaps[(int)(gaps.Count*.95f)]:F3}");
            if(!float.IsFinite(slides.Last()) || !float.IsFinite(gaps.Last()) || slides.Average()>.1f ||
                slides[(int)(slides.Count*.95f)]>.4f || gaps[(int)(gaps.Count*.95f)]>.035f)
                throw new System.Exception("Steady gait contact regression");
        }
        finally { Object.DestroyImmediate(mesh); Object.DestroyImmediate(root); }
    }
}

