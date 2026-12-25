using System;


/// <summary>Local head-to-head championship. Each completed round is scored once.</summary>
[Serializable]
public sealed partial class Championship
{
    public const int Rounds = 3;
    const string Key = "KambalaLegends.Championship.v1";
    public int version = 1;
    // Older v1 saves have no division field and resume in the opening cup.
    public int division;
    public const int Divisions=3;
    public string Title => CupName(division);
    public string NextTitle => CupName(division+(Promoted ? 1 : 0));
    static string CupName(int tier) => tier==0 ? "Village Cup" : tier==1 ? "District Cup" : "Legends Cup";
    public bool Promoted => Champion && division<Divisions-1;

    public Championship NextCup()
    {
        if(!Complete || !Valid()) throw new InvalidOperationException("Finish this cup first.");
        return new Championship {division=division+(Promoted ? 1 : 0)};
    }

    public int completedRounds;
    public int playerPoints;
    public int rivalPoints;
    public bool Complete => completedRounds >= Rounds;
    public bool Champion => Complete && playerPoints > rivalPoints;

    public bool Valid() => version == 1 && division>=0 && division<Divisions && completedRounds >= 0 && completedRounds <= Rounds &&
        playerPoints >= 0 && rivalPoints >= 0 && playerPoints % 2 == completedRounds % 2 &&
        rivalPoints % 2 == completedRounds % 2 && playerPoints + rivalPoints == completedRounds * 4 &&
        playerPoints >= completedRounds && rivalPoints >= completedRounds;

    public bool RecordRound(int round, bool won)
    {
        if (!Valid() || Complete || round != completedRounds) return false;
        playerPoints += won ? 3 : 1;
        rivalPoints += won ? 1 : 3;
        completedRounds++;
        return true;
    }

}
