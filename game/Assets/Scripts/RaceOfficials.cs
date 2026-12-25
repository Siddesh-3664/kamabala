using UnityEngine;
using UnityEngine.Rendering;

/// <summary>One venue layout. Lamp colours are game cues, not a claim about official signalling.</summary>
public sealed class RaceOfficials : MonoBehaviour
{
    [SerializeField] Transform[] judges=new Transform[5];
    [SerializeField] MeshRenderer[] lights=new MeshRenderer[4];
    [SerializeField] Transform[] arms=new Transform[4];
    [SerializeField] MeshRenderer[] signals=new MeshRenderer[2];
    Material red;
    Material uniform,amber,green,dark;
    float length;
    public int Count { get; private set; }
    int lastDarkMask=-1;
    public int LitMask { get; private set; } = -1;

    public void Build(float distance)
    {
        length=distance;
        var actor=Resources.Load<GameObject>("LineJudge");
        var cloth=Resources.Load<Shader>("JudgeCloth");
        var fabric=Resources.Load<Material>("FieldCrowd/Fabric");
        var wood=Resources.Load<Material>("PrototypeMaterials/Wood");
        if(!actor || !cloth || !fabric || !wood) throw new System.Exception("Official or timing gate resource missing");
        uniform=new Material(cloth){mainTexture=fabric.mainTexture,enableInstancing=true};
        dark=new Material(wood){color=new Color(.085f,.095f,.10f)};
        amber=Lens(wood,new Color(1f,.51f,.045f));
        green=Lens(wood,new Color(.06f,1f,.39f));
        red=Lens(wood,new Color(.95f,.045f,.022f));
        BuildStart();
        for(int i=0;i<5;i++)
        {
            float x=i==1 || i==4 ? 5.05f : -5.05f;
            float z=i==2 ? 1.3f : i<3 ? -1.25f : length-.9f;
            var pivot=new GameObject(i<3 ? "Start judge" : "Finish judge").transform;
            pivot.SetParent(transform,false);
            pivot.position=new Vector3(x,CourseEdges.BankHeight(x,z),z);
            pivot.localScale=new Vector3(1+(i%3-1)*.072f,.97f+.018f*i,1);
            var body=Instantiate(actor,pivot,false);
            foreach(var renderer in body.GetComponentsInChildren<MeshRenderer>(true))
            {
                renderer.sharedMaterial=uniform;
                var props=new MaterialPropertyBlock();
                props.SetColor("_Shirt",i%3==0 ? new Color(.54f,.74f,.78f) :
                    i%3==1 ? new Color(.86f,.81f,.74f) : Color.white);
                renderer.SetPropertyBlock(props);
                renderer.shadowCastingMode=ShadowCastingMode.Off;
            }
            judges[i]=pivot;
            Count++;
        }
        for(int i=0;i<4;i++)
        {
            float x=i%2==0 ? -4.35f : 4.35f;
            float z=i<2 ? 0 : length;
            var origin=new Vector3(x,CourseEdges.BankHeight(x,z),z);
            Part(PrimitiveType.Cylinder,"Sensor post",origin+Vector3.up*.64f,new Vector3(.054f,.68f,.054f),dark);
            Part(PrimitiveType.Cube,"Timing unit",origin+Vector3.up*1.28f,new Vector3(.16f,.23f,.16f),dark);
            lights[i]=Part(PrimitiveType.Sphere,"Timing light",origin+Vector3.up*1.435f,new Vector3(.15f,.122f,.15f),amber).GetComponent<MeshRenderer>();
        }
        UpdateRace(null,0,0,false,false,false,false);
    }
    // Venue variant inspired by the 2024 suspension gate pilot. Two leaves per lane.
    void BuildStart()
    {
        for(int i=0;i<4;i++)
        {
            int lane=i/2, direction=i%2==0?1:-1;
            float x=(lane==0?-2.1f:2.1f)-direction*1.98f;
            var pivot=new Vector3(x,.92f,2.45f);
            Part(PrimitiveType.Cylinder,"Gate support",new Vector3(x,1.04f,2.45f),new Vector3(.09f,1.08f,.09f),dark);
            var arm=new GameObject("Suspension arm").transform;
            arms[i]=arm;
            arm.SetParent(transform,false);
            arm.position=pivot;
            Part(PrimitiveType.Cube,"Gate rail",pivot+Vector3.right*direction*.96f,
                new Vector3(1.92f,.064f,.06f),dark).SetParent(arm,true);
            for(int j=0;j<3;j++)
                Part(PrimitiveType.Cube,"Gate marking",pivot+Vector3.right*direction*(.38f+j*.64f),
                    new Vector3(.32f,.067f,.064f),amber).SetParent(arm,true);
            if(i==0 || i==3)
            {
                Part(PrimitiveType.Cube,"Signal housing",new Vector3(x,2.09f,2.45f),new Vector3(.24f,.3f,.16f),dark);
                signals[lane]=Part(PrimitiveType.Sphere,"Starter signal",new Vector3(x,2.09f,2.45f),
                    new Vector3(.17f,.17f,.20f),red).GetComponent<MeshRenderer>();
            }
        }
    }
    Transform Part(PrimitiveType type,string label,Vector3 at,Vector3 scale,Material material)
    {
        var obj=GameObject.CreatePrimitive(type);
        obj.name=label;
        obj.transform.SetParent(transform,false);
        obj.transform.position=at;
        obj.transform.localScale=scale;
        var collider=obj.GetComponent<Collider>();
        if(collider) { collider.enabled=false; Release(collider); }
        var r=obj.GetComponent<MeshRenderer>();
        r.sharedMaterial=material;
        r.shadowCastingMode=ShadowCastingMode.Off;
        return obj.transform;
    }
    static Material Lens(Material source,Color color)
    {
        var m=new Material(source){color=color};
        m.EnableKeyword("_EMISSION");
        m.SetColor("_EmissionColor",color*1.6f);
        return m;
    }
    public void Night(bool night) { if(uniform) uniform.SetFloat("_Night",night ? 1f : 0f); }
    public void UpdateRace(RaceStateMachine flow,float player,float rival,bool solo,bool playerDone,bool rivalDone,bool replay)
    {
        if(flow!=null && flow.Phase==RaceStateMachine.RacePhase.Paused && !replay) return;
        bool live=replay || flow!=null && (flow.Phase==RaceStateMachine.RacePhase.Running || flow.Phase==RaceStateMachine.RacePhase.Finished);
        float lift=replay?1:live?Mathf.SmoothStep(0,1,flow.Elapsed/.32f):0;
        for(int i=0;i<arms.Length;i++)
            if(arms[i]) arms[i].localRotation=Quaternion.Euler(0,0,(i%2==0?89:-89)*(solo && i>=2?0:lift));
        for(int i=0;i<signals.Length;i++)
        {
            var color=solo && i==1?dark:live?green:flow!=null && flow.CountdownRemaining<=1?amber:red;
            if(signals[i] && signals[i].sharedMaterial!=color) signals[i].sharedMaterial=color;
        }
        int mask=RaceCalls.SignalMask(live,solo,playerDone,rivalDone);
        int darkMask=solo ? 14 : 12;
        bool hold=!live && (flow==null || flow.CountdownRemaining>1);
        if(hold) darkMask|=16;
        if(mask!=LitMask || lastDarkMask!=darkMask)
        {
            for(int i=0;i<lights.Length;i++)
                if(lights[i]) lights[i].sharedMaterial=(mask&(1<<i))!=0 ? green :
                    (darkMask&(1<<i))!=0 ? dark : hold ? red : amber;
            LitMask=mask;
            lastDarkMask=darkMask;
        }
        for(int i=0;i<judges.Length;i++)
        {
            var j=judges[i];
            if(!j) continue;
            bool start=i<3;
            float z=start ? 0 : length;
            float near=solo || j.position.x<0 ? player : rival;
            float look=Mathf.Clamp(near,z-4,z+4);
            var direction=new Vector3((solo || j.position.x<0 ? -2.1f : 2.1f)-j.position.x,0,look-j.position.z);
            j.rotation=Quaternion.LookRotation(direction);
        }
    }
    static void Release(Object item)
    {
        if(!item) return;
        if(Application.isPlaying) Destroy(item); else DestroyImmediate(item);
    }
    void OnDestroy() {Release(uniform);Release(amber);Release(green);Release(red);Release(dark);}
}
