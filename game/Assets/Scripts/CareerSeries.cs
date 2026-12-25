using System;

/// <summary>Offline prototype events. Names and speeds are tuning assumptions.</summary>
public static class CareerSeries
{
    public const int EventCount = 3;

    public static string Name(int index)
    {
        switch (index)
        {
            case 0: return "Village Heat";
            case 1: return "District Meet";
            case 2: return "Coastal Final";
            default: throw new ArgumentOutOfRangeException(nameof(index));
        }
    }

}

[Serializable]
public sealed class CareerProgress
{
    public const int CurrentSchemaVersion = 1;
    public int schemaVersion = CurrentSchemaVersion;
    public int selectedEvent;
    public int[] attempts = new int[CareerSeries.EventCount];
    public int[] wins = new int[CareerSeries.EventCount];
    public float[] winningBestSeconds = new float[CareerSeries.EventCount];

    public bool IsUnlocked(int index)
    {
        return index >= 0 && index < CareerSeries.EventCount &&
            (index == 0 || (wins != null && wins.Length == CareerSeries.EventCount && wins[index - 1] > 0));
    }

    public bool Select(int index)
    {
        if (!IsUnlocked(index)) return false;
        selectedEvent = index;
        return true;
    }

    /// <returns>True when this win unlocks the next event for the first time.</returns>
    public bool RecordResult(int index, float seconds, bool won)
    {
        if (!IsValid() || !IsUnlocked(index) || seconds <= 0f || float.IsNaN(seconds) || float.IsInfinity(seconds)) return false;
        bool unlock = won && wins[index] == 0 && index + 1 < CareerSeries.EventCount;
        attempts[index]++;
        if (won)
        {
            wins[index]++;
            if (winningBestSeconds[index] == 0f || seconds < winningBestSeconds[index]) winningBestSeconds[index] = seconds;
        }
        if (unlock) selectedEvent = index + 1;
        return unlock;
    }

    public bool IsValid()
    {
        if (schemaVersion != CurrentSchemaVersion || attempts == null || wins == null || winningBestSeconds == null ||
            attempts.Length != CareerSeries.EventCount || wins.Length != CareerSeries.EventCount ||
            winningBestSeconds.Length != CareerSeries.EventCount || !IsUnlocked(selectedEvent)) return false;
        for (int i = 0; i < CareerSeries.EventCount; i++)
        {
            float best = winningBestSeconds[i];
            if (attempts[i] < 0 || wins[i] < 0 || wins[i] > attempts[i] || best < 0f || float.IsNaN(best) || float.IsInfinity(best) ||
                (wins[i] == 0 && best != 0f) || (wins[i] > 0 && best <= 0f) || (attempts[i] > 0 && !IsUnlocked(i))) return false;
        }
        return true;
    }
}
