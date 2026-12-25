using System;

/// <summary>Small offline career record model for the playable race prototype.</summary>
[Serializable]
public sealed class RaceRecordBook
{
    public const int CurrentSchemaVersion = 1;

    public int schemaVersion = CurrentSchemaVersion;
    public int racesStarted;
    public int racesFinished;
    public int wins;
    public bool hasPersonalBest;
    public float personalBestSeconds;
    public float lastRaceSeconds;

    public void RegisterStart()
    {
        racesStarted++;
    }

    /// <returns>True when this valid finish sets a new personal best.</returns>
    public bool RecordFinish(float seconds, bool playerWon)
    {
        return RecordFinish(seconds, playerWon, true);
    }

    /// <returns>True when this valid finish sets a new personal best.</returns>
    public bool RecordFinish(float seconds, bool playerWon, bool countsTowardWins)
    {
        if (seconds <= 0f || float.IsNaN(seconds) || float.IsInfinity(seconds)) return false;

        racesFinished++;
        if (playerWon && countsTowardWins) wins++;
        lastRaceSeconds = seconds;
        if (hasPersonalBest && seconds >= personalBestSeconds) return false;

        hasPersonalBest = true;
        personalBestSeconds = seconds;
        return true;
    }

    public bool IsValid()
    {
        return schemaVersion == CurrentSchemaVersion
            && racesStarted >= 0
            && racesFinished >= 0
            && racesFinished <= racesStarted
            && wins >= 0
            && wins <= racesFinished
            && (!hasPersonalBest || (personalBestSeconds > 0f && !float.IsNaN(personalBestSeconds) && !float.IsInfinity(personalBestSeconds)))
            && (lastRaceSeconds >= 0f && !float.IsNaN(lastRaceSeconds) && !float.IsInfinity(lastRaceSeconds));
    }
}
