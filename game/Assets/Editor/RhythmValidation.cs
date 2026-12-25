using UnityEditor;
using UnityEngine;

/// <summary>Dependency-free deterministic checks for prototype timing rules.</summary>
public static class RhythmValidation
{
    public static void Run()
    {
        int checks = 0;
        Check(RaceRhythm.Judge(0f) == RaceRhythm.Rating.Perfect, "beat centre"); checks++;
        Check(RaceRhythm.Judge(RaceRhythm.BeatPeriod) == RaceRhythm.Rating.Perfect, "next beat centre"); checks++;
        Check(RaceRhythm.Judge(.10f) == RaceRhythm.Rating.Perfect, "inside perfect window"); checks++;
        Check(RaceRhythm.Judge(.16f) == RaceRhythm.Rating.Good, "inside good window"); checks++;
        Check(RaceRhythm.Judge(.30f) == RaceRhythm.Rating.Miss, "outside timing windows"); checks++;
        Check(RaceRhythm.Judge(RaceRhythm.BeatPeriod - .16f) == RaceRhythm.Rating.Good, "before next beat"); checks++;
        Check(Mathf.Abs(RaceRhythm.DistanceToBeat(.1f) - RaceRhythm.DistanceToBeat(RaceRhythm.BeatPeriod + .1f)) < .0001f,
            "beat phase repeats"); checks++;
        int credit=-1;
        Check(RaceRhythm.AcceptTap(.60f,ref credit,out _) &&
              !RaceRhythm.AcceptTap(.72f,ref credit,out _) &&
              !RaceRhythm.AcceptTap(.81f,ref credit,out _) &&
              RaceRhythm.AcceptTap(1.44f,ref credit,out _),"one reward per beat"); checks++;
        Check(RaceRhythm.AcceptTap(1.80f,ref credit,out var missed) && missed==RaceRhythm.Rating.Miss &&
              RaceRhythm.AcceptTap(2.16f,ref credit,out _),"miss does not consume the next beat"); checks++;
        float drift=0, corrected=0, worst=0, assisted=0;
        for(int i=0;i<900;i++)
        {
            float distance=i/6f;
            drift=LaneBalance.Step(drift,distance,10,0,1,1f/60);
            corrected=LaneBalance.Step(corrected,distance,10,Mathf.Abs(corrected)>.2f ? -Mathf.Sign(corrected) : 0,1,1f/60);
            worst=Mathf.Max(worst,Mathf.Abs(drift));
            assisted=Mathf.Max(assisted,Mathf.Abs(corrected));
            Check(Mathf.Abs(drift)<=1,"bounded lateral motion");
        }
        Check(worst>.78f && assisted<.3f,"steering must counter uneven ground"); checks++;
        Debug.Log($"LANE_BALANCE_PASS unattended={worst} corrected={assisted}");
        Debug.Log($"RHYTHM_VALIDATION_PASS checks={checks}");
    }

    static void Check(bool condition, string label)
    {
        if (!condition) throw new System.Exception("Rhythm validation failed: " + label);
    }
}
