using UnityEngine;

/// <summary>Relate the authored gait cycle distance to course travel.</summary>
public static class BuffaloGaitTiming
{
    static readonly float[] Paces = { 0f, .20f, .42f, .70f, 1f };
    static readonly float[] Speeds = { 0f, 1.5f, 3.8f, 7f, 11.5f };
    static readonly float[] CycleMeters = { .2424f, .2424f, .4464f, 1.7143f, 2.3529f };
    static readonly float[] CycleSeconds = { 1f, 1f, .6667f, .5f, .375f };
    static readonly float[] MaxCycles = { 1f, 2f, 3.2f, 4.6f, 5f };

    static float Sample(float value, float[] input, float[] output)
    {
        for (int i = 1; i < input.Length; i++)
            if (value <= input[i])
                return Mathf.Lerp(output[i-1], output[i], Mathf.InverseLerp(input[i-1], input[i], value));
        return output[output.Length-1];
    }

    public static float PaceForSpeed(float metersPerSecond) => Sample(metersPerSecond, Speeds, Paces);

    public static float PlaybackSpeed(float pace, float metersPerSecond)
    {
        if (metersPerSecond <= .05f) return 1f;
        float distance = Sample(pace, Paces, CycleMeters);
        float duration = Sample(pace, Paces, CycleSeconds);
        float rate = Mathf.Min(metersPerSecond / distance, Sample(pace, Paces, MaxCycles));
        return Mathf.Clamp(rate * duration, .5f, 2.8f);
    }
}
