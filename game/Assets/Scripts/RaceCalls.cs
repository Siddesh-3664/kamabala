/// <summary>Race-clock captions for the live course. Pure C# so results can be checked without Unity.</summary>
public sealed class RaceCalls
{
    public enum Cue { None, Ready, Start, Close, Player, Rival, Half, Last25, RivalFinish, Win, Loss, Tie, Solo }
    public Cue Current { get; private set; } = Cue.Ready;
    Cue lastGap;
    float expires, nextGap;
    bool halfway, final, rivalDone;

    // Low two bits are start lamps. High two bits are independent finish beams.
    public static int SignalMask(bool live,bool solo,bool playerDone,bool rivalDone)
    {
        if(!live) return 0;
        return (solo ? 1 : 3) | (playerDone ? 4 : 0) | (!solo && rivalDone ? 8 : 0);
    }

    public void Reset()
    {
        Current=Cue.Ready;
        expires=nextGap=0;
        lastGap=Cue.None;
        halfway=final=rivalDone=false;
    }

    void Show(Cue cue,float time)
    {
        Current=cue;
        expires=time+1.65f;
        nextGap=time+1.95f;
    }

    public void Step(float time,float player,float rival,float length,bool solo,bool rivalCrossed)
    {
        if(time>=expires) Current=Cue.None;
        if(!solo && rivalCrossed)
        {
            if(!rivalDone) Show(Cue.RivalFinish,time);
            rivalDone=true;
            return;
        }
        if(length-player<=25f)
        {
            if(!final) Show(Cue.Last25,time);
            final=true;
            return;
        }
        if(time<1.45f) { Current=Cue.Start; return; }
        if(Current==Cue.Start) Current=Cue.None;
        if(solo)
        {
            if(!halfway && player>=length*.5f) { Show(Cue.Half,time); halfway=true; }
            return;
        }
        float gap=player-rival;
        Cue lead=gap>1.25f ? Cue.Player : gap< -1.25f ? Cue.Rival : Cue.Close;
        if(Current!=lead) Current=Cue.None;
        if(time>=3 && time>=nextGap && lead!=lastGap)
        {
            Show(lead,time);
            lastGap=lead;
        }
    }

    public void Finish(bool solo,bool won,bool tied)
    {
        Current=solo ? Cue.Solo : tied ? Cue.Tie : won ? Cue.Win : Cue.Loss;
    }
}

