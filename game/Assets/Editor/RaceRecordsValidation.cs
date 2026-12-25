using UnityEditor;
using UnityEngine;

/// <summary>Dependency-free checks for offline race records and JSON save round trips.</summary>
public static class RaceRecordsValidation
{
    [MenuItem("Kambala/Validate Race Records")]
    public static void Run()
    {
        int checks = 0;
        var records = new RaceRecordBook();
        records.RegisterStart();
        Check(records.racesStarted == 1, "start counted"); checks++;
        Check(records.RecordFinish(65.25f, true), "first finish is a PB"); checks++;
        Check(records.racesFinished == 1 && records.wins == 1 && Mathf.Approximately(records.personalBestSeconds, 65.25f), "win and first time recorded"); checks++;
        records.RegisterStart();
        Check(!records.RecordFinish(68f, false), "slower finish is not a PB"); checks++;
        Check(records.racesStarted == 2 && records.racesFinished == 2 && records.wins == 1, "loss updates totals without adding a win"); checks++;
        records.RegisterStart();
        Check(records.RecordFinish(63.5f, false), "faster loss can still set a PB"); checks++;
        int priorFinishes = records.racesFinished;
        Check(!records.RecordFinish(0f, true) && !records.RecordFinish(-1f, true) && !records.RecordFinish(float.NaN, true) && !records.RecordFinish(float.PositiveInfinity, true), "invalid times rejected"); checks++;
        Check(records.racesFinished == priorFinishes, "invalid times do not change totals"); checks++;

        string json = RaceRecordStore.Serialize(records);
        var restored = RaceRecordStore.Deserialize(json);
        Check(restored.IsValid() && restored.racesStarted == 3 && restored.racesFinished == 3 && restored.wins == 1, "JSON preserves career totals"); checks++;
        Check(Mathf.Approximately(restored.personalBestSeconds, 63.5f) && Mathf.Approximately(restored.lastRaceSeconds, 63.5f), "JSON preserves PB and last time"); checks++;
        Check(RaceRecordStore.Deserialize("{broken json").IsValid(), "corrupt save falls back safely"); checks++;
        Check(RaceRecordStore.Deserialize("{\"schemaVersion\":99,\"racesStarted\":1}").racesStarted == 0, "unknown schema falls back safely"); checks++;

        const string storageKey = "KambalaLegends.RaceRecords.v1";
        bool hadOriginal = PlayerPrefs.HasKey(storageKey);
        string originalValue = PlayerPrefs.GetString(storageKey, string.Empty);
        try
        {
            RaceRecordStore.Save(records);
            var fromPrefs = RaceRecordStore.Load();
            Check(fromPrefs.racesFinished == 3 && fromPrefs.wins == 1 && Mathf.Approximately(fromPrefs.personalBestSeconds, 63.5f), "PlayerPrefs save/load round trip"); checks++;
        }
        finally
        {
            if (hadOriginal) PlayerPrefs.SetString(storageKey, originalValue);
            else PlayerPrefs.DeleteKey(storageKey);
            PlayerPrefs.Save();
        }

        Debug.Log($"RACE_RECORDS_VALIDATION_PASS checks={checks}; persistence=JSON+PlayerPrefs-roundtrip; originalPlayerPrefsRestored=true");
    }

    static void Check(bool condition, string label)
    {
        if (!condition) throw new System.Exception("Race records validation failed: " + label);
    }
}
