using UnityEngine;

/// <summary>Versioned local-only persistence for race records.</summary>
public static class RaceRecordStore
{
    const string StorageKey = "KambalaLegends.RaceRecords.v1";

    static string Key(int gear) => gear==0 ? StorageKey : StorageKey+".gear"+gear;
    public static RaceRecordBook Load(int gear=0)
    {
        return Deserialize(PlayerPrefs.GetString(Key(gear), string.Empty));
    }

    public static void Save(RaceRecordBook records,int gear=0)
    {
        if (records == null || !records.IsValid())
        {
            Debug.LogError("RACE_RECORD_SAVE_REJECTED; invalid record book.");
            return;
        }

        PlayerPrefs.SetString(Key(gear), Serialize(records));
        PlayerPrefs.Save();
    }

    public static string Serialize(RaceRecordBook records)
    {
        return records == null ? string.Empty : JsonUtility.ToJson(records);
    }

    public static RaceRecordBook Deserialize(string json)
    {
        if (string.IsNullOrEmpty(json)) return new RaceRecordBook();
        try
        {
            var records = JsonUtility.FromJson<RaceRecordBook>(json);
            return records != null && records.IsValid() ? records : new RaceRecordBook();
        }
        catch (System.SystemException)
        {
            return new RaceRecordBook();
        }
    }
}
