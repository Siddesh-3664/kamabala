using UnityEngine;
using System.Linq;

public static class RunnerValidation
{
    public static void Run()
    {
        foreach(float speed in new[]{4f,8f,11f})
        {
            var root=Object.Instantiate(Resources.Load<GameObject>("AnalyticHaggaPairCandidate"));
            try
            {
                var m=root.GetComponent<PrototypePairMotion>();
                m.SetupStance();
                m.jockeyAnimator.Rebind();
                var grip=root.GetComponent<JockeyGripIK>();
                if (!grip.Resolve() || !grip.FitHand(m)) throw new System.Exception("Runner grip mesh mismatch");
                if (RaceRoster.Dress(m,0)!=2 || RaceRoster.Dress(m,1)!=2)
                    throw new System.Exception("Runner garment slots missing");
                foreach(var animal in m.buffaloAnimators) animal.Rebind();
                m.animationRunning=true;
                m.travelSpeed=speed;
                var feet=m.jockeyAnimator.GetComponentsInChildren<Transform>().Where(t=>t.name=="Foot_L" || t.name=="Foot_R").OrderBy(t=>t.name).ToArray();
                if(feet.Length!=2) throw new System.Exception("Missing runner feet.");
                var head=m.jockeyAnimator.GetComponentsInChildren<Transform>().First(t=>t.name=="Head");
                float peak=0, lift=0;
                int samples=0;
                var prev=new Vector3[2];
                var planted=new bool[2];
                for(int frame=0; frame<180; frame++)
                {
                    root.transform.position=new Vector3(-2.1f,0,speed*frame/60f);
                    m.SynchronizeJockey();
                    grip.ApplyGrip();
                    if (grip.HandSpan < .3f || !float.IsFinite(grip.LeadPoint.y))
                        throw new System.Exception("Runner lost grip or counterbalance");
                    if(head.position.y<1.14f || head.position.y>1.95f) throw new System.Exception($"Torso out of range frame={frame} y={head.position.y}");
                    for(int i=0;i<2;i++)
                    {
                        var p=feet[i].position;
                        bool stance=m.RunnerPlanted(i);
                        if(stance && planted[i]) { peak=Mathf.Max(peak,Vector3.Distance(p,prev[i])); samples++; }
                        lift=Mathf.Max(lift,p.y);
                        prev[i]=p;
                        planted[i]=stance;
                    }
                }
                Debug.Log($"RUNNER_TEST speed={speed} samples={samples} peakStep={peak:F4} lift={lift:F3}");
                if(samples<20 || peak>.055f || lift<.20f || !float.IsFinite(peak)) throw new System.Exception("Runner contact regression");
            }
            finally { Object.DestroyImmediate(root); }
        }
    }
}

