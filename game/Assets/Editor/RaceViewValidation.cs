using UnityEngine;
public static class RaceViewValidation
{
    public static void Run()
    {
        var clock=new RaceStepClock();
        clock.AddFrame(1f/40);
        if(!clock.TryStep(out _) || clock.TryStep(out _) || Mathf.Abs(clock.Fraction-.5f)>.0001f)
            throw new System.Exception("Render interpolation remainder failed.");
        var tape = new RaceTape();
        tape.Add(Vector3.zero, Vector3.zero, 0, 0);
        tape.Add(Vector3.forward, Vector3.right, 10, 8);
        var mid = tape.Sample(.5f / 60);
        if (mid.player.z != .5f || mid.rival.x != .5f || mid.speed != 5 || tape.Sample(10).speed != 10)
            throw new System.Exception("Replay interpolation or end clamp failed");
        for(int i=0;i<4;i++)
            if(RaceView.Offset(i).y < .3f || RaceView.Offset(i)==RaceView.Offset((i+1)%4))
                throw new System.Exception("Camera layout failed");
        tape.Clear();
        if(tape.Duration != 0) throw new System.Exception("Replay reset failed");
        Debug.Log("RACE_VIEW_VALIDATION=PASS");
    }
}
