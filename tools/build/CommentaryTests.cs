using System;
class CommentaryTests
{
    static void Check(bool pass,string test)
    {
        if(!pass) throw new Exception(test);
        Console.WriteLine("PASS "+test);
    }
    static void Main()
    {
        Check(RaceCalls.SignalMask(false,false,false,false)==0,"no green lamps before start");
        Check(RaceCalls.SignalMask(true,false,false,false)==3,"both lanes launched");
        Check(RaceCalls.SignalMask(true,false,false,true)==11,"rival beam first");
        Check(RaceCalls.SignalMask(true,true,true,true)==5,"solo ignores hidden beam");
        Check(RaceCalls.SignalMask(true,false,true,true)==15,"two finish crossings");
        var c=new RaceCalls();
        Check(c.Current==RaceCalls.Cue.Ready,"staged ready");
        c.Step(.2f,1,0,150,false,false);
        Check(c.Current==RaceCalls.Cue.Start,"start cue");
        c.Step(4,31,32,150,false,false);
        Check(c.Current==RaceCalls.Cue.Close,"close pair");
        c.Step(4.1f,33,37,150,false,false);
        Check(c.Current==RaceCalls.Cue.None,"outdated gap removed");
        c.Step(7,61,64,150,false,false);
        Check(c.Current==RaceCalls.Cue.Rival,"rival ahead");
        c.Step(9,83,80,150,false,false);
        Check(c.Current==RaceCalls.Cue.Player,"lead changes");
        c.Step(13,126,124,150,false,false);
        Check(c.Current==RaceCalls.Cue.Last25,"last 25 metres");
        c.Step(16,143,150,150,false,true);
        Check(c.Current==RaceCalls.Cue.RivalFinish,"rival crossed with player still running");
        c.Finish(false,false,false);
        Check(c.Current==RaceCalls.Cue.Loss,"loss at own finish");
        c.Reset();
        c.Step(4,32,100,150,true,false);
        Check(c.Current==RaceCalls.Cue.None,"solo hides rival");
        c.Step(8,75,200,150,true,false);
        Check(c.Current==RaceCalls.Cue.Half,"solo midpoint");
        c.Finish(true,false,false);
        Check(c.Current==RaceCalls.Cue.Solo,"solo result");
        c.Finish(false,false,true);
        Check(c.Current==RaceCalls.Cue.Tie,"tie rerun");
        c.Finish(false,true,false);
        Check(c.Current==RaceCalls.Cue.Win,"win");
        c.Reset();
        Check(c.Current==RaceCalls.Cue.Ready,"replay reset");
    }
}
