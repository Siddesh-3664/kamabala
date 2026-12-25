using UnityEngine;

public static class RaceHud
{
    internal static readonly Color Gold = new Color(.99f,.76f,.35f);
    internal static readonly Color Ivory = new Color(1,.98f,.90f);
    static readonly Color Ink = new Color(.018f,.107f,.113f,.93f);
    static readonly Color Water = new Color(.41f,.85f,.76f);
    static readonly Color Warning = new Color(1f,.57f,.39f);
    static readonly Color Rail = new Color(.17f,.30f,.31f);
    static GUIStyle caption, number, right, cue;

    public static void Fill(Rect rect, Color color)
    {
        var previous = GUI.color;
        GUI.color = color;
        GUI.DrawTexture(rect, Texture2D.whiteTexture);
        GUI.color = previous;
    }

    internal static void Round(Rect rect, Color color, float radius)
    {
        if(rect.width <= 0 || rect.height <= 0) return;
        GUI.DrawTexture(rect, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, color, 0f, radius);
    }

    public static void Panel(Rect rect)
    {
        if(Event.current.type != EventType.Repaint) return;
        Round(new Rect(rect.x,rect.y+3,rect.width,rect.height),new Color(0,0,0,.2f),12);
        Round(rect,Ink,12);
        Round(new Rect(rect.x+1,rect.y+9,3,rect.height-18),Gold,2);
    }

    static void Styles(float k)
    {
        if(caption == null)
        {
            caption = new GUIStyle(GUI.skin.label) { alignment=TextAnchor.MiddleLeft,
                fontStyle=FontStyle.Bold, padding=new RectOffset(), wordWrap=false, clipping=TextClipping.Clip };
            caption.normal.textColor = new Color(.78f,.87f,.84f);
            number = new GUIStyle(caption);
            number.normal.textColor = Ivory;
            right = new GUIStyle(number) { alignment=TextAnchor.MiddleRight };
            cue = new GUIStyle(number) { alignment=TextAnchor.MiddleCenter };
        }
        caption.fontSize = Mathf.RoundToInt(14*k);
        number.fontSize = Mathf.RoundToInt(23*k);
        right.fontSize = Mathf.RoundToInt(16*k);
        cue.fontSize = Mathf.RoundToInt(17*k);
    }

    public static void Draw(float width,float height,bool mobile,float elapsed,float distance,float length,
        float speed,float stamina,float balance,float beatDistance,string feedback)
    {
        if(Event.current.type != EventType.Repaint) return;
        float k = Mathf.Clamp(height/720f,.75f,1.5f);
        Styles(k);
        Rect At(float x,float y,float w,float h) => new Rect(x*k,y*k,w*k,h*k);
        Panel(At(16,16,264,150));
        GUI.Label(At(32,21,115,32),$"{elapsed:0.00} s",number);
        right.normal.textColor = Ivory;
        GUI.Label(At(140,23,124,30),$"{Mathf.Clamp(distance,0,length):0} / {length:0} m",right);
        Round(At(32,55,232,4),Rail,2*k);
        Round(At(32,55,232*Mathf.Clamp01(distance/Mathf.Max(length,.01f)),4),Water,2*k);
        GUI.Label(At(32,62,232,21),$"{speed:0.0} m/s",caption);
        stamina = Mathf.Clamp01(stamina);
        LocalizedUI.Label(At(32,84,120,22),"STAMINA",caption);
        right.normal.textColor = stamina < .2f ? Warning : Gold;
        GUI.Label(At(159,84,105,22),$"{Mathf.RoundToInt(stamina*100)}%",right);
        Round(At(32,108,232,6),Rail,3*k);
        Round(At(32,108,232*stamina,6),right.normal.textColor,3*k);
        LocalizedUI.Label(At(32,117,106,22),"Balance",caption);
        bool drift = Mathf.Abs(balance) > .54f;
        if(drift)
        {
            right.normal.textColor = Warning;
            GUI.Label(At(134,117,130,22),balance>0 ? (mobile?"LEFT":"LEFT   [A]") :
                (mobile?"RIGHT":"RIGHT   [D]"),right);
        }
        Round(At(32,144,232,6),Rail,3*k);
        Round(At(106,144,84,6),Water,3*k);
        Fill(At(147,141,2,12),Ink);
        Round(At(144+112*Mathf.Clamp(balance,-1,1),139,8,16),drift?Warning:Ivory,3*k);

        float x = width/k-212;
        Panel(At(x,16,196,42));
        bool hit = beatDistance <= RaceRhythm.PerfectWindow;
        bool response = !string.IsNullOrEmpty(feedback);
        cue.normal.textColor = feedback=="OFF BEAT" ? Warning : hit ? Gold : Ivory;
        LocalizedUI.Label(At(x+6,17,184,27),response ? feedback.Replace('\a','·') :
            hit ? "HIT NOW" : "KEEP THE BEAT",cue);
        BeatRail(At(x+16,46,164,5),beatDistance);
    }

    // The two runners converge at the scoring instant. The gold band is the perfect window.
    internal static void BeatRail(Rect rect,float distance)
    {
        float half = rect.width*.5f;
        float zone = half*RaceRhythm.PerfectWindow/(RaceRhythm.BeatPeriod*.5f);
        float offset = (half-3)*Mathf.Clamp01(distance/(RaceRhythm.BeatPeriod*.5f));
        Round(rect,Rail,3);
        Round(new Rect(rect.center.x-zone,rect.y,2*zone,rect.height),Gold,3);
        for(int sign=-1;sign<=1;sign+=2)
            Round(new Rect(rect.center.x+sign*offset-3,rect.y-2,6,rect.height+4),Ivory,3);
    }
}
