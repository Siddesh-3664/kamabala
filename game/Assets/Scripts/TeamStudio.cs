using UnityEngine;

/// <summary>Cosmetics are saved by roster ID so switching lanes keeps each animal's identity.</summary>
public static class TeamStudio
{
    const string Prefix = "KambalaLegends.Studio.v1.";
    static readonly Color Gold = new Color32(244,190,96,255);
    static readonly Color Ink = new Color32(12,32,32,255);
    static readonly Color Tile = new Color32(32,63,62,255);
    static readonly Color Muted = new Color32(180,207,197,255);
    static readonly Color[] Cotton = {
        new Color32(176,55,26,255), new Color32(32,60,100,255), new Color32(23,99,85,255),
        new Color32(126,30,51,255), new Color32(225,207,163,255), new Color32(235,151,32,255)
    };
    static readonly string[] Dyes = {"Clay","Indigo","Teal","Maroon","Cream","Amber"};
    static readonly Color[] Hides = {
        Color.white, new Color(.28f,.28f,.29f), new Color(.38f,.34f,.31f),
        new Color(.44f,.45f,.46f), new Color(.49f,.41f,.35f)
    };
    static readonly string[] Coats = {"Original","Ebony","Umber","Slate","Bronze"};
    static readonly string[] Tabs = {"RUNNER","LEFT BUFFALO","RIGHT BUFFALO"};
    static GUIStyle label,button,input;
    public static int Focus { get; private set; }
    static RaceRoster.Runner Rider => RaceRoster.Jockeys[RaceRoster.Jockey];
    static RaceRoster.Animal Animal(int side) => RaceRoster.Buffaloes[side == 1 ? RaceRoster.Left : RaceRoster.Right];
    static string Key(int side) => Prefix + (side == 0 ? Rider.id : Animal(side).id) + ".";
    static string Name(int side)
    {
        string saved = PlayerPrefs.GetString(Key(side)+"name","").Trim();
        return saved.Length == 0 ? (side == 0 ? Rider.name : Animal(side).name) : saved;
    }
    public static string Runner => Name(0);
    public static string Pair => Name(1) + " + " + Name(2);
    static int Pick(string key,int count,int fallback = 0) => Mathf.Clamp(PlayerPrefs.GetInt(key,fallback),0,count-1);

    public static void Apply(Transform playerPair)
    {
        if (!playerPair) return;
        var motion = playerPair.GetComponent<PrototypePairMotion>();
        if (!motion) return;
        var block = new MaterialPropertyBlock();
        for (int side=0; side<=2; side++)
        {
            if (side>0 && (motion.buffaloAnimators == null || motion.buffaloAnimators.Length<side)) continue;
            var actor = side==0 ? motion.jockeyAnimator : motion.buffaloAnimators[side-1];
            if (!actor) continue;
            string key = Key(side);
            foreach (var mesh in actor.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var slots = mesh.sharedMaterials;
                for (int i=0;i<slots.Length;i++)
                {
                    var mat=slots[i];
                    if (!mat || !mat.HasProperty("_Color")) continue;
                    Color tint;
                    if (side>0)
                    {
                        if (!mat.shader || mat.shader.name!="Kambala/Buffalo Hide") continue;
                        int coat=Pick(key+"coat",Hides.Length);
                        tint=coat==0 ? Animal(side).hideTint : Hides[coat];
                    }
                    else if (mat.name.Contains("Headband")) tint=Cotton[Pick(key+"band",Cotton.Length,RaceRoster.Jockey==0?5:0)];
                    else if (mat.name.Contains("Woven_Cloth")) tint=Cotton[Pick(key+"cloth",Cotton.Length,RaceRoster.Jockey)];
                    else if (mat.name.Contains("Waistband")) tint=Cotton[Pick(key+"trim",Cotton.Length,4)];
                    else continue;
                    mesh.GetPropertyBlock(block,i);
                    block.SetColor("_Color",tint);
                    mesh.SetPropertyBlock(block,i);
                }
            }
        }
        playerPair.GetComponent<HaggaPairEquipment>()?.ApplyTeamStyle();
    }

    static void Text(Rect rect,string caption,Color color,int size=18)
    {
        label.fontSize=size;
        label.normal.textColor=color;
        GUI.Label(rect,caption,label);
    }

    static bool Button(Rect rect,string caption,bool selected=false)
    {
        RaceHud.Fill(rect,selected ? Gold : Tile);
        GUI.Label(rect,caption,selected ? darkButton : button);
        return GUI.Button(rect,GUIContent.none,GUIStyle.none);
    }
    static GUIStyle darkButton;

    static void Palette(float y,string title,string property,int fallback,Transform pair,bool coat=false)
    {
        var colors=coat ? Hides : Cotton;
        var captions=coat ? Coats : Dyes;
        string key=Key(Focus)+property;
        int selected=Pick(key,colors.Length,fallback);
        Text(new Rect(20,y,165,26),title,Muted,15);
        Text(new Rect(20,y+24,165,27),captions[selected],Color.white,20);
        for (int i=0;i<colors.Length;i++)
        {
            var rect=new Rect(185+i*70,y,62,54);
            RaceHud.Fill(rect,i==selected ? Gold : Tile);
            RaceHud.Fill(new Rect(rect.x+4,y+4,54,46),coat && i==0 ? Animal(Focus).hideTint : colors[i]);
            if (!GUI.Button(rect,new GUIContent("",captions[i]),GUIStyle.none)) continue;
            PlayerPrefs.SetInt(key,i);
            PlayerPrefs.Save();
            Apply(pair);
        }
    }

    public static void Draw(Rect area,Transform playerPair)
    {
        if (label==null)
        {
            label=new GUIStyle(GUI.skin.label){alignment=TextAnchor.MiddleLeft,fontStyle=FontStyle.Bold,richText=false};
            button=new GUIStyle(label){alignment=TextAnchor.MiddleCenter,fontSize=17};
            button.normal.textColor=Color.white;
            darkButton=new GUIStyle(button);
            darkButton.normal.textColor=Ink;
            input=new GUIStyle(GUI.skin.textField){fontSize=23,alignment=TextAnchor.MiddleLeft,richText=false,
                padding=new RectOffset(14,12,0,0)};
            input.normal.background=input.focused.background=input.hover.background=input.active.background=null;
            input.normal.textColor=input.focused.textColor=input.hover.textColor=input.active.textColor=Color.white;
        }
        GUI.BeginGroup(area);
        RaceHud.Fill(new Rect(0,0,area.width,area.height),Ink);
        for (int i=0;i<3;i++)
            if (Button(new Rect(20+195*i,14,190,55),Tabs[i],Focus==i))
            {
                GUI.FocusControl(null);
                Focus=i;
            }

        Text(new Rect(20,82,335,32),Focus==0 ? Rider.name : Animal(Focus).name,Color.white,23);
        Text(new Rect(20,112,335,28),Focus==0 ? Rider.trait : Animal(Focus).trait,Muted);
        if (Button(new Rect(369,86,231,54),Focus==0 ? "CHANGE RUNNER" : "CHANGE BUFFALO"))
        {
            GUI.FocusControl(null);
            if (Focus==0) RaceRoster.CycleJockey();
            else if (Focus==1) RaceRoster.CycleLeft();
            else RaceRoster.CycleRight();
            Apply(playerPair);
        }
        string key=Key(Focus);
        Text(new Rect(20,158,165,54),"RACE NAME",Muted,15);
        var field=new Rect(185,158,415,54);
        RaceHud.Fill(field,Tile);
        GUI.SetNextControlName(key+"name");
        string old=PlayerPrefs.GetString(key+"name",Focus==0 ? Rider.name : Animal(Focus).name);
        string next=GUI.TextField(field,old,12,input).Replace("<","").Replace(">","");
        if (next!=old) PlayerPrefs.SetString(key+"name",next);
        if (Focus==0)
        {
            Palette(234,"SHORTS","cloth",RaceRoster.Jockey,playerPair);
            Palette(306,"HEADBAND","band",RaceRoster.Jockey==0?5:0,playerPair);
            Palette(378,"WAISTBAND","trim",4,playerPair);
        }
        else
        {
            Palette(234,"HIDE","coat",0,playerPair,true);
            Text(new Rect(20,306,165,54),"PAIR ROPE",Muted,15);
            if (Button(new Rect(185,306,415,54),TeamStyle.Name+"    /    CHANGE"))
            {
                TeamStyle.Cycle();
                Apply(playerPair);
            }
            Text(new Rect(20,375,580,50),TeamStyle.ChampionUnlocked ? "Champion rope unlocked" :
                "Win the cup to unlock the champion rope.",Muted,17);
        }
        if (Button(new Rect(20,461,228,56),"RESET LOOK"))
        {
            GUI.FocusControl(null);
            foreach (string fieldName in new[]{"name","cloth","band","trim","coat"}) PlayerPrefs.DeleteKey(key+fieldName);
            PlayerPrefs.Save();
            Apply(playerPair);
        }
        if (Button(new Rect(260,461,340,56),"SAVE TEAM",true))
        {
            GUI.FocusControl(null);
            PlayerPrefs.Save();
            Apply(playerPair);
            savedUntil=Time.unscaledTime+1.75f;
        }
        if (Time.unscaledTime<savedUntil) Text(new Rect(260,518,340,20),"Team saved on this device",Gold,14);
        GUI.EndGroup();
    }
    static float savedUntil;
}
