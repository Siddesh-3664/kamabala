using System;

/// <summary>Fixed-rate simulation clock with a bounded catch-up window.</summary>
public sealed class RaceStepClock
{
    public const double StepSeconds = 1.0 / 60.0;
    const double MaxFrameSeconds = .25;
    double pending;

    public float Fraction => (float)Math.Max(0,Math.Min(1,pending/StepSeconds));

    public void Reset() { pending = 0; }

    public void AddFrame(float seconds)
    {
        if (seconds <= 0f || float.IsNaN(seconds) || float.IsInfinity(seconds)) return;
        pending += Math.Min(seconds, MaxFrameSeconds);
    }

    public bool TryStep(out float seconds)
    {
        seconds = (float)StepSeconds;
        if (pending + 1e-9 < StepSeconds) return false;
        pending = Math.Max(0, pending - StepSeconds);
        return true;
    }
}
