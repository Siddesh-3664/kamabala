using UnityEngine;

/// <summary>Prototype pair motion and imported-candidate animator control.</summary>
[DefaultExecutionOrder(-200)]
public sealed class PrototypePairMotion : MonoBehaviour
{
    public Transform[] legs;
    public Transform[] heads;
    public Transform body;
    public Transform jockey;
    internal DisciplineGear Implement;
    public Animator jockeyAnimator;
    public float phaseOffset;
    public float gaitRate = 7f;
    public float stride = .35f;
    public Animator[] buffaloAnimators = System.Array.Empty<Animator>();
    public bool animationRunning;
    public bool paused;
    public bool synchronizeJockey;
    public bool matchTravelSpeed;
    public float travelSpeed;
    float phase;
    public float StridePhase => runnerPhase;

    // Anatomical left/right are lane positions, independent of prefab child order.
    // x = muscular effort, y = traction loss, z = energy remaining.
    Vector3 targetLeft=new(.5f,0,1), targetRight=new(.5f,0,1);
    internal Vector3 LeftLoad { get; private set; } = new(.5f,0,1);
    internal Vector3 RightLoad { get; private set; } = new(.5f,0,1);
    internal float LeadLoad => .5f*(Traction(LeftLoad)+Traction(RightLoad));
    internal float PullBias => Traction(RightLoad)-Traction(LeftLoad);
    static float Traction(Vector3 load) => load.x*(1-.75f*load.y)*(.72f+.28f*load.z);
    public void SetPull(float leftEffort,float rightEffort,float leftSlip,float rightSlip,float leftEnergy,float rightEnergy)
    {
        targetLeft=new Vector3(Mathf.Clamp01(leftEffort),Mathf.Clamp01(leftSlip),Mathf.Clamp01(leftEnergy));
        targetRight=new Vector3(Mathf.Clamp01(rightEffort),Mathf.Clamp01(rightSlip),Mathf.Clamp01(rightEnergy));
        if(!animationRunning) { LeftLoad=targetLeft; RightLoad=targetRight; }
    }

    readonly Transform[] readyLegs = new Transform[6];
    readonly Quaternion[] readyRotations = new Quaternion[6];

    Transform spine,neck;
    Quaternion baseSpine,baseNeck;
    bool hasTorsoPose;
    Vector3 readyPosition;
    readonly Vector3[] footprints=new Vector3[2];
    readonly bool[] planted=new bool[2];
    float lastZ, runnerPhase;
    public bool RunnerPlanted(int side) => planted[side];
    // Uniform mount scale preserves the head, eyes, skinned mesh and skeleton together.
    public const float AnimalScale=1.23f;
    bool configured;
    public void SetupStance()
    {
        if(configured || !synchronizeJockey || !jockeyAnimator) return;
        configured=true;
        // Correct the imported rig origin using the measured sole clearance.
        foreach(var animator in buffaloAnimators)
        {
            var mount=animator.transform;
            while(mount.parent && mount.parent!=transform) mount=mount.parent;
            if(mount.parent==transform)
            {
                mount.localScale*=AnimalScale;
                var pos=mount.localPosition;
                pos.x=Mathf.Sign(pos.x)*.605f;
                pos.y-=.167f*AnimalScale;
                mount.localPosition=pos;
            }
        }
        var contact=GetComponent<BuffaloHoofContactIK>();
        if(contact) contact.Initialize(this);
        jockey.localPosition-=Vector3.forward*.81f+Vector3.up*.012f;
        readyPosition=jockey.localPosition;
        var skin=jockeyAnimator.GetComponentInChildren<SkinnedMeshRenderer>();
        var bones=skin.bones;
        var bind=skin.sharedMesh.bindposes;
        string[] names = { "UpperLeg_L","LowerLeg_L","Foot_L","UpperLeg_R","LowerLeg_R","Foot_R" };
        foreach(var bone in jockeyAnimator.GetComponentsInChildren<Transform>(true))
        {
            if(bone.name=="Spine") spine=bone;
            if(bone.name=="Neck") neck=bone;
            int i=System.Array.IndexOf(names,bone.name);
            if(i<0) continue;
            readyLegs[i]=bone;
            int child=System.Array.IndexOf(bones,bone);
            int parent=System.Array.IndexOf(bones,bone.parent);
            readyRotations[i]=child>=0 && parent>=0 ? (bind[parent]*bind[child].inverse).rotation : bone.localRotation;
        }
    }

    void Update()
    {
        if (paused)
        {
            SetAnimatorSpeed(0f);
            return;
        }
        float response=1f-Mathf.Exp(-Time.deltaTime*15f);
        LeftLoad=Vector3.Lerp(LeftLoad,targetLeft,response);
        RightLoad=Vector3.Lerp(RightLoad,targetRight,response);
        phase += Time.deltaTime * gaitRate;
        for (int i = 0; legs != null && i < legs.Length; i++)
        {
            float gait = Mathf.Sin(phase + phaseOffset + (i % 2 == 0 ? 0 : Mathf.PI) + (i > 1 ? Mathf.PI : 0));
            legs[i].localRotation = Quaternion.Euler(gait * stride * 55f, 0, 0);
        }
        float bounce = Mathf.Abs(Mathf.Sin(phase * 2f)) * .055f;
        if (body) body.localPosition = new Vector3(body.localPosition.x, .95f + bounce, body.localPosition.z);
        for (int i = 0; heads != null && i < heads.Length; i++) heads[i].localRotation = Quaternion.Euler(Mathf.Sin(phase * 2f + i) * 3f, 0, 0);
        if (jockey && !synchronizeJockey) jockey.localRotation = Quaternion.Euler(Mathf.Sin(phase * 2f) * 5f, 0, Mathf.Sin(phase) * 3f);
        if (buffaloAnimators != null)
        {
            float pace = animationRunning
                ? (matchTravelSpeed ? BuffaloGaitTiming.PaceForSpeed(travelSpeed) : Mathf.InverseLerp(4f, 10f, gaitRate))
                : 0f;
            foreach (Animator animator in buffaloAnimators)
            {
                if (!animator) continue;
                float previousPace = animator.GetFloat("Speed");
                if (pace > previousPace + .28f) animator.SetTrigger("Accelerate");
                else if (pace < previousPace - .32f && previousPace > .16f) animator.SetTrigger("Decelerate");
                animator.SetFloat("Speed", pace, .16f, Time.deltaTime);
                animator.speed = matchTravelSpeed
                    ? BuffaloGaitTiming.PlaybackSpeed(animator.GetFloat("Speed"), travelSpeed)
                    : 1f;
            }
        }
        if (jockeyAnimator && !synchronizeJockey)
        {
            float pace = Mathf.InverseLerp(4f, 10f, gaitRate);
            jockeyAnimator.speed = animationRunning ? Mathf.Lerp(.85f, 1.35f, pace) : .25f;
        }
    }

    void LateUpdate()
    {
        if (synchronizeJockey) SynchronizeJockey();
    }

    public void SynchronizeJockey()
    {
        if (!jockeyAnimator || buffaloAnimators == null || buffaloAnimators.Length == 0 || !buffaloAnimators[0]) return;
        float phase = buffaloAnimators[0].GetCurrentAnimatorStateInfo(0).normalizedTime;
        if(hasTorsoPose) { spine.localRotation=baseSpine; neck.localRotation=baseNeck; }
        jockeyAnimator.speed = 0f;
        jockeyAnimator.Play("Base Layer.Run", 0, Mathf.Repeat(phase + .12f, 1f));
        jockeyAnimator.Update(0f);
        if(!configured) return;
        if(spine && neck)
        {
            baseSpine=spine.localRotation;
            baseNeck=neck.localRotation;
            hasTorsoPose=true;
        }
        float delta=transform.position.z-lastZ;
        lastZ=transform.position.z;
        if(!animationRunning || delta<0 || delta>2.5f)
        {
            runnerPhase=0;
            planted[0]=planted[1]=false;
        }
        float cycle=Mathf.Lerp(1.55f,4.25f,Mathf.Clamp01(travelSpeed/11f));
        if(animationRunning && !paused && delta>0 && delta<=2.5f)
            runnerPhase=Mathf.Repeat(runnerPhase+delta/cycle,1);
        float effort=animationRunning ? Mathf.SmoothStep(0,1,travelSpeed/2.4f) : 0;
        float intensity=Mathf.Clamp01(travelSpeed/11f);
        float duty=.66f/cycle;
        float bounce=Mathf.Cos((runnerPhase-duty*.5f)*4*Mathf.PI);
        // Shift weight toward the planted leg by mid-stance.
        float step=(runnerPhase-duty*.5f)*2f*Mathf.PI;
        float bias=PullBias;
        float lateral=effort*(-.16f-.026f*Mathf.Cos(step)-.035f*bias);
        float brace=LeadLoad*(1f-intensity*.5f);
        bool riding=Implement && Implement.Kind>=2;
        if(riding) lateral=.065f*Implement.Lean;
        jockey.localPosition=readyPosition+Vector3.right*lateral+Vector3.down*effort*(.03f+.019f*bounce+.012f*brace);
        if(riding) jockey.localPosition=new Vector3(lateral,readyPosition.y+.06f-.055f*effort,-1.61f);
        // Counter-rotate against the driving leg, bracing most during pickup.
        float pitch=effort*(5+intensity*3+4*brace+1.5f*bounce);
        float yaw=effort*(4f*Mathf.Sin(step)+5f*bias);
        float lean=effort*(2f*Mathf.Cos(step)+6*bias);
        if(riding) { lean=10*Implement.Lean; pitch=8+effort*10; yaw=7+3*bias; }
        if(spine) spine.rotation=Quaternion.AngleAxis(lean,transform.forward)*
            Quaternion.AngleAxis(yaw,transform.up)*Quaternion.AngleAxis(pitch,transform.right)*spine.rotation;
        if(neck) neck.rotation=Quaternion.AngleAxis(-.72f*lean,transform.forward)*
            Quaternion.AngleAxis(-.76f*yaw,transform.up)*Quaternion.AngleAxis(-pitch*.74f,transform.right)*neck.rotation;
        for(int side=0;side<2;side++)
        {
            int k=side*3;
            var thigh=readyLegs[k]; var shin=readyLegs[k+1]; var foot=readyLegs[k+2];
            if(!thigh || !shin || !foot) continue;
            for(int j=k;j<k+3;j++) readyLegs[j].localRotation=readyRotations[j];
            if(riding)
            {
                planted[side]=true;
                var plantedRotation=foot.rotation;
                var anchor=transform.TransformPoint(side==0 ? new Vector3(-.105f,.195f,-1.75f) :
                    new Vector3(.092f,.254f,-1.46f));
                JockeyGripIK.Solve(thigh,shin,foot,anchor,transform.forward);
                foot.rotation=Quaternion.AngleAxis(-Implement.Lean*7,transform.forward)*plantedRotation;
                continue;
            }
            if(effort<=0) { planted[side]=false; continue; }
            var flat=foot.rotation;
            float t=Mathf.Repeat(runnerPhase+side*.5f,1);
            float swing=Mathf.Clamp01((t-duty)/(1-duty));
            float forward=.33f-t*cycle;
            float lift=0, footPitch=0;
            if(t>=duty)
            {
                // Toe-off, folded recovery, then extension ahead of the hip.
                float arc=Mathf.Sin(swing*Mathf.PI);
                // Match stance velocity at both ends of swing and limit mid-air reach.
                float interval=cycle*(1-duty);
                float bend=swing*(1-swing);
                float recovery=16f*bend*bend;
                forward=-.33f+.66f*Mathf.SmoothStep(0,1,swing)
                    -interval*bend*(1-2*swing)/(1f+6f*bend)-.115f*recovery;
                lift=arc*arc*(.22f+.16f*intensity+.12f*Mathf.Sin(2*Mathf.PI*swing));
                footPitch=arc*arc*(35+27*Mathf.Sin(2*Mathf.PI*swing));
            }
            Vector3 target=transform.TransformPoint(new Vector3(lateral+(side==0 ? -.125f : .125f),0,readyPosition.z+forward));
            target.y=MudTrackSurface.HeightAt(target.x,target.z)+.088f+lift;
            if(t<duty && effort>=.99f)
            {
                if(!planted[side]) footprints[side]=target;
                planted[side]=true;
                target=footprints[side];
            }
            else planted[side]=false;
            JockeyGripIK.Solve(thigh,shin,foot,Vector3.Lerp(foot.position,target,effort),transform.forward);
            foot.rotation=Quaternion.AngleAxis(footPitch*effort,transform.right)*flat;
        }
    }

    void SetAnimatorSpeed(float value)
    {
        if (buffaloAnimators != null)
            foreach (Animator animator in buffaloAnimators) if (animator) animator.speed = value;
        if (jockeyAnimator) jockeyAnimator.speed = value;
    }
}



