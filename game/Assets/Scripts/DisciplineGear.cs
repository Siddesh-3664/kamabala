using UnityEngine;

// One reusable implement per pair. The shaft tracks the animated yoke.
[DefaultExecutionOrder(350)]
public sealed class DisciplineGear : MonoBehaviour
{
    public int Kind { get; private set; }
    public float Lean { get; private set; }
    Transform rig, shaft, plough, board, vents;
    HaggaPairEquipment harness;
    PrototypePairMotion motion;
    ParticleSystem jets;
    float speed, height, carry;
    Material wood, binding;

    public static DisciplineGear Attach(Transform pair,int discipline)
    {
        if(!pair) return null;
        var gear=pair.GetComponent<DisciplineGear>();
        if(!gear) gear=pair.gameObject.AddComponent<DisciplineGear>();
        gear.motion=pair.GetComponent<PrototypePairMotion>();
        if(gear.motion) gear.motion.Implement=gear;
        int next=Mathf.Clamp(discipline,0,3);
        if(next==gear.Kind) return gear;
        gear.Kind=next;
        gear.Lean=gear.speed=gear.height=gear.carry=0;
        if(!gear.rig) gear.Build();
        gear.rig.gameObject.SetActive(next!=0);
        gear.plough.gameObject.SetActive(next==1);
        gear.board.gameObject.SetActive(next>=2);
        gear.vents.gameObject.SetActive(next==3);
        if(gear.jets) gear.jets.Clear();
        return gear;
    }
    public void Drive(float speed,float balance,float sprayHeight)
    {
        this.speed=Mathf.Max(0,speed);
        Lean=Mathf.Clamp(balance,-1,1);
        height=Mathf.Clamp(sprayHeight,0,4);
    }
    Transform Group(Transform parent,string label)
    {
        var t=new GameObject(label).transform;
        t.SetParent(parent,false);
        return t;
    }
    Transform Timber(Transform parent,string label,Vector3 at,Vector3 size,Material surface,float tilt=0)
    {
        var obj=GameObject.CreatePrimitive(PrimitiveType.Cube);
        obj.name=label;
        var col=obj.GetComponent<Collider>();
        col.enabled=false;
        Destroy(col);
        obj.GetComponent<MeshRenderer>().sharedMaterial=surface;
        var t=obj.transform;
        t.SetParent(parent,false);
        t.localPosition=at;
        t.localScale=size;
        t.localRotation=Quaternion.Euler(tilt,0,0);
        return t;
    }
    void Build()
    {
        harness=GetComponent<HaggaPairEquipment>();
        wood=Resources.Load<Material>("PrototypeMaterials/Wood");
        binding=Resources.Load<Material>("PrototypeMaterials/HaggaRope");
        rig=Group(transform,"Race implement");
        shaft=Timber(rig,"Tow beam",Vector3.zero,Vector3.one,wood);
        plough=Group(rig,"Negilu");
        Timber(plough,"Runner",new(0,.04f,-1.39f),new(.11f,.095f,.68f),wood,-8);
        Timber(plough,"Hand stave",new(0,.55f,-1.35f),new(.064f,1.04f,.07f),wood,-5);
        Timber(plough,"Grip",new(0,1.06f,-1.395f),new(.29f,.052f,.056f),binding);
        board=Group(rig,"Halage");
        board.localPosition=new(0,.065f,-1.73f);
        Timber(board,"Foot plank",Vector3.zero,new(.94f,.085f,.42f),wood);
        Timber(board,"Raised lip",new(0,.025f,.245f),new(.94f,.066f,.12f),wood,-24);
        Timber(board,"Forward rest",new(0,.07f,.28f),new(.34f,.062f,.13f),wood);
        vents=Group(board,"Kane outlets");
        for(int s=-1;s<=1;s+=2)
        {
            Timber(board,"Lashing",new(.216f*s,0,0),new(.035f,.093f,.424f),binding);
            Timber(vents,"Scoop",new(.32f*s,.055f,0),new(.13f,.065f,.26f),wood,28);
        }
        jets=Group(vents,"Board spray").gameObject.AddComponent<ParticleSystem>();
        jets.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var main=jets.main;
        main.playOnAwake=false;
        main.simulationSpace=ParticleSystemSimulationSpace.World;
        main.maxParticles=480;
        main.gravityModifier=1;
        var emission=jets.emission; emission.enabled=false;
        var shape=jets.shape; shape.enabled=false;
        var r=jets.GetComponent<ParticleSystemRenderer>();
        r.sharedMaterial=BuffaloHoofSplashEmitter.WakeMaterial() ?? Resources.Load<Material>("PrototypeMaterials/WaterDroplet");
        r.renderMode=ParticleSystemRenderMode.Stretch;
        r.velocityScale=.014f;
        r.lengthScale=1.4f;
    }
    void LateUpdate()
    {
        if(!rig || Kind==0) return;
        var from=harness && harness.Fit!=null ? harness.Fit.LeadOrigin : transform.TransformPoint(new Vector3(0,1.32f,.68f));
        var to=transform.TransformPoint(new Vector3(0,.095f,Kind==1?-1.35f:-1.73f));
        shaft.position=(from+to)*.5f;
        shaft.rotation=Quaternion.LookRotation(from-to,transform.up);
        shaft.localScale=new(.075f,.084f,Vector3.Distance(from,to));
        board.localRotation=Quaternion.Euler(0,0,-Lean*7);
        if(Kind!=3) return;
        bool freeze=motion && motion.paused;
        if(freeze) { if(jets.isPlaying) jets.Pause(); return; }
        if(!jets.isPlaying) jets.Play();
        if(speed<1 || height<.1f) return;
        carry+=Mathf.Min(Time.deltaTime,.075f)*Mathf.Min(165,16*speed);
        float vy=Mathf.Sqrt(19.62f*height);
        for(;carry>=1;carry--)
        for(int s=-1;s<=1;s+=2)
        {
            float wave=Mathf.Sin((transform.position.z+carry)*41+s);
            jets.Emit(new ParticleSystem.EmitParams {
                position=board.TransformPoint(new Vector3(.32f*s,.08f,.05f*wave)),
                velocity=new Vector3(s*(.3f+.24f*wave)+Lean*.8f,vy*(.91f+.09f*wave),.54f+.38f*wave),
                startLifetime=vy*.21f,startSize=.11f+.042f*wave,
                startColor=new Color(.85f,.7f,.48f,.87f)
            },1);
        }
    }
}
