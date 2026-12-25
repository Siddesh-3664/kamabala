using System;
using System.Collections.Generic;

/// <summary>Reproducible hoof-plant event phases matching the authored locomotion cycles.</summary>
public static class BuffaloContactSchedule
{
    public struct Marker
    {
        public readonly string HoofBone;
        public readonly float NormalizedTime;

        public Marker(string hoofBone, float normalizedTime)
        {
            HoofBone = hoofBone;
            NormalizedTime = normalizedTime;
        }
    }

    static readonly string[] Hooves = { "hind_L_hoof", "hind_R_hoof", "front_L_hoof", "front_R_hoof" };
    static readonly float[] Walk = { .5f, .25f, 0f, .75f };
    static readonly float[] Trot = { .5f, 0f, 0f, .5f };
    static readonly float[] Run = { 0f, .10f, .48f, .59f };
    static readonly float[] Sprint = { 0f, .085f, .47f, .56f };

    public static Marker[] ForClip(string clipName)
    {
        if (clipName.Contains("Walk_Contact")) return OneCycle(Walk);
        if (clipName.Contains("Trot_Cycle")) return OneCycle(Trot);
        if (clipName.Contains("Run_Gallop")) return OneCycle(Run);
        if (clipName.Contains("Sprint_Gallop")) return OneCycle(Sprint);
        if (clipName.Contains("Acceleration_Transition")) return Transition(true);
        if (clipName.Contains("Deceleration_Transition")) return Transition(false);
        return Array.Empty<Marker>();
    }

    public static bool Validate(out string error)
    {
        string[] steady = { "Walk_Contact", "Trot_Cycle", "Run_Gallop", "Sprint_Gallop" };
        foreach (string clip in steady)
        {
            Marker[] markers = ForClip(clip);
            if (markers.Length != 4) { error = clip + " should have exactly four hoof events."; return false; }
            var seen = new HashSet<string>();
            foreach (Marker marker in markers)
            {
                if (!seen.Add(marker.HoofBone)) { error = clip + " repeats " + marker.HoofBone; return false; }
                if (marker.NormalizedTime < 0f || marker.NormalizedTime >= 1f)
                { error = clip + " has an event outside its loop."; return false; }
            }
            float[] authored = clip == "Walk_Contact" ? Walk : clip == "Trot_Cycle" ? Trot : clip == "Run_Gallop" ? Run : Sprint;
            for (int i = 0; i < Hooves.Length; i++)
            {
                bool matches = false;
                foreach (Marker marker in markers)
                    if (marker.HoofBone == Hooves[i] && Math.Abs(marker.NormalizedTime - authored[i]) < .00001f)
                    { matches = true; break; }
                if (!matches) { error = clip + " contact phase drifted for " + Hooves[i]; return false; }
            }
        }
        foreach (string clip in new[] { "Acceleration_Transition", "Deceleration_Transition" })
        {
            Marker[] markers = ForClip(clip);
            if (markers.Length < 4) { error = clip + " has fewer than four hoof events."; return false; }
            foreach (Marker marker in markers)
                if (marker.NormalizedTime < 0f || marker.NormalizedTime > 1f || Array.IndexOf(Hooves, marker.HoofBone) < 0)
                { error = clip + " has an invalid transition marker."; return false; }
        }
        Marker[] acceleration = ForClip("Acceleration_Transition");
        Marker[] deceleration = ForClip("Deceleration_Transition");
        if (acceleration.Length != 10 || deceleration.Length != 5)
        { error = $"Unexpected transition contact marker counts: acceleration={acceleration.Length}, deceleration={deceleration.Length}."; return false; }
        error = null;
        return true;
    }

    static Marker[] OneCycle(float[] phases)
    {
        var result = new Marker[Hooves.Length];
        for (int i = 0; i < Hooves.Length; i++) result[i] = new Marker(Hooves[i], phases[i]);
        Array.Sort(result, (a, b) => a.NormalizedTime.CompareTo(b.NormalizedTime));
        return result;
    }

    static Marker[] Transition(bool accelerating)
    {
        const int samples = 512;
        float finalCycles = accelerating ? 2.35f : 1.0f;
        var result = new List<Marker>();
        for (int foot = 0; foot < Hooves.Length; foot++)
        {
            float offset = Sprint[foot];
            if (offset < .00001f) result.Add(new Marker(Hooves[foot], 0f));
            for (int cycle = 0; cycle <= 2; cycle++)
            {
                float target = offset + cycle;
                if (target <= .00001f || target > finalCycles) continue;
                float previousT = 0f;
                float previousCycle = 0f;
                bool found = false;
                for (int sample = 1; sample <= samples; sample++)
                {
                    float t = sample / (float)samples;
                    float currentCycle = CyclesAt(t, accelerating);
                    if (previousCycle < target && currentCycle >= target)
                    {
                        float blend = (target - previousCycle) / MathfSafe(currentCycle - previousCycle);
                        result.Add(new Marker(Hooves[foot], previousT + (t - previousT) * blend));
                        found = true;
                        break;
                    }
                    previousT = t;
                    previousCycle = currentCycle;
                }
                if (cycle >= 1 && target < 1.0f) break;
                if (!found && target < finalCycles - .0001f) continue;
            }
        }
        result.Sort((a, b) => a.NormalizedTime.CompareTo(b.NormalizedTime));
        return result.ToArray();
    }

    static float CyclesAt(float t, bool accelerating) => accelerating
        ? t * (1f + 1.35f * t)
        : t * (2.35f - 1.35f * t);

    static float MathfSafe(float value) => Math.Abs(value) < 1e-7f ? 1e-7f : value;
}
