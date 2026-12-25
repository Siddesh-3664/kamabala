using UnityEngine;
using System.Collections.Generic;

// One root sample per simulation step. Reuse the live animators during playback.
public sealed class RaceTape
{
    public struct Frame { public Vector3 player, rival; public float speed, other; public PairDrive team, opponent; }
    readonly List<Frame> frames = new List<Frame>(1500);
    public float Duration => Mathf.Max(0, frames.Count-1)/60f;
    public void Clear() => frames.Clear();
    public void Add(Vector3 p, Vector3 r, float s, float o,PairDrive team=default,PairDrive opponent=default)
    {
        if(frames.Count < 10801) frames.Add(new Frame { player=p, rival=r, speed=s, other=o,team=team,opponent=opponent });
    }
    public Frame Sample(float time)
    {
        if(frames.Count==0) return default;
        float index=Mathf.Clamp(time*60,0,frames.Count-1);
        int i=(int)index;
        var a=frames[i]; var b=frames[Mathf.Min(i+1,frames.Count-1)];
        float t=index-i;
        return new Frame { player=Vector3.Lerp(a.player,b.player,t), rival=Vector3.Lerp(a.rival,b.rival,t),
            speed=Mathf.Lerp(a.speed,b.speed,t), other=Mathf.Lerp(a.other,b.other,t),team=a.team,opponent=a.opponent };
    }
}

public sealed class RaceView
{
    static readonly Vector3[] offsets = {new(-1.04f,2.42f,-7.05f),new(-4.05f,1.76f,1.72f),
        new(-1.83f,.79f,-5.17f),new(1.9f,4.65f,-7f)};
    static readonly string[] labels={"CHASE","SIDE","LOW","WIDE"};
    public static Vector3 Offset(int i) => offsets[i];
    public int mode;
    public string Label => labels[mode];
    static readonly string[] buttons={"CAM   /   CHASE","CAM   /   SIDE","CAM   /   LOW","CAM   /   WIDE"};
    public string ButtonLabel => buttons[mode];
    Vector3 relative;
    bool snap=true, wasFinish, wasCountdown;
    public void Cut(int i) { mode=i; snap=true; }
    public void Draw(Camera camera,Vector3 root,float speed,float countdown,bool finish)
    {
        // Crossing from the start portrait to the chase view would fly through the team.
        if(finish!=wasFinish || wasCountdown!=(countdown>0)) snap=true;
        wasCountdown=countdown>0;
        wasFinish=finish;
        Vector3 offset=Offset(mode);
        Vector3 aim=new(0,1.04f,-.51f);
        float fov=44+Mathf.SmoothStep(0,7,speed/11);
        if(mode==0) { aim.z=.55f; fov=35+Mathf.SmoothStep(0,4,speed/11); }
        if(mode==3) aim=new(1.9f,1,1);
        if(countdown>0)
        {
            float t=Mathf.SmoothStep(0,1,1-countdown/3);
            aim=new(1.35f,1.03f,-.3f);
            offset=new Vector3(-2.3f+t,1.56f+t*.54f,6.5f-t);
            fov=43;
        }
        if(finish) { offset=new(-3.64f,2.05f,4.05f); aim=new(.42f,1,-.45f); fov=46; }
        float blend=snap ? 1 : 1-Mathf.Exp(-9*Time.deltaTime);
        relative=Vector3.Lerp(relative,offset,blend);
        camera.transform.position=root+relative;
        camera.transform.LookAt(root+aim);
        camera.fieldOfView=Mathf.Lerp(camera.fieldOfView,fov,blend);
        snap=false;
    }
}

