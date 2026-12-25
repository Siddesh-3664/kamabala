#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

/// <summary>Opt-in playtest measurement of hoof-bone motion during estimated stance.</summary>
[DefaultExecutionOrder(100)]
public sealed class BuffaloStanceCapture : MonoBehaviour
{
    [Serializable] sealed class Result
    {
        public string method = "World-space hoof bone displacement during estimated stance. Blend-tree gait selection is approximate.";
        public int samples;
        public float meanMetersPerSecond, p95MetersPerSecond, maxMetersPerSecond;
    }
    Animator animator;
    readonly float[] runOffsets=new float[4], sprintOffsets=new float[4];
    readonly List<string> outliers=new List<string>{"hoof,phase,pace,deltaSeconds,deltaZ,deltaY,speed"};
    readonly Transform[] hooves = new Transform[4];
    readonly Vector3[] previous = new Vector3[4];
    readonly bool[] wasStance = new bool[4];
    readonly List<float> speeds = new List<float>();
    string previousGait;
    bool active;

    public void Initialize(PrototypePairMotion motion)
    {
        if (!motion || motion.buffaloAnimators.Length == 0) return;
        animator = motion.buffaloAnimators[0];
        string[] names = { "hind_L_hoof", "hind_R_hoof", "front_L_hoof", "front_R_hoof" };
        var bones = animator.GetComponentsInChildren<Transform>(true);
        for (int i = 0; i < names.Length; i++) hooves[i] = bones.FirstOrDefault(t => t.name == names[i]);
        foreach(var marker in BuffaloContactSchedule.ForClip("Run_Gallop"))
            runOffsets[Array.IndexOf(names,marker.HoofBone)]=marker.NormalizedTime;
        foreach(var marker in BuffaloContactSchedule.ForClip("Sprint_Gallop"))
            sprintOffsets[Array.IndexOf(names,marker.HoofBone)]=marker.NormalizedTime;
        active = hooves.All(t => t);
    }

    void LateUpdate()
    {
        if (!active || !animator || Time.deltaTime <= 0 || animator.IsInTransition(0)) return;
        var state = animator.GetCurrentAnimatorStateInfo(0);
        if (!state.IsName("Base Layer.Locomotion")) { Array.Clear(wasStance, 0, 4); return; }
        float pace = animator.GetFloat("Speed");
        if (pace < .55f) { Array.Clear(wasStance, 0, 4); return; }
        string gait = pace < .85f ? "Run_Gallop" : "Sprint_Gallop";
        float duty = gait == "Run_Gallop" ? .42f : .34f;
        var offsets = pace < .85f ? runOffsets : sprintOffsets;
        float phase = Mathf.Repeat(state.normalizedTime, 1f);
        for (int i = 0; i < 4; i++)
        {
            float local = Mathf.Repeat(phase - offsets[i], 1f);
            bool stance = local > .04f && local < duty - .04f;
            Vector3 position = hooves[i].position;
            if (stance && wasStance[i] && gait == previousGait && speeds.Count < 100000)
            {
                var diff=position-previous[i];
                float speed=diff.magnitude/Time.deltaTime;
                speeds.Add(speed);
                if(speed>1 && outliers.Count<1024)
                    outliers.Add(FormattableString.Invariant($"{hooves[i].name},{local:F3},{pace:F3},{Time.deltaTime:F4},{diff.z:F4},{diff.y:F4},{speed:F3}"));
            }
            previous[i] = position;
            wasStance[i] = stance;
        }
        previousGait = gait;
    }

    public void Save(string path)
    {
        active = false;
        File.WriteAllLines(Path.ChangeExtension(path,"csv"),outliers);
        speeds.Sort();
        var result = new Result { samples = speeds.Count };
        if (speeds.Count > 0)
        {
            result.meanMetersPerSecond = speeds.Average();
            result.p95MetersPerSecond = speeds[Mathf.CeilToInt(.95f * (speeds.Count - 1))];
            result.maxMetersPerSecond = speeds[speeds.Count - 1];
        }
        File.WriteAllText(path, JsonUtility.ToJson(result, true));
    }
}
#endif
