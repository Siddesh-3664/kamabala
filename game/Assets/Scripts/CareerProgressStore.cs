using UnityEngine;

/// <summary>Career data has its own schema and leaves existing race records intact.</summary>
public static class CareerProgressStore
{
    public const string StorageKey = "KambalaLegends.Career.v1";

    public static CareerProgress Load() => Deserialize(PlayerPrefs.GetString(StorageKey, string.Empty));

    public static void Save(CareerProgress progress)
    {
        if (progress == null || !progress.IsValid())
        {
            Debug.LogError("CAREER_SAVE_REJECTED; invalid progress.");
            return;
        }
        PlayerPrefs.SetString(StorageKey, JsonUtility.ToJson(progress));
        PlayerPrefs.Save();
    }

    public static CareerProgress Deserialize(string json)
    {
        if (string.IsNullOrEmpty(json)) return new CareerProgress();
        try
        {
            var progress = JsonUtility.FromJson<CareerProgress>(json);
            return progress != null && progress.IsValid() ? progress : new CareerProgress();
        }
        catch (System.SystemException) { return new CareerProgress(); }
    }
}
