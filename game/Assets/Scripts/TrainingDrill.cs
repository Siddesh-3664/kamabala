using UnityEngine;

/// <summary>Short solo practice sessions. Metrics use elapsed simulation time, excluding pauses.</summary>
public sealed class TrainingDrill
{
    public const int Count = 3;
    public const float Duration = 12f;
    const string ProgressKey = "KambalaLegends.Training.v1";
    public readonly int Index;
    public int RhythmHits { get; private set; }
    public float BalancedSeconds { get; private set; }
    public float SurgeSeconds { get; private set; }
    public float RecoverySeconds { get; private set; }

    public TrainingDrill(int index) { Index = Mathf.Clamp(index, 0, Count - 1); }
    public static string Name(int index) => index == 0 ? "Rhythm" : index == 1 ? "Balance" : "Pacing";
    public static string Instruction(int index) => index == 0 ? "Hit 4 beats on time." : index == 1
        ? "Keep balance near the center against the lane movement for 10 seconds."
        : "Surge for 3 seconds, ease off for 3 seconds to recover, and finish with at least 35% stamina.";
    public void RegisterRhythmHit() { RhythmHits++; }
    public void Tick(float dt, float balance, bool surge, float stamina)
    {
        if (dt <= 0f) return;
        if (Mathf.Abs(balance) <= .35f) BalancedSeconds += dt;
        if (surge) SurgeSeconds += dt;
        else if (stamina < .85f) RecoverySeconds += dt;
    }
    public bool Passed(float stamina) => Index == 0 ? RhythmHits >= 4 : Index == 1
        ? BalancedSeconds >= 10f : SurgeSeconds >= 3f && RecoverySeconds >= 3f && stamina >= .35f;
    public string Metrics(float stamina) => Index == 0 ? $"On beat: {RhythmHits}/4" : Index == 1
        ? $"Centered: {BalancedSeconds:0.0}/10s" : $"Surge {SurgeSeconds:0.0}/3s  •  Recover {RecoverySeconds:0.0}/3s  •  Stamina {stamina:P0}";
    public static int CompletedMask => PlayerPrefs.GetInt(ProgressKey, 0) & ((1 << Count) - 1);
    public static void SaveCompletion(int index)
    {
        if (index < 0 || index >= Count) return;
        PlayerPrefs.SetInt(ProgressKey, CompletedMask | (1 << index));
        PlayerPrefs.Save();
    }
}
