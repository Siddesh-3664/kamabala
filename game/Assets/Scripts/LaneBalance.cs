using System;

/// <summary>Spatial changes in lane resistance push the team off centre at speed.</summary>
public static class LaneBalance
{
    public static float Step(float value,float distance,float speed,float input,float sensitivity,float dt,float drift=0)
    {
        float pull=(.72f*MathF.Sin(distance*.127f)+.19f*MathF.Sin(distance*.321f))
            * Math.Clamp((speed-2f)/7f,0f,1f);
        float corrected=value+dt*(pull+drift+Math.Clamp(input,-1,1)*1.5f*sensitivity);
        return Math.Clamp(TeamPace.Approach(corrected,0,dt*.16f),-1,1);
    }
}
