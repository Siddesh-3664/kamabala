using UnityEngine;

/// <summary>Selectable rendering budgets. Device frame rates require profiling.</summary>
public static class RaceQuality
{
    const string Key = "KambalaLegends.Quality.v1";
    public static int Selected => Mathf.Clamp(PlayerPrefs.GetInt(Key, Application.isMobilePlatform ? 0 : 1), 0, 2);
    public static string Name => Selected == 0 ? "Battery 30" : Selected == 1 ? "Balanced 60" : "High 60";
    public static void Apply()
    {
        int level = Selected;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = level == 0 ? 30 : 60;
        QualitySettings.shadows = level == 0 ? ShadowQuality.HardOnly : ShadowQuality.All;
        QualitySettings.shadowDistance = level == 0 ? 22f : level == 1 ? 40f : 65f;
        QualitySettings.pixelLightCount = level == 0 ? 1 : level == 1 ? 2 : 4;
        QualitySettings.globalTextureMipmapLimit = level == 0 ? 1 : 0;
        QualitySettings.lodBias = level == 0 ? .7f : level == 1 ? 1f : 1.4f;
    }
    public static void Cycle()
    {
        PlayerPrefs.SetInt(Key, (Selected + 1) % 3);
        PlayerPrefs.Save();
        Apply();
    }
}
