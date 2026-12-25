using UnityEngine;

public static class ScreenLayoutValidation
{
    public static void Run()
    {
        int cases=0;
        foreach(var size in new[]{new Vector2(800,360),new Vector2(960,540),new Vector2(1024,768),new Vector2(1280,720),new Vector2(2400,1080),new Vector2(3120,1440)})
        foreach(int inset in new[]{0,36})
        {
            var safe=new Rect(inset,12,size.x-inset-8,size.y-20);
            var ui=new RaceCanvas(safe,size.y);
            var layout=RaceTouchControls.GetLayout(ui.width,ui.height);
            float k=Mathf.Clamp(ui.height/720f,.75f,1.5f);
            var buttons=new[]{layout.left,layout.right,layout.surge,layout.rhythm,new Rect(ui.width-212*k,64*k,196*k,42*k),new Rect(ui.width-212*k,112*k,196*k,46*k)};
            foreach(var rect in buttons)
            {
                if(rect.xMin<0 || rect.yMin<0 || rect.xMax>ui.width || rect.yMax>ui.height) throw new System.Exception("Control outside screen");
                foreach(var other in buttons)
                    if(other!=rect && other.Overlaps(rect)) throw new System.Exception("Overlapping touch targets");
                Vector2 physical=ui.matrix.MultiplyPoint3x4(rect.center);
                physical.y=size.y-physical.y;
                if(!safe.Contains(physical) || Vector2.Distance(ui.Touch(physical),rect.center)>.02f)
                    throw new System.Exception("Touch and display mapping disagree");
            }
            cases++;
        }
        Debug.Log($"SCREEN_LAYOUT_PASS cases={cases}");
    }
}

