using UnityEngine;

public sealed partial class Championship
{
    public static Championship Load()
    {
        try
        {
            var cup = JsonUtility.FromJson<Championship>(PlayerPrefs.GetString(Key, "{}"));
            if (cup != null && cup.Valid()) return cup;
        }
        catch (System.SystemException) { }
        return new Championship();
    }

    public void Save()
    {
        if (!Valid()) return;
        PlayerPrefs.SetString(Key, JsonUtility.ToJson(this));
        PlayerPrefs.Save();
    }
}
