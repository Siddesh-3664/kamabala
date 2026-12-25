using System;
using UnityEngine;

/// <summary>Local care for the team. Rest also advances while the game is closed.</summary>
[Serializable]
public sealed class BuffaloCare
{
    public int version = 1;
    public float fatigue;
    public long lastUpdateUtc;
    const float RecoverySeconds = 1800f;
    const string Key = "KambalaLegends.BuffaloCare.v1";

    public void Recover(long now)
    {
        if (lastUpdateUtc > 0 && now > lastUpdateUtc)
            fatigue = Mathf.Max(0f, fatigue - (float)Math.Min(now - lastUpdateUtc, 86400L) / RecoverySeconds);
        lastUpdateUtc = now;
    }

    public void CompleteSession(float load, long now)
    {
        Recover(now);
        fatigue = Mathf.Clamp01(fatigue + Mathf.Clamp01(load));
    }

    public void RestInStable(long now)
    {
        Recover(now);
        fatigue = 0f;
    }

    public float StartingStamina => 1f - .2f * Mathf.Clamp01(fatigue);
    public static long Now => DateTimeOffset.UtcNow.ToUnixTimeSeconds();

    public static BuffaloCare Load()
    {
        BuffaloCare care = null;
        try { care = JsonUtility.FromJson<BuffaloCare>(PlayerPrefs.GetString(Key, "{}")); }
        catch (SystemException) { }
        if (care == null || care.version != 1 || float.IsNaN(care.fatigue) || float.IsInfinity(care.fatigue) || care.fatigue < 0f || care.fatigue > 1f)
            care = new BuffaloCare();
        care.Recover(Now);
        return care;
    }

    public void Save()
    {
        PlayerPrefs.SetString(Key, JsonUtility.ToJson(this));
        PlayerPrefs.Save();
    }
}
