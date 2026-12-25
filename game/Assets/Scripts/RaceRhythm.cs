using System;

/// <summary>Deterministic timing rules shared by race input and editor validation.</summary>
public static class RaceRhythm
{
    public const float BeatPeriod = 0.72f;
    public const float PerfectWindow = 0.11f;
    public const float GoodWindow = 0.22f;

    public enum Rating { Miss, Good, Perfect }

    public static float DistanceToBeat(float time)
    {
        float phase = time - MathF.Floor(time / BeatPeriod) * BeatPeriod;
        return MathF.Min(phase, BeatPeriod - phase);
    }

    /// <summary>Returns a new upcoming beat at most once while a player holds the assist input.</summary>
    public static bool TryGetHeldBeat(float time, int lastTriggeredBeat, out int beatIndex)
    {
        beatIndex = (int)MathF.Round(time / BeatPeriod);
        return beatIndex != lastTriggeredBeat && DistanceToBeat(time) <= GoodWindow;
    }

    public static bool AcceptTap(float time,ref int lastReward,out Rating rating)
    {
        rating=Judge(time);
        if(rating==Rating.Miss) return true;
        int beat=(int)MathF.Round(time/BeatPeriod);
        if(beat==lastReward) return false;
        lastReward=beat;
        return true;
    }

    public static Rating Judge(float time)
    {
        float distance = DistanceToBeat(time);
        if (distance <= PerfectWindow) return Rating.Perfect;
        if (distance <= GoodWindow) return Rating.Good;
        return Rating.Miss;
    }
}
