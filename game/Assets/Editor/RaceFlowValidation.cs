using UnityEditor;
using UnityEngine;

/// <summary>Dependency-free checks for race phase transitions and pause timing.</summary>
public static class RaceFlowValidation
{
    [MenuItem("Kambala/Validate Race Flow")]
    public static void Run()
    {
        int checks = 0;
        var flow = new RaceStateMachine(3f);
        Check(flow.Phase == RaceStateMachine.RacePhase.Countdown, "initial countdown"); checks++;
        flow.Tick(2f);
        Check(flow.Phase == RaceStateMachine.RacePhase.Countdown && Mathf.Approximately(flow.CountdownRemaining, 1f), "countdown holds until zero"); checks++;
        flow.Tick(1.1f);
        Check(flow.Phase == RaceStateMachine.RacePhase.Running, "countdown starts race"); checks++;
        flow.Tick(.5f);
        Check(Mathf.Approximately(flow.Elapsed, .5f), "race clock advances while running"); checks++;
        Check(flow.TogglePause() && flow.Phase == RaceStateMachine.RacePhase.Paused, "running race pauses"); checks++;
        flow.Tick(4f);
        Check(Mathf.Approximately(flow.Elapsed, .5f), "paused race clock stays frozen"); checks++;
        Check(flow.TogglePause() && flow.Phase == RaceStateMachine.RacePhase.Running, "race resumes previous phase"); checks++;
        flow.Tick(.25f);
        Check(Mathf.Approximately(flow.Elapsed, .75f), "race clock resumes"); checks++;
        Check(flow.Finish() && flow.Phase == RaceStateMachine.RacePhase.Finished, "running race finishes"); checks++;
        Check(!flow.TogglePause() && !flow.Finish(), "finished state rejects pause and duplicate finish"); checks++;
        var countdownPause = new RaceStateMachine(2f);
        Check(countdownPause.TogglePause(), "countdown pauses"); checks++;
        countdownPause.Tick(5f);
        Check(Mathf.Approximately(countdownPause.CountdownRemaining, 2f), "paused countdown stays frozen"); checks++;
        Check(countdownPause.TogglePause(), "countdown resumes"); checks++;
        countdownPause.Tick(2f);
        Check(countdownPause.Phase == RaceStateMachine.RacePhase.Running, "resumed countdown starts normally"); checks++;
        Debug.Log($"RACE_FLOW_VALIDATION_PASS checks={checks}");
    }

    static void Check(bool condition, string label)
    {
        if (!condition) throw new System.Exception("Race flow validation failed: " + label);
    }
}
