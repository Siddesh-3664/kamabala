using System;

// Normalized lifetime of a strike. Metres, local +Z is down the racing lane.
public readonly struct HoofWave
{
    public readonly float Radius, Height, Trail;
    public HoofWave(float age,float intensity)
    {
        float t=Math.Clamp(age,0,1), p=Math.Clamp(intensity,0,1);
        Radius=.055f+(.19f+.28f*p)*(2-t)*t;
        // Short ballistic sheet followed by a low spreading crest.
        float flight=Math.Min(1,t/.56f);
        Height=(.025f+.21f*p)*4*flight*(1-flight)+.009f*t*(1-t);
        Trail=.19f*p*t*(2-t);
    }
}

public static class MuscleActivation
{
    public static float Flex(float reach,bool front,float speed)
    {
        float load=Math.Clamp(speed/10f,0,1);
        float t=Math.Clamp(.48f+reach*(front ? -1.8f : 1.8f),0,1);
        return (22+78*load)*t*t*(3-2*t);
    }
}
