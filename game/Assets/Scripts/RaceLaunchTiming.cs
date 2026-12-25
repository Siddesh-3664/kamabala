/// <summary>Grades the first deliberate surge press during the countdown.</summary>
public sealed class RaceLaunchTiming
{
    public enum Rating { None, Early, OnTime }
    public const float WindowSeconds = .4f;
    public Rating Result { get; private set; }

    public void Press(float countdownRemaining)
    {
        if (Result != Rating.None || countdownRemaining <= 0f) return;
        Result = countdownRemaining <= WindowSeconds ? Rating.OnTime : Rating.Early;
    }

    public static float SpeedFor(Rating result) => result == Rating.OnTime ? 3f : result == Rating.Early ? 0f : 1f;
    public float StartingSpeed => SpeedFor(Result);
}
