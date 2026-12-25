/// <summary>Deterministic race phase and clock model, independent of Unity runtime APIs.</summary>
public sealed class RaceStateMachine
{
    public enum RacePhase { Countdown, Running, Paused, Finished }

    RacePhase phaseBeforePause;

    public RacePhase Phase { get; private set; }
    public float CountdownRemaining { get; private set; }
    public float Elapsed { get; private set; }

    public RaceStateMachine(float countdownSeconds)
    {
        CountdownRemaining = countdownSeconds > 0f ? countdownSeconds : 0f;
        Phase = CountdownRemaining > 0f ? RacePhase.Countdown : RacePhase.Running;
    }

    public void Tick(float deltaSeconds)
    {
        if (deltaSeconds <= 0f) return;
        if (Phase == RacePhase.Countdown)
        {
            CountdownRemaining -= deltaSeconds;
            if (CountdownRemaining <= 0f)
            {
                CountdownRemaining = 0f;
                Phase = RacePhase.Running;
            }
        }
        else if (Phase == RacePhase.Running)
        {
            Elapsed += deltaSeconds;
        }
    }

    public bool TogglePause()
    {
        if (Phase == RacePhase.Paused)
        {
            Phase = phaseBeforePause;
            return true;
        }
        if (Phase != RacePhase.Countdown && Phase != RacePhase.Running) return false;
        phaseBeforePause = Phase;
        Phase = RacePhase.Paused;
        return true;
    }

    public bool Finish()
    {
        if (Phase != RacePhase.Running) return false;
        Phase = RacePhase.Finished;
        return true;
    }
}

/// <summary>One simulated beam per lane. Zero indicates a lane that has not crossed.</summary>
public sealed class RaceFinish
{
    readonly float length;
    bool solo;
    public int PlayerMs { get; private set; }
    public int RivalMs { get; private set; }
    public bool Complete => PlayerMs > 0;
    public bool Tied => Complete && !solo && PlayerMs == RivalMs;
    public bool Won => Complete && !solo && (RivalMs == 0 || PlayerMs < RivalMs);

    public RaceFinish(float length) { this.length = length; }

    public void Reset(bool timeTrial)
    {
        solo = timeTrial;
        PlayerMs = RivalMs = 0;
    }

    public void Sample(float endTime, float dt, float playerFrom, float playerTo, float rivalFrom, float rivalTo)
    {
        if (!solo && RivalMs == 0)
            RivalMs = Crossing(endTime, dt, rivalFrom, rivalTo);
        if (Complete) return;
        PlayerMs = Crossing(endTime, dt, playerFrom, playerTo);
    }

    int Crossing(float endTime, float dt, float from, float to)
    {
        if (from >= length || to < length || to <= from) return 0;
        double fraction = (length - (double)from) / (to - (double)from);
        return System.Math.Max(1, (int)System.Math.Round(1000 * (endTime - dt * (1 - fraction)), System.MidpointRounding.AwayFromZero));
    }
}
