using UnityEngine;

/// <summary>Hold the animated hoof near its world-space stance position.</summary>
[DefaultExecutionOrder(-150)]
public sealed class BuffaloHoofContactIK : MonoBehaviour
{
    sealed class Leg
    {
        public Transform upper, lower, hoof;
        public Vector3 anchor;
        public Vector3 bend;
        public bool planted;
        public float previousLocal;
    }
    sealed class Animal
    {
        public Animator animator;
        public Transform mount;
        public Vector3 idlePosition;
        public Leg[] legs;
    }
    PrototypePairMotion motion;
    Animal[] animals;
    static readonly string[] Names = { "hind_L", "hind_R", "front_L", "front_R" };
    static readonly float[] Run = { 0f, .10f, .48f, .59f };
    static readonly float[] Sprint = { 0f, .085f, .47f, .56f };

    public void Initialize(PrototypePairMotion pair)
    {
        motion = pair;
        animals = new Animal[pair.buffaloAnimators.Length];
        for (int a = 0; a < animals.Length; a++)
        {
            var animator = pair.buffaloAnimators[a];
            var mount=animator.transform;
            while(mount.parent && mount.parent!=pair.transform) mount=mount.parent;
            var bones = animator.GetComponentsInChildren<Transform>(true);
            var animal = new Animal { mount=mount, idlePosition=mount.localPosition, animator = animator, legs = new Leg[4] };
            for (int i = 0; i < 4; i++)
            {
                var leg = new Leg();
                foreach (var bone in bones)
                {
                    if (bone.name == Names[i] + "_upper") leg.upper = bone;
                    if (bone.name == Names[i] + "_lower") leg.lower = bone;
                    if (bone.name == Names[i] + "_hoof") leg.hoof = bone;
                }
                if (!leg.upper || !leg.lower || !leg.hoof)
                    throw new System.InvalidOperationException("Buffalo contact rig is missing " + Names[i]);
                animal.legs[i] = leg;
            }
            animals[a] = animal;
        }
    }

    void Awake()
    {
        var pair = GetComponent<PrototypePairMotion>();
        if (pair && pair.matchTravelSpeed) Initialize(pair);
    }

    // PairMotion (-200) resets base rates before this Update (-150).
    // Correct phase gradually before animation evaluation, retaining hoof events.
    void Update()
    {
        if(!motion || !motion.matchTravelSpeed || !motion.animationRunning || motion.paused ||
           animals==null || animals.Length!=2) return;
        var leader=animals[0].animator;
        var follower=animals[1].animator;
        if(!leader || !follower || leader.IsInTransition(0) || follower.IsInTransition(0)) return;
        var first=leader.GetCurrentAnimatorStateInfo(0);
        var second=follower.GetCurrentAnimatorStateInfo(0);
        if(first.fullPathHash!=second.fullPathHash || !first.IsName("Base Layer.Locomotion")) return;
        float side=animals[1].idlePosition.x>animals[0].idlePosition.x ? 1f : -1f;
        // The stronger partner leads a little without detaching from the yoke.
        float lag=.055f-.036f*side*motion.PullBias;
        float error=Mathf.Repeat(first.normalizedTime-second.normalizedTime-lag+.5f,1f)-.5f;
        follower.speed*=1+Mathf.Clamp(error*.48f,-.035f,.035f);
    }

    void LateUpdate() => ApplyContact();

    static Vector3 Grounded(Vector3 joint)
    {
        joint.y=MudTrackSurface.HeightAt(joint.x,joint.z)+.092f*PrototypePairMotion.AnimalScale;
        return joint;
    }

    public void ApplyContact()
    {
        if (animals == null || !motion) return;
        foreach (var animal in animals)
        {
            var animator = animal.animator;
            var load=animal.idlePosition.x<0 ? motion.LeftLoad : motion.RightLoad;
            float drive=motion.animationRunning ? Mathf.SmoothStep(0,1,Mathf.InverseLerp(1,7,motion.travelSpeed)) : 0;
            // Differential tension tilts the live yoke. Move the mount before the
            // stance solve so the adjustment cannot drag an anchored hoof.
            if(animal.mount.parent==motion.transform)
            {
                float drop=.022f+.012f*load.x+.014f*(1-load.z)+.014f*load.y;
                float reach=(animal.idlePosition.x<0 ? -.055f : .055f)*motion.PullBias;
                animal.mount.localPosition=animal.idlePosition+new Vector3(0,-drop,reach)*drive;
            }
            if (!motion.animationRunning && animator)
            {
                Clear(animal);
                foreach(var leg in animal.legs) Solve(leg,Grounded(leg.hoof.position));
                continue;
            }
            if (motion.paused) continue;
            if (!animator || animator.IsInTransition(0))
            { Clear(animal); continue; }
            var state = animator.GetCurrentAnimatorStateInfo(0);
            float pace = animator.GetFloat("Speed");
            if (!state.IsName("Base Layer.Locomotion") || pace < .55f)
            { Clear(animal); continue; }
            // Keep existing world anchors through the run/sprint blend.
            float sprint = Mathf.InverseLerp(.70f,1f,pace);
            float duty = Mathf.Lerp(.42f,.34f,sprint);
            float rate=animator.speed;
            float travel=motion.travelSpeed*state.length/Mathf.Max(.1f,rate);
            float phase = Mathf.Repeat(state.normalizedTime, 1f);
            for (int i = 0; i < 4; i++)
            {
                var leg = animal.legs[i];
                float local = Mathf.Repeat(phase - Mathf.Lerp(Run[i],Sprint[i],sprint), 1f);
                if (local < leg.previousLocal-.5f) leg.planted = false;
                leg.previousLocal = local;
                if (local >= duty)
                {
                    float release = Mathf.Clamp01((local - duty) / .10f);
                    if (leg.planted && release < 1f)
                        Solve(leg, Vector3.Lerp(leg.anchor, leg.hoof.position,
                            Mathf.SmoothStep(0f, 1f, release)));
                    else
                    {
                        leg.planted=false;
                        if(local>.84f)
                        {
                            Vector3 approach=leg.hoof.position;
                            approach.z=leg.upper.position.z+Mathf.Min(.4f,duty*.5f*travel);
                            approach.y=Mathf.Lerp(Grounded(approach).y,approach.y,(1-local)/.16f);
                            Solve(leg,Vector3.Lerp(leg.hoof.position,approach,
                                Mathf.SmoothStep(0,1,(local-.84f)/.16f)));
                        }
                    }
                    continue;
                }
                if (!leg.planted)
                {
                    // Center the reachable arc around the shoulder or hip at mid-stance.
                    Vector3 plant=leg.hoof.position;
                    plant.z=leg.upper.position.z+Mathf.Clamp((duty*.5f-local)*travel,-.40f,.40f);
                    leg.anchor=Grounded(plant);
                    leg.planted=true;
                }
                Solve(leg, leg.anchor);
            }
        }
    }

    static void Clear(Animal animal)
    {
        foreach (var leg in animal.legs) { leg.planted = false; leg.bend=Vector3.zero; }
    }

    static void Solve(Leg leg, Vector3 target)
    {
        Vector3 origin = leg.upper.position;
        float a = Vector3.Distance(origin, leg.lower.position);
        float b = Vector3.Distance(leg.lower.position, leg.hoof.position);
        Vector3 direction = target - origin;
        float distance = direction.magnitude;
        if (a < .001f || b < .001f || distance < .001f) return;
        direction /= distance;
        distance = Mathf.Clamp(distance, Mathf.Abs(a-b) + .001f, a+b-.001f);
        // A nearly straight limb gives an unreliable knee direction. Carry
        // the last stable bend through extension instead of flipping the hock.
        Vector3 raw = Vector3.ProjectOnPlane(leg.lower.position - origin, direction);
        Vector3 prior = Vector3.ProjectOnPlane(leg.bend, direction).normalized;
        Vector3 pole = raw.normalized;
        if(prior.sqrMagnitude>.5f && (raw.sqrMagnitude<.0004f || Vector3.Dot(prior,pole)<0))
            pole=prior;
        if (pole.sqrMagnitude < .01f) return;
        leg.bend=pole;
        float along = (a*a - b*b + distance*distance) / (2f*distance);
        Vector3 knee = origin + direction*along + pole*Mathf.Sqrt(Mathf.Max(0f, a*a-along*along));
        Quaternion hoofRotation = leg.hoof.rotation;
        leg.upper.rotation = Quaternion.FromToRotation(leg.lower.position-origin, knee-origin) * leg.upper.rotation;
        leg.lower.rotation = Quaternion.FromToRotation(leg.hoof.position-leg.lower.position,
            origin+direction*distance-leg.lower.position) * leg.lower.rotation;
        leg.hoof.rotation = hoofRotation;
    }
}

