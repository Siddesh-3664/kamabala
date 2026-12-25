using System;

// Practice venue settings, in metres. Each trial gets one pass under the target.
public static class BoardTrial
{
    public const float Banner=100f, Mark=2.12f;
    public static float Height(float speed,float balance) =>
        Math.Clamp(.032f*speed*speed*(1-.55f*Math.Abs(balance)),0,4);
    public static bool Hit(float from,float to,float plume,float balance) =>
        from<Banner && to>=Banner && plume>=Mark && Math.Abs(balance)<=.42f;
    public static float Drag(int gear,float balance) =>
        gear==0?0:gear==1?.26f+.45f*Math.Abs(balance):.17f+1.45f*balance*balance;
}

public readonly struct TeamPace
{
        public readonly int leftId,rightId;
        public readonly float launchAcceleration, topSpeedOffset, staminaDrain, rhythmGain, balancePenaltyFactor;
        public TeamPace(float launchAcceleration, float topSpeedOffset, float staminaDrain,
                         float rhythmGain, float balancePenaltyFactor,int leftId=0,int rightId=1)
        {
            this.leftId=leftId; this.rightId=rightId;
            this.launchAcceleration = launchAcceleration;
            this.topSpeedOffset = topSpeedOffset;
            this.staminaDrain = staminaDrain;
            this.rhythmGain = rhythmGain;
            this.balancePenaltyFactor = balancePenaltyFactor;
        }

    public static TeamPace For(int left, int right, int jockey)
    {
        // Bonuses are deliberately small; rhythm and steering still determine the race.
        float launch = jockey == 0 ? .15f : 0f;
        float speed = 0f, drain = 0f, rhythm = 0f;
        float balance = jockey == 1 ? .94f : 1f;
        for (int side = 0; side < 2; side++)
        {
            int animal = side == 0 ? left : right;
            switch (animal)
            {
                case 0: launch += .35f; drain += .01f; break;
                case 1: launch -= .15f; speed += .10f; break;
                case 2: rhythm += .06f; break;
                case 3: balance *= .92f; speed -= .08f; break;
            }
        }
        return new TeamPace(launch, speed, drain, rhythm, balance,left,right);
    }

    public static float Approach(float value,float target,float change) =>
        value + Math.Clamp(target-value,-change,change);

    public static void Tap(ref float stamina, ref float boost, RaceRhythm.Rating rating, TeamPace team)
    {
        if(rating==RaceRhythm.Rating.Miss)
        {
            boost=Math.Max(0,boost-.35f);
            stamina=Math.Max(0,stamina-.018f);
            return;
        }
        bool perfect=rating==RaceRhythm.Rating.Perfect;
        boost=Math.Min(1.8f,boost+(perfect?.42f:.2f)+team.rhythmGain);
        if(perfect) stamina=Math.Min(1,stamina+.025f);
    }

}

// Both lanes sample the same spatial surface. Coefficients are tuning values, not measurements.
public struct PairDrive
{
    public struct Animal
    {
        public float Energy,Slip,Effort,Pull;
        public void Advance(int id,float side,float speed,float distance,float balance,bool surge,
            float recovery,float elapsed,float dt)
        {
            float mud=.5f+.29f*MathF.Sin(distance*.38f+side*.53f)+.21f*MathF.Sin(distance*.91f+side);
            float load=Math.Max(0,side*balance);
            float gripLoss=(.16f*mud+.42f*load*load)*(id==3?.74f:1)*Math.Clamp(speed/8,0,1);
            Slip=TeamPace.Approach(Slip,gripLoss,dt*2.4f);
            float drain=.18f+(id==0?.017f:id==1?-.006f:0)+.026f*Slip+.009f*load;
            Energy=Math.Clamp(Energy+recovery+(surge?-drain:id==2?.134f:.12f)*dt,0,1);
            float response=id==0?5:id==1?3.7f:4;
            Effort=TeamPace.Approach(Effort,(surge?1:.48f)*(.68f+.32f*Energy),dt*response);
            float demand=(surge?8+5*Energy:5+2*Energy)-Slip*1.45f;
            if(id==0 && elapsed<2) demand+=.22f;
            if(id==1) demand+=.1f;
            Pull=TeamPace.Approach(Pull,demand,dt*(surge?7:3)*(1-.25f*Slip));
        }
    }
    public Animal Left,Right;
    public float Tension {get;private set;}
    public float Drift => Math.Clamp((Left.Pull-Right.Pull)*.055f,-.13f,.13f);
    public void Reset(float energy)
    {
        this=default;
        Left.Energy=Right.Energy=energy;
    }
    public void Step(ref float energy,ref float speed,bool surge,float boost,float balance,
        TeamPace team,float elapsed,float distance,float dt,int gear=0)
    {
        if(dt<=0) return;
        if(elapsed<=dt*1.01f) Left.Pull=Right.Pull=speed;
        float recovery=energy-(Left.Energy+Right.Energy)*.5f;
        Left.Advance(team.leftId,-1,speed,distance,balance,surge,recovery,elapsed,dt);
        Right.Advance(team.rightId,1,speed,distance,balance,surge,recovery,elapsed,dt);
        energy=(Left.Energy+Right.Energy)*.5f;
        Tension=Math.Clamp(Math.Abs(Left.Pull-Right.Pull)*.4f+Math.Abs(Left.Slip-Right.Slip)*.75f,0,1);
        float lean=Math.Clamp((Math.Abs(balance)-.58f)/.42f,0,1);
        float drag=2.5f*lean*lean*(3-2*lean)*team.balancePenaltyFactor;
        float target=(Left.Pull+Right.Pull)*.5f+boost+team.topSpeedOffset-drag-.65f*Tension-BoardTrial.Drag(gear,balance);
        float acceleration=surge?7+(elapsed<3?team.launchAcceleration:0):3;
        speed=TeamPace.Approach(speed,Math.Clamp(target,0,14.9f),acceleration*dt);
    }
}
