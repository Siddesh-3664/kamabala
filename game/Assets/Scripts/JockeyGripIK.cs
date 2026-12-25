using UnityEngine;

/// <summary>Bring the animated hands onto the shared lead grip after animation.</summary>
[DefaultExecutionOrder(-100)]
public sealed class JockeyGripIK : MonoBehaviour
{
    [SerializeField] Animator jockeyAnimator;
    Transform upperLeft, lowerLeft, handLeft, upperRight, lowerRight, handRight;

    PrototypePairMotion motion;
    Vector3 gripLocal;
    public Vector3 LeadPoint => handLeft.TransformPoint(gripLocal);

    public bool FitHand(PrototypePairMotion pair)
    {
        if(motion) return true;
        if(!Resolve()) return false;
        var model=Resources.Load<GameObject>("RunnerGrip");
        if(!model) return false;
        var source=model.GetComponentInChildren<SkinnedMeshRenderer>(true);
        var live=jockeyAnimator.GetComponentInChildren<SkinnedMeshRenderer>(true);
        if(!source || !live || source.sharedMesh.subMeshCount!=live.sharedMesh.subMeshCount) return false;
        var oldBones=live.bones;
        var newBones=source.bones;
        var rest=source.sharedMesh.bindposes;
        var oldRest=live.sharedMesh.bindposes;
        int hand=-1;
        for(int i=0;i<newBones.Length;i++)
        {
            int j=System.Array.FindIndex(oldBones,b=>b && b.name==newBones[i].name);
            if(j<0) return false;
            for(int k=0;k<16;k++) if(Mathf.Abs(rest[i][k]-oldRest[j][k])>.002f) return false;
            newBones[i]=oldBones[j];
            if(newBones[i]==handLeft) hand=i;
        }
        if(hand<0) return false;
        // Measured grip centre from the Blender rest hand. FBX mirrors X.
        Vector3 along=new Vector3(.23f,-.77f,-.60f).normalized;
        Vector3 inward=Vector3.ProjectOnPlane(new Vector3(-.88f,-.34f,.1f),along).normalized;
        Vector3 offset=.072f*along+.026f*inward;
        offset.x=-offset.x;
        gripLocal=rest[hand].MultiplyVector(offset/live.transform.lossyScale.x);
        live.sharedMesh=source.sharedMesh;
        live.bones=newBones;
        motion=pair;
        return true;
    }

    public bool HasGrip => motion && handLeft;
    public bool Resolve()
    {
        if (!jockeyAnimator) return false;
        foreach (var bone in jockeyAnimator.GetComponentsInChildren<Transform>(true))
        {
            switch (bone.name)
            {
                case "UpperArm_L": upperLeft = bone; break;
                case "Forearm_L": lowerLeft = bone; break;
                case "Hand_L": handLeft = bone; break;
                case "UpperArm_R": upperRight = bone; break;
                case "Forearm_R": lowerRight = bone; break;
                case "Hand_R": handRight = bone; break;
            }
        }
        return upperLeft && lowerLeft && handLeft && upperRight && lowerRight && handRight;
    }

    public void Initialize(Animator animator)
    {
        jockeyAnimator = animator;
        if (!Resolve()) throw new System.InvalidOperationException("Jockey arm bones are missing.");
    }

    void Awake() { Resolve(); }

    public float HandSpan => handLeft && handRight ? Vector3.Distance(handLeft.position, handRight.position) : -1f;

    void LateUpdate() => ApplyGrip();

    public void ApplyGrip()
    {
        if (!handLeft || !handRight) return;
        if(motion)
        {
            float effort=motion.animationRunning ? Mathf.SmoothStep(0,1,motion.travelSpeed/3f) : 0;
            float phase=motion.StridePhase*2*Mathf.PI;
            Vector3 outward=Vector3.Dot(upperRight.position-upperLeft.position,transform.right)>0 ? transform.right : -transform.right;
            // Extend under load, then absorb the landing at the elbow.
            float pull=effort*(.5f+.5f*Mathf.Cos(2f*phase-1f));
            float bias=motion.PullBias*effort;
            Vector3 lead=upperLeft.position+outward*(.12f+.052f*bias)+transform.forward*(.319f+.046f*effort-.018f*pull+.034f*motion.LeadLoad*effort)
                -Vector3.up*(.275f-.022f*effort-.014f*pull);
            // A bent, swinging free arm opens farther when the pair pulls unevenly.
            Vector3 free=upperRight.position+outward*(.075f+.084f*effort+.125f*Mathf.Abs(bias))
                +transform.forward*effort*(.015f+.255f*Mathf.Cos(phase-.5f))
                -Vector3.up*(.4f-effort*(.116f+.074f*Mathf.Sin(phase)));
            if(motion.Implement && motion.Implement.Kind==1)
                free=motion.transform.TransformPoint(new Vector3(0,1.10f,-1.44f))+outward*.078f;
            else if(motion.Implement && motion.Implement.Kind>=2)
                free=upperRight.position+outward*(.36f+.08f*Mathf.Abs(motion.Implement.Lean))
                    -transform.forward*.11f-Vector3.up*(.15f+.055f*motion.Implement.Lean);
            Solve(upperLeft,lowerLeft,handLeft,lead,-Vector3.up-outward*.3f);
            Solve(upperRight,lowerRight,handRight,free,-Vector3.up-transform.forward*.3f);
            return;
        }
        Vector3 center = (upperLeft.position + upperRight.position) * .5f
            + transform.forward * .31f - Vector3.up * .29f;
        float side = Vector3.Dot(upperLeft.position - upperRight.position, transform.right) >= 0 ? 1f : -1f;
        Vector3 across = transform.right * (.095f * side);
        Solve(upperLeft, lowerLeft, handLeft, center + across, -Vector3.up + transform.right * side * .35f);
        Solve(upperRight, lowerRight, handRight, center - across, -Vector3.up - transform.right * side * .35f);
    }

    internal static void Solve(Transform upper, Transform lower, Transform hand, Vector3 target, Vector3 elbowPole)
    {
        Vector3 origin = upper.position;
        float a = Vector3.Distance(origin, lower.position);
        float b = Vector3.Distance(lower.position, hand.position);
        Vector3 direction = target - origin;
        float distance = direction.magnitude;
        if (a < .001f || b < .001f || distance < .001f) return;
        direction /= distance;
        distance = Mathf.Clamp(distance, Mathf.Abs(a - b) + .001f, a + b - .001f);
        Vector3 pole = Vector3.ProjectOnPlane(elbowPole, direction).normalized;
        if (pole.sqrMagnitude < .01f) return;
        float along = (a*a - b*b + distance*distance) / (2f * distance);
        float height = Mathf.Sqrt(Mathf.Max(0f, a*a - along*along));
        Vector3 elbow = origin + direction * along + pole * height;
        upper.rotation = Quaternion.FromToRotation(lower.position - origin, elbow - origin) * upper.rotation;
        lower.rotation = Quaternion.FromToRotation(hand.position - lower.position,
            origin + direction * distance - lower.position) * lower.rotation;
    }
}
