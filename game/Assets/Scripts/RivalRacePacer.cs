using System;

/// <summary>Fictional pairs using the same attribute combinations offered in the stable.</summary>
public sealed class RivalTeam
{
    public readonly string Pair, Jockey, Strategy;
    public readonly TeamPace Pace;
    RivalTeam(string pair,string jockey,string strategy,TeamPace pace)
    {
        Pair=pair; Jockey=jockey; Strategy=strategy; Pace=pace;
    }
    static readonly RivalTeam[] Teams={
        new RivalTeam("Kari + Kenda","Naveen","Fast start, fades late",TeamPace.For(0,3,0)),
        new RivalTeam("Belli + Kallu","Dinesh","Steady through midcourse",TeamPace.For(1,3,1)),
        new RivalTeam("Varuna + Vayu","Pradeep","Saves a final surge",TeamPace.For(1,2,0))
    };
    public static RivalTeam At(int round) => Teams[Math.Clamp(round,0,Teams.Length-1)];
}

/// <summary>Decisions use only this lane's clock, energy and terrain. No opponent position input.</summary>
public sealed class RivalRacePacer
{
    float elapsed,boost,speed,stamina=1,steer,nextCorrection;
    int beat;
    PairDrive drive;
    public PairDrive Drive => drive;
    public RivalRacePacer Copy() => (RivalRacePacer)MemberwiseClone();
    public float Speed => speed;
    public float Stamina => stamina;
    public float Distance { get; private set; }
    public float Balance { get; private set; }

    public void Reset()
    {
        elapsed=boost=speed=steer=nextCorrection=Distance=Balance=0;
        stamina=1;
        drive.Reset(1);
        beat=0;
    }

    public void Tick(float dt,float courseLength,int round,int division=0,int gear=0)
    {
        if(!(dt>0) || float.IsInfinity(dt) || !(courseLength>0) || float.IsInfinity(courseLength)) return;
        if(Distance>=courseLength)
        {
            speed=TeamPace.Approach(speed,0,7f*dt);
            Distance+=speed*dt;
            return;
        }
        round=Math.Clamp(round,0,2);
        division=Math.Clamp(division,0,2);
        var stats=RivalTeam.At(round).Pace;
        if(elapsed==0) drive.Reset(stamina);
        if(elapsed==0) speed=RaceLaunchTiming.SpeedFor(round==0
            ? RaceLaunchTiming.Rating.OnTime : RaceLaunchTiming.Rating.None);
        elapsed+=dt;
        boost=TeamPace.Approach(boost,0,.12f*dt);

        // Less experienced runners skip more beats. Good taps arrive late, never early rewards.
        int next=beat+1;
        int accuracy=round==0 ? 3+division*2 : round==1 ? 6+division*2 : 6+division;
        int precision=round==0 ? division : round==1 ? division+1 : 1+division;
        bool perfect=(next*3+1)%10<precision;
        float due=next*RaceRhythm.BeatPeriod+(perfect?0:.155f);
        if(elapsed>=due)
        {
            beat=next;
            if((beat*7+2)%10<accuracy)
                TeamPace.Tap(ref stamina,ref boost,RaceRhythm.Judge(elapsed),stats);
        }
        if(elapsed>=nextCorrection)
        {
            nextCorrection=elapsed+.35f-.08f*division;
            steer=Math.Abs(Balance)>.2f ? -Math.Sign(Balance) : 0;
        }
        Balance=LaneBalance.Step(Balance,Distance,speed,steer,1,dt,drive.Drift);
        float progress=Distance/courseLength;
        bool surge=round==0 ? progress<.49f || progress>.62f-.04f*division :
                   round==1 ? stamina>.09f || progress>.64f || elapsed%2.2f<1.43f :
                   progress>.86f || stamina>.25f || elapsed%1.45f<.50f;
        drive.Step(ref stamina,ref speed,surge,boost,Balance,stats,elapsed,Distance,dt,gear);
        Distance+=speed*dt;
    }
}

