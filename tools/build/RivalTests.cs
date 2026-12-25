using System;
static class RivalTests
{
    static int checks;
    static void Require(bool pass,string label)
    {
        if(!pass) throw new Exception(label);
        checks++;
    }
    static float Player(int skill,float initial,int a=0,int b=1,int runner=0)
    {
        var stats=TeamPace.For(a,b,runner);
        var pair=new PairDrive();
        pair.Reset(initial);
        float speed=RaceLaunchTiming.SpeedFor(RaceLaunchTiming.Rating.OnTime),energy=initial,boost=0,distance=0,balance=0;
        int last=-1;
        for(int i=1;i<2400;i++)
        {
            float dt=1f/60,time=i*dt;
            boost=Math.Max(0,boost-.12f*dt);
            float target=time-(skill==1 ? .155f : 0);
            int beat=(int)Math.Round(target/RaceRhythm.BeatPeriod);
            if(skill>0 && beat>0 && beat!=last && RaceRhythm.DistanceToBeat(target)<.009f)
            {
                last=beat;
                TeamPace.Tap(ref energy,ref boost,RaceRhythm.Judge(time),stats);
            }
            float steer=Math.Abs(balance)>.18f ? -Math.Sign(balance) : 0;
            balance=LaneBalance.Step(balance,distance,speed,steer,1,dt,pair.Drift);
            pair.Step(ref energy,ref speed,true,boost,balance,stats,time,distance,dt);
            distance+=speed*dt;
            if(distance>=150)return time-(distance-150)/speed;
        }
        throw new Exception("player DNF");
    }
    static float Trial(int rival,int tier,int fps,out float split,out float late)
    {
        var ai=new RivalRacePacer();
        var clock=new RaceStepClock();
        split=late=0;
        int step=0;
        float previous=0;
        while(ai.Distance<150 && step<2400)
        {
            clock.AddFrame(1f/fps);
            while(ai.Distance<150 && clock.TryStep(out float dt))
            {
                ai.Tick(dt,150,rival,tier);
                step++;
                if(ai.Stamina<0 || ai.Stamina>1 || Math.Abs(ai.Balance)>1 || ai.Speed<0 || ai.Speed>14.91f ||
                    step>1 && Math.Abs(ai.Speed-previous)>7.51f*dt) throw new Exception("bounds");
                previous=ai.Speed;
                if(step==180) split=ai.Distance;
                if(ai.Distance>=130) late=ai.Speed;
            }
        }
        Require(ai.Distance>=150,"rival DNF");
        float result=step/60f-(ai.Distance-150)/ai.Speed;
        for(int i=0;i<180;i++)ai.Tick(1f/60,150,rival,tier);
        Require(ai.Distance<=162 && ai.Speed==0,"run-out");
        ai.Reset();
        Require(ai.Distance==0 && ai.Stamina==1 && ai.Speed==0 && ai.Balance==0,"reset");
        return result;
    }
    public static void Main()
    {
        Require(!BoardTrial.Hit(90,95,3,0),"spray away from banner");
        Require(!BoardTrial.Hit(99,101,1.9f,0),"short spray");
        Require(!BoardTrial.Hit(99,101,3,.9f),"off centre");
        Require(BoardTrial.Hit(99,101,2.4f,.1f),"target crossing");
        Require(!BoardTrial.Hit(101,102,3,0),"past target");
        Require(BoardTrial.Height(11,0)>BoardTrial.Height(7,0),"speed builds plume");
        Require(BoardTrial.Drag(0,.9f)==0 && BoardTrial.Drag(2,.9f)>BoardTrial.Drag(2,0),"board stability");
        var pair=new PairDrive();
        pair.Reset(1);
        float energy=1,speed=3;
        for(int i=1;i<=180;i++)
            pair.Step(ref energy,ref speed,true,0,.75f,TeamPace.For(0,3,0),i/60f,i*.13f,1f/60);
        Require(pair.Left.Energy!=pair.Right.Energy && pair.Left.Slip!=pair.Right.Slip,"separate animal loads");
        Require(pair.Left.Effort!=pair.Right.Effort && pair.Tension>0,"loaded coupling");
        Require(Math.Abs(energy-(pair.Left.Energy+pair.Right.Energy)*.5f)<.0001f,"team energy");
        float before=energy;
        for(int i=1;i<=120;i++)
            pair.Step(ref energy,ref speed,false,0,0,TeamPace.For(0,3,0),3+i/60f,30,1f/60);
        Require(energy>before && energy<=1,"coasting recovers");
        pair.Reset(.8f);
        Require(pair.Left.Energy==.8f && pair.Right.Energy==.8f && pair.Tension==0,"restart clears load");
        var live=new RivalRacePacer();
        for(int i=0;i<600;i++) live.Tick(1f/60,150,2,1);
        float checkpoint=live.Distance;
        var beam=live.Copy();
        for(int i=0;beam.Distance<150 && i<1800;i++) beam.Tick(1f/60,150,2,1);
        Require(live.Distance==checkpoint && beam.Distance>=150,"late beam leaves live pose alone");
        while(live.Distance<150) live.Tick(1f/60,150,2,1);
        Require(live.Distance==beam.Distance && live.Speed==beam.Speed,"finish continuation matches live lane");
        float casual=Player(0,1),good=Player(1,1),best=Player(2,1),tired=Player(2,.94f);
        Console.WriteLine($"Player  hold={casual:F3}  good={good:F3}  perfect={best:F3}  tired={tired:F3}");
        var times=new float[3,3];var splits=new float[3,3];var late=new float[3,3];
        for(int tier=0;tier<3;tier++) for(int profile=0;profile<3;profile++)
        {
            float value=Trial(profile,tier,60,out splits[tier,profile],out late[tier,profile]);
            times[tier,profile]=value;
            Console.WriteLine($"{tier} {profile} {RivalTeam.At(profile).Pair} {value:F3}s  3s={splits[tier,profile]:F2}m end={late[tier,profile]:F2}m/s");
            foreach(int fps in new[]{30,50,90,120})Require(value==Trial(profile,tier,fps,out _,out _),"render rate");
        }
        for(int t=0;t<3;t++)
        {
            Require(times[t,0]>times[t,1] && times[t,1]>times[t,2],"round progression "+t);
            Require(splits[t,0]>splits[t,2],"launch identity");
            Require(late[t,2]>late[t,0],"finisher identity");
            if(t>0)for(int i=0;i<3;i++)Require(times[t,i]<times[t-1,i],"tier progression");
        }
        Require(casual<times[0,0] && casual>times[0,1] && good>times[2,2] && tired<times[2,2],"skill and winnability");
        for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)for(int j=0;j<2;j++)
            Require(Player(2,.94f,a,b,j)<times[2,2],"roster locked out "+a+b+j);
        for(int division=0;division<3;division++) for(int mask=0;mask<8;mask++)
        {
            var cup=new Championship {division=division};
            Require(!cup.RecordRound(1,true),"skip");
            int wins=0;
            for(int i=0;i<3;i++)
            {
                bool won=(mask&(1<<i))!=0;if(won)wins++;
                Require(cup.RecordRound(i,won) && !cup.RecordRound(i,won) && cup.Valid(),"round replay");
            }
            Require(cup.Complete && cup.Champion==(wins>=2),"champion");
            var next=cup.NextCup();
            Require(next.Title==cup.NextTitle,"menu preview");
            Require(next.Valid() && next.completedRounds==0 && next.division==Math.Min(2,division+(wins>=2?1:0)),"promotion");
        }
        Require(!new Championship{division=3}.Valid(),"unknown division");
        var old=new Championship{completedRounds=1,playerPoints=3,rivalPoints=1};
        Require(old.Valid() && old.division==0 && old.RecordRound(1,true),"legacy partial cup");
        Console.WriteLine($"PASS {checks} assertions");
    }
}
