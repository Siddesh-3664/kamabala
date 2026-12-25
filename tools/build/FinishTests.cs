using System;
static class FinishTests
{
    static void Check(bool ok, string reason)
    {
        if (!ok) throw new Exception(reason);
        Console.WriteLine("PASS " + reason);
    }
    public static void Main()
    {
        var line = new RaceFinish(150);
        line.Sample(12, .02f, 117,117.2f,149.9f,150.1f);
        Check(!line.Complete && line.RivalMs == 11990,"rival alone cannot set a player time");
        line.Sample(16,.02f,149.95f,150.15f,159,159);
        Check(line.Complete && !line.Won && !line.Tied && line.PlayerMs == 15985 && line.RivalMs == 11990,"separate lane times survive run-out");
        line.Reset(false);
        line.Sample(14,.02f,149.95f,150.05f,149.8f,150.1f);
        Check(line.Won && line.PlayerMs == 13990 && line.RivalMs == 13993,"earlier crossing beats larger overshoot");
        line.Reset(false);
        line.Sample(14,.02f,149.9f,150.1f,149.9f,150.1f);
        Check(line.Tied && !line.Won,"equal millisecond times require rerun");
        line.Reset(true);
        line.Sample(16,.02f,149.9f,150,149,151);
        Check(line.Complete && !line.Won && !line.Tied && line.PlayerMs==16000 && line.RivalMs==0,"solo crossing at boundary");
        line.Reset(false);
        line.Sample(15,.02f,149.9f,150.1f,140,140.1f);
        Check(line.Won && line.RivalMs==0,"player wins before rival");
        line.Sample(16,.02f,160,161,149,151);
        Check(line.Won && line.RivalMs==15990 && line.PlayerMs==14990,"late rival cannot change winner");
        line.Sample(17,.02f,149,151,149,151);
        Check(line.RivalMs==15990 && line.PlayerMs==14990,"duplicate beam ignored");
        foreach(int fps in new[]{30,60,90,120})
        {
            var clock=new RaceStepClock();
            line.Reset(false);
            int step=0;
            while(!line.Complete && step<1200)
            {
                clock.AddFrame(1f/fps);
                while(clock.TryStep(out float dt))
                {
                    step++;
                    line.Sample(step*dt,dt, (step-1)*dt*11,step*dt*11,0,0);
                }
            }
            Check(line.PlayerMs==13636,"fixed simulation at "+fps+" FPS");
        }
    }
}
