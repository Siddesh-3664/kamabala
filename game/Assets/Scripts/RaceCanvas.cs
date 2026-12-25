using UnityEngine;

/// <summary>Uniform landscape scale shared by immediate-mode UI and raw touch coordinates.</summary>
public readonly struct RaceCanvas
{
    public readonly float width,height;
    public readonly Matrix4x4 matrix;
    readonly Rect safe;
    public RaceCanvas(Rect area,float screenHeight)
    {
        safe=area;
        float scale=Mathf.Max(.01f,Mathf.Min(area.width/1120f,area.height/720f));
        width=area.width/scale;
        height=area.height/scale;
        matrix=Matrix4x4.TRS(new Vector3(area.xMin,screenHeight-area.yMax,0),Quaternion.identity,new Vector3(scale,scale,1));
    }
    public Vector2 Touch(Vector2 pixel)=>RaceTouchControls.ToGui(pixel,safe,width,height);
    public static RaceCanvas Current => new RaceCanvas(Screen.safeArea,Screen.height);
}
