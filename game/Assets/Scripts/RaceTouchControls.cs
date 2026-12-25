using UnityEngine;

/// <summary>Maps independent fingers to the same rectangles drawn by the race HUD.</summary>
public static class RaceTouchControls
{
    static GUIStyle label, small;
    static readonly Color Rest = new Color(.018f,.113f,.12f,.87f);
    static readonly Color Pressed = new Color(.035f,.35f,.31f,.96f);

    public static void Draw(float width,float height,bool assisted,float beatDistance)
    {
        if(Event.current.type!=EventType.Repaint) return;
        label ??= new GUIStyle(GUI.skin.label) { alignment=TextAnchor.MiddleCenter,
            fontStyle=FontStyle.Bold,fontSize=21,padding=new RectOffset() };
        label.normal.textColor=RaceHud.Ivory;
        small ??= new GUIStyle(label) { fontSize=15 };
        var layout=GetLayout(width,height);
        bool surge=false, rhythm=false, left=false, right=false;
        var canvas=RaceCanvas.Current;
        for(int i=0;i<Input.touchCount;i++)
        {
            var touch=Input.GetTouch(i);
            if(touch.phase==TouchPhase.Ended || touch.phase==TouchPhase.Canceled) continue;
            var p=canvas.Touch(touch.position);
            surge |= layout.surge.Contains(p);
            rhythm |= layout.rhythm.Contains(p);
            left |= layout.left.Contains(p);
            right |= layout.right.Contains(p);
        }
        Key(layout.surge,surge,true);
        LocalizedUI.Label(layout.surge,"HOLD\nSURGE",label);
        var beat=layout.rhythm;
        Key(beat,rhythm,beatDistance<=RaceRhythm.PerfectWindow);
        LocalizedUI.Label(new Rect(beat.x,beat.y+4,beat.width,40),assisted?"HOLD RHYTHM":"TAP ON BEAT",label);
        RaceHud.BeatRail(new Rect(beat.x+22,beat.yMax-17,beat.width-44,6),beatDistance);
        Direction(layout.left,left,-1);
        Direction(layout.right,right,1);
    }

    static void Key(Rect rect,bool pressed,bool accent)
    {
        RaceHud.Round(rect,pressed || accent ? RaceHud.Gold : new Color(.78f,.92f,.87f,.60f),18);
        float inset=pressed ? 4 : 2;
        RaceHud.Round(new Rect(rect.x+inset,rect.y+inset,rect.width-2*inset,rect.height-2*inset),
            pressed ? Pressed : Rest,18-inset);
    }

    static void Direction(Rect rect,bool pressed,int sign)
    {
        Key(rect,pressed,false);
        var pivot=new Vector2(rect.center.x+sign*11,rect.center.y-12);
        var previous=GUI.matrix;
        for(int side=-1;side<=1;side+=2)
        {
            GUIUtility.RotateAroundPivot(40f*side,pivot);
            RaceHud.Round(new Rect(pivot.x-(sign>0 ? 28 : 3),pivot.y-3,31,6),RaceHud.Gold,3);
            GUI.matrix=previous;
        }
        LocalizedUI.Label(new Rect(rect.x,rect.center.y+11,rect.width,26),"Balance",small);
    }

    public struct Layout
    {
        public Rect surge, rhythm, left, right;
    }

    public static Layout GetLayout(float width, float height)
    {
        float buttonH = Mathf.Clamp(height * .18f, 90f, 160f);
        float buttonW = Mathf.Clamp(width * .22f, 190f, 320f);
        float sideW = Mathf.Clamp(width * .095f, 84f, 130f);
        float y = height - buttonH - 38f;
        return new Layout {
            surge = new Rect(width - buttonW - 28f, y, buttonW, buttonH),
            rhythm = new Rect(width - buttonW - 28f, y - 82f, buttonW, 66f),
            left = new Rect(26f, y, sideW, buttonH),
            right = new Rect(36f + sideW, y, sideW, buttonH)
        };
    }

    public static Vector2 ToGui(Vector2 screenPoint, Rect safe, float width, float height)
    {
        return new Vector2((screenPoint.x - safe.xMin) / Mathf.Max(1f, safe.width) * width,
            (safe.yMax - screenPoint.y) / Mathf.Max(1f, safe.height) * height);
    }
}
