using UnityEngine;

/// <summary>Offline, shaped race captions. Independent of the menu language.</summary>
public sealed class RaceCaptions
{
    const string Pref="KambalaLegends.Calls.v1";
    static readonly string[] Languages={"English","Kannada","Tulu (draft)","Off"};
    static readonly string[] English={"","Get ready","The race is on!","Neck and neck!","Your pair leads",
        "Rivals in front","Halfway there","25 m to go","Rivals across! Keep going","Your pair wins!",
        "Rivals win","Level finish. Race again","Time trial complete"};
    readonly Texture2D[] labels=new Texture2D[English.Length];
    readonly AudioClip[] clips=new AudioClip[English.Length];
    AudioSource speaker;
    bool suspended;
    RaceCalls.Cue previous;
    int language=-1;
    public void Initialize(GameObject host)
    {
        speaker=host.AddComponent<AudioSource>();
        speaker.playOnAwake=false;
        speaker.spatialBlend=0;
        speaker.priority=32;
        PrototypeRaceAudio.Announcer=speaker;
        Load();
    }

    // A single short take per cue, played once and never queued over the next call.
    public void Announce(RaceCalls.Cue cue,bool paused)
    {
        if(!speaker) return;
        if(paused)
        {
            if(!suspended) speaker.Pause();
            suspended=true;
            return;
        }
        if(suspended) { speaker.UnPause(); suspended=false; }
        speaker.volume=PrototypeRaceAudio.Volume;
        if(cue==previous) return;
        previous=cue;
        speaker.Stop();
        speaker.clip=clips[(int)cue];
        if(speaker.clip && speaker.volume>0) speaker.Play();
    }

    GUIStyle style;
    string button;
    public void Load()
    {
        int chosen=Mathf.Clamp(PlayerPrefs.GetInt(Pref,LocalizedUI.Kannada ? 1 : 0),0,3);
        if(chosen==language) return;
        if(speaker) { speaker.Stop(); speaker.clip=null; }
        previous=RaceCalls.Cue.None;
        System.Array.Clear(clips,0,clips.Length);
        if(chosen!=3)
        {
            string tag=chosen==1 ? "kn" : chosen==2 ? "tcy" : "en";
            foreach(var clip in Resources.LoadAll<AudioClip>("RaceVoices/"+tag))
                if(System.Enum.TryParse(clip.name,out RaceCalls.Cue id) && (int)id>0 && (int)id<clips.Length)
                    clips[(int)id]=clip;
        }
        language=chosen;
        button="Race captions   "+Languages[chosen];
        for(int i=1;i<labels.Length;i++)
            labels[i]=chosen==1 || chosen==2
                ? Resources.Load<Texture2D>("Localization/Calls/"+(chosen==1 ? "kn-" : "tcy-")+(RaceCalls.Cue)i)
                : null;
    }
    public void Selector(Rect area,GUIStyle control)
    {
        if(language<0) Load();
        if(!GUI.Button(area,button,control)) return;
        PlayerPrefs.SetInt(Pref,(language+1)%Languages.Length);
        PlayerPrefs.Save();
        Load();
    }
    public void Draw(float width,float height,RaceCalls.Cue cue,bool countdown,bool result)
    {
        if(cue==RaceCalls.Cue.None || Event.current.type!=EventType.Repaint) return;
        if(language<0) Load();
        if(language==3) return;
        float scale=Mathf.Clamp(height/720f,.75f,1.5f);
        float w=Mathf.Min(506,width-568*scale);
        float y=countdown ? 46f : result ? height*.5f-280 : 42;
        var box=new Rect((width-w)*.5f,y,w,50);
        RaceHud.Panel(box);
        var texture=labels[(int)cue];
        if(texture)
        {
            var rect=new Rect(box.x+6,box.y+1,box.width-12,box.height-2);
            GUI.DrawTexture(rect,texture,ScaleMode.ScaleToFit,true);
        }
        else
        {
            style ??= new GUIStyle(GUI.skin.label){fontSize=20,fontStyle=FontStyle.Bold,alignment=TextAnchor.MiddleCenter};
            style.normal.textColor=Color.white;
            GUI.Label(box,English[(int)cue],style);
        }
    }
}
