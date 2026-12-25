using System;
using UnityEngine;

/// <summary>Fictional double round robin. Each round has one player and one simulated fixture.</summary>
public static class CoastalLeague
{
    const string Key = "KambalaLegends.CoastalLeague.v1";
    const int Heats = 6;
    [Serializable]
    sealed class Season
    {
        public int number = 1, division, titles;
        // One character per heat, from the perspective of the first team in each fixture.
        public string player = "", field = "";
    }

    static readonly string[] Tiers = { "Village", "District", "Legends" };
    static readonly int[] points = new int[4], wins = new int[4], draws = new int[4], order = new int[4];
    static Season saved;
    static Season Current
    {
        get
        {
            if (saved != null) return saved;
            try
            {
                var s = JsonUtility.FromJson<Season>(PlayerPrefs.GetString(Key, "{}"));
                if (s != null && s.number > 0 && s.division >= 0 && s.division < 3 &&
                    s.titles >= 0 && s.titles <= s.number && s.player != null && s.field != null &&
                    s.player.Length == s.field.Length && s.player.Length <= Heats &&
                    Array.TrueForAll((s.player+s.field).ToCharArray(), c => c=='W' || c=='D' || c=='L'))
                    saved = s;
            }
            catch (ArgumentException) { }
            saved ??= new Season();
            Rebuild();
            return saved;
        }
    }
    static void Save()
    {
        PlayerPrefs.SetString(Key, JsonUtility.ToJson(saved));
        PlayerPrefs.Save();
    }

    static int Played => Current.player.Length;
    public static int Division => Current.division;
    public static bool Complete => Played == Heats;
    public static int RivalIndex => Played % 3;
    static bool First => points[0] == points[order[0]];
    public static string Summary => Complete
        ? (First ? (points[order[1]] == points[0] ? "Joint champions" : "Champions") : "Season complete") + $"   /   {points[0]} pts"
        : $"Heat {Played+1} of {Heats}   /   {points[0]} pts";

    public static void NewSeason()
    {
        if (!Complete) return;
        saved = new Season { number = Current.number + 1, titles = Current.titles,
            division = Mathf.Min(2, Division + (First ? 1 : 0)) };
        Rebuild();
        Save();
    }

    // The off-screen heat uses the same course, step size, stats and strategy as the visible rival.
    static float Finish(int team)
    {
        const float dt = (float)RaceStepClock.StepSeconds;
        var runner = new RivalRacePacer();
        for (int step = 0; step < 3600; step++)
        {
            float before = runner.Distance;
            runner.Tick(dt, 150f, team, Division);
            if (runner.Distance >= 150f)
                return Mathf.Round((step + (150f-before)/(runner.Distance-before))*dt*1000f);
        }
        return float.PositiveInfinity;
    }

    public static void Record(bool won, bool tied)
    {
        if (Complete) return;
        int rival = RivalIndex;
        float a = Finish((rival+1)%3), b = Finish((rival+2)%3);
        saved.player += tied ? "D" : won ? "W" : "L";
        saved.field += a == b ? "D" : a < b ? "W" : "L";
        Rebuild();
        if (Complete && First) saved.titles++;
        Save();
    }

    static void Score(int a, int b, char result)
    {
        if (result == 'D')
        {
            draws[a]++; draws[b]++;
            points[a]++; points[b]++;
            return;
        }
        int winner = result == 'W' ? a : b;
        wins[winner]++;
        points[winner] += 3;
    }
    static void Rebuild()
    {
        for (int i=0; i<4; i++)
        {
            points[i] = wins[i] = draws[i] = 0;
            order[i] = i;
        }
        for (int i=0; i<saved.player.Length; i++)
        {
            Score(0, i%3+1, saved.player[i]);
            Score((i+1)%3+1, (i+2)%3+1, saved.field[i]);
        }
        Array.Sort(order, (a,b) => points[b] == points[a] ? a.CompareTo(b) : points[b].CompareTo(points[a]));
    }

    static GUIStyle label;
    static readonly Color Gold = new Color(.99f,.78f,.40f), Muted = new Color(.67f,.82f,.78f);
    static void Text(float x, float y, float width, string text, int size, Color color)
    {
        label ??= new GUIStyle(GUI.skin.label) { fontStyle=FontStyle.Bold, alignment=TextAnchor.MiddleLeft,
            clipping=TextClipping.Clip, wordWrap=false, richText=false };
        label.fontSize = size;
        label.normal.textColor = color;
        GUI.Label(new Rect(x,y,width,32),text,label);
    }
    public static void Draw(Rect area)
    {
        if (Event.current.type != EventType.Repaint) return;
        GUI.BeginGroup(area);
        int count = Played;
        Text(12,0,410,$"{Tiers[Division]} league   /   Season {Current.number}",24,Color.white);
        Text(459,0,150,$"Titles   {Current.titles}",18,Gold);
        Text(12,36,275,"STANDINGS",14,Muted);
        string[] headings = { "P", "W", "D", "L", "PTS" };
        for (int i=0; i<5; i++) Text(310+i*62,36,52,headings[i],15,Muted);
        int rank = 1;
        for (int i=0; i<4; i++)
        {
            int team = order[i], y = 72+i*40;
            if (i>0 && points[team]!=points[order[i-1]]) rank = i+1;
            RaceHud.Fill(new Rect(4,y-2,area.width-8,36),team==0 ? new Color(.12f,.34f,.31f) : new Color(.05f,.16f,.16f,.85f));
            Text(14,y,33,rank.ToString(),17,Muted);
            Text(52,y,250,team==0 ? "Your pair" : RivalTeam.At(team-1).Pair,19,team==0 ? Gold : Color.white);
            Text(310,y,52,count.ToString(),18,Muted);
            Text(372,y,52,wins[team].ToString(),18,Color.white);
            Text(434,y,52,draws[team].ToString(),18,Color.white);
            Text(496,y,52,(count-wins[team]-draws[team]).ToString(),18,Color.white);
            Text(558,y,52,points[team].ToString(),19,Gold);
        }
        Text(12,234,600,"Win 3   /   Draw 1   /   Loss 0      Equal points share rank.",16,Muted);
        for (int i=0; i<Heats; i++)
        {
            float x = 6+i*101;
            RaceHud.Fill(new Rect(x,275,96,39),i==count ? new Color(.28f,.27f,.16f) : new Color(.07f,.21f,.21f));
            Text(x+10,278,85,$"{i+1}    "+(i<count ? Current.player[i].ToString() : i==count ? "Next" : "-"),16,i==count ? Gold : Color.white);
        }
        if (Complete)
        {
            Text(12,325,600,Summary,22,Gold);
            Text(12,362,600,First ? (Division<2 ? $"Promoted to the {Tiers[Division+1]} league" : "Defend your Legends title next season") : "Take first place next season to win the title.",18,Muted);
        }
        else
        {
            var opponent = RivalTeam.At(RivalIndex);
            Text(12,325,600,$"Heat {count+1}   /   {opponent.Pair}   /   {opponent.Jockey}",21,Gold);
            Text(12,362,600,opponent.Strategy,18,Color.white);
            Text(12,398,600,"Other heat    "+RivalTeam.At((RivalIndex+1)%3).Pair+"   vs   "+RivalTeam.At((RivalIndex+2)%3).Pair,16,Muted);
        }
        GUI.EndGroup();
    }
}
