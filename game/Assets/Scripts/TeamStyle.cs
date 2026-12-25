using UnityEngine;

/// <summary>Local rope colors. The cup champion color is earned once and retained.</summary>
public static class TeamStyle
{
    const string StyleKey = "KambalaLegends.TeamStyle.v1";
    const string ChampionKey = "KambalaLegends.ChampionReward.v1";
    public static bool ChampionUnlocked => PlayerPrefs.GetInt(ChampionKey, 0) == 1;
    public static int Selected => Mathf.Clamp(PlayerPrefs.GetInt(StyleKey, 0), 0, ChampionUnlocked ? 2 : 1);
    public static string Name => Selected == 0 ? "Natural" : Selected == 1 ? "Indigo" : "Champion";
    public static Color Tint => Selected == 0 ? Color.white : Selected == 1 ? new Color(.33f, .48f, .72f) : new Color(1f, .73f, .27f);
    public static void Cycle()
    {
        PlayerPrefs.SetInt(StyleKey, (Selected + 1) % (ChampionUnlocked ? 3 : 2));
        PlayerPrefs.Save();
    }
    public static void AwardChampion()
    {
        PlayerPrefs.SetInt(ChampionKey, 1);
        PlayerPrefs.Save();
    }
}
