using UnityEngine;

/// <summary>Local race effects with one ambience bed and a bounded pool per animal.</summary>
public sealed class PrototypeRaceAudio : MonoBehaviour
{
    const string VolumeKey = "KambalaLegends.AudioVolume.v1";
    static float volume = -1f;
    static AudioClip[] hoofClips;
    static PrototypeRaceAudio course;
    static AudioClip tap;
    AudioSource ambience, feedback;
    AudioSource[] hoofSources;
    readonly float[] gains=new float[3];
    int nextSource, lastClip=-1;
    System.Random variation;
    float lastImpact=-1f, mix=1f, activity;
    public static AudioSource Announcer { private get; set; }

    public static float Volume
    {
        get
        {
            if (volume < 0f) volume = Mathf.Clamp01(PlayerPrefs.GetFloat(VolumeKey, .65f));
            return volume;
        }
        set
        {
            volume = Mathf.Clamp01(value);
            PlayerPrefs.SetFloat(VolumeKey, volume);
            PlayerPrefs.Save();
        }
    }

    public void InitializeAmbience()
    {
        if (ambience) return;
        course=this;
        feedback=gameObject.AddComponent<AudioSource>();
        feedback.playOnAwake=false;
        feedback.priority=64;
        if(!tap) tap=MakeTap();
        feedback.clip=tap;
        var clip = Resources.Load<AudioClip>("PrototypeAudio/CourseWindWater");
        if (!clip) return;
        ambience = gameObject.AddComponent<AudioSource>();
        ambience.clip = clip;
        ambience.loop = true;
        ambience.spatialBlend = 0f;
        ambience.volume = Volume * .21f;
        ambience.Play();
    }

    // Short, unpitched tactile click. Only a manual input can trigger it.
    static AudioClip MakeTap()
    {
        var noise=new System.Random(471);
        var samples=new float[1200];
        float low=0, body=0;
        for(int i=0;i<samples.Length;i++)
        {
            low+=.45f*((float)noise.NextDouble()*2-1-low);
            body+=.095f*(low-body);
            float attack=Mathf.Min(1,i/24f);
            samples[i]=(low*.48f+body*.52f)*attack*Mathf.Exp(-i/225f)*(1-i/(float)samples.Length);
        }
        var clip=AudioClip.Create("Manual tap",samples.Length,1,24000,false);
        clip.SetData(samples,0);
        return clip;
    }

    public static void PlayTap()
    {
        if(!course || !course.feedback || Volume<=0 || course.feedback.isPlaying) return;
        course.feedback.volume=Volume*.54f;
        course.feedback.Play();
    }

    public void InitializeHooves()
    {
        if (hoofSources != null) return;
        if (hoofClips == null)
        {
            hoofClips = new AudioClip[3];
            for (int i = 0; i < hoofClips.Length; i++) hoofClips[i] = Resources.Load<AudioClip>("PrototypeAudio/HoofWet" + i);
        }
        variation=new System.Random(GetEntityId().GetHashCode());
        hoofSources = new AudioSource[gains.Length];
        for (int i = 0; i < hoofSources.Length; i++)
        {
            var source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 1f;
            source.dopplerLevel=0f; // Camera cuts should not pitch-shift the impacts.
            source.rolloffMode = AudioRolloffMode.Linear;
            source.minDistance = 1.5f;
            source.maxDistance = 20f;
            hoofSources[i] = source;
        }
    }

    public void PlayHoof(float intensity=.65f)
    {
        if (hoofSources == null || hoofClips == null || Volume <= 0f) return;
        float now=Time.time;
        if(now-lastImpact<.035f) return;
        int slot=nextSource;
        for(int i=0;i<hoofSources.Length && hoofSources[slot].isPlaying;i++)
            slot=(slot+1)%hoofSources.Length;
        var source=hoofSources[slot];
        if(source.isPlaying) return;
        int index=lastClip<0 ? variation.Next(hoofClips.Length)
            : (lastClip+1+variation.Next(hoofClips.Length-1))%hoofClips.Length;
        var clip=hoofClips[index];
        if (!clip) return;
        lastClip=index;
        lastImpact=now;
        nextSource=(slot+1)%hoofSources.Length;
        intensity=Mathf.Clamp01(intensity);
        if(course) course.activity=Mathf.Max(course.activity,intensity);
        source.clip = clip;
        source.pitch=.86f+.085f*intensity+.12f*(float)variation.NextDouble();
        gains[slot]=Mathf.Lerp(.115f,.29f,intensity)*(.8f+.2f*(float)variation.NextDouble());
        source.volume = Volume * gains[slot] * (course ? course.mix : 1f);
        source.Play();
    }

    void Update()
    {
        if(this==course)
        {
            bool speaking=Announcer && Announcer.isPlaying;
            mix=Mathf.MoveTowards(mix,speaking ? .45f : 1f,Time.unscaledDeltaTime*(speaking ? 9f : 2f));
            activity=Mathf.MoveTowards(activity,0,Time.deltaTime*.55f);
            if(ambience) ambience.volume=Volume*mix*(.21f+.12f*activity);
        }
        if (hoofSources != null)
            for(int i=0;i<hoofSources.Length;i++)
                if(hoofSources[i].isPlaying) hoofSources[i].volume=Volume*gains[i]*(course ? course.mix : 1f);
    }
}
