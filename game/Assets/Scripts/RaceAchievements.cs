using System;
using UnityEngine;

/// <summary>Offline milestones and a separate time-trial record.</summary>
[Serializable]
public sealed class RaceAchievements
{
    public const int FirstFinish = 1, FirstWin = 2, TimeTrial = 4, AllDrills = 8, CupChampion = 16;
    const int All = FirstFinish | FirstWin | TimeTrial | AllDrills | CupChampion;
    const string Key = "KambalaLegends.Achievements.v1";
    public int version = 1;
    public int unlocked;
    public float timeTrialBest;

    public bool Valid() => version == 1 && (unlocked & ~All) == 0 && timeTrialBest >= 0f &&
        !float.IsNaN(timeTrialBest) && !float.IsInfinity(timeTrialBest) &&
        ((unlocked & TimeTrial) == 0 || timeTrialBest > 0f);

    public void RecordRace(float seconds, bool isTimeTrial, bool won, bool champion)
    {
        if (seconds <= 0f || float.IsNaN(seconds) || float.IsInfinity(seconds)) return;
        unlocked |= FirstFinish;
        if (won && !isTimeTrial) unlocked |= FirstWin;
        if (isTimeTrial)
        {
            unlocked |= TimeTrial;
            if (timeTrialBest == 0f || seconds < timeTrialBest) timeTrialBest = seconds;
        }
        if (champion) unlocked |= CupChampion;
    }

    public void RecordDrills(int mask)
    {
        if ((mask & ((1 << TrainingDrill.Count) - 1)) == (1 << TrainingDrill.Count) - 1) unlocked |= AllDrills;
    }

    public static RaceAchievements Load()
    {
        try
        {
            string json = PlayerPrefs.GetString(Key, "");
            if (json.Length > 0)
            {
                var data = JsonUtility.FromJson<RaceAchievements>(json);
                if (data != null && data.Valid()) return data;
            }
        }
        catch (ArgumentException) { }
        return new RaceAchievements();
    }

    public void Save() { PlayerPrefs.SetString(Key, JsonUtility.ToJson(this)); PlayerPrefs.Save(); }
}
