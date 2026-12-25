using System;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>Headless regression check for the playable title-to-countdown flow.</summary>
public static class PrototypeRaceFlowValidation
{
    const string RecordsKey = "KambalaLegends.RaceRecords.v1";
    const string RaceModeKey = "KambalaLegends.RaceMode";
    const string LogPath = "G:/Kamabala/kambala-legends/evidence/S07/S07-T04-time-trial-validation.log";

    public static void Run()
    {
        string priorJson = PlayerPrefs.GetString(RecordsKey, "__KAMBALA_ABSENT__");
        bool hadAssistSetting = PlayerPrefs.HasKey("KambalaLegends.AssistedRhythm");
        int priorAssistSetting = PlayerPrefs.GetInt("KambalaLegends.AssistedRhythm", 0);
        bool hadSensitivitySetting = PlayerPrefs.HasKey("KambalaLegends.BalanceSensitivity");
        float priorSensitivitySetting = PlayerPrefs.GetFloat("KambalaLegends.BalanceSensitivity", 1f);
        bool hadRaceMode = PlayerPrefs.HasKey(RaceModeKey);
        int priorRaceMode = PlayerPrefs.GetInt(RaceModeKey, 0);
        bool hadNightLighting = PlayerPrefs.HasKey("KambalaLegends.NightLighting");
        int priorNightLighting = PlayerPrefs.GetInt("KambalaLegends.NightLighting", 0);
        string report = "RACE_READY_FLOW_VALIDATION=NOT_RUN";
        GameObject host = null;
        bool failed = false;
        try
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            PlayerPrefs.SetInt("KambalaLegends.AssistedRhythm", 1);
            PlayerPrefs.SetFloat("KambalaLegends.BalanceSensitivity", 1.37f);
            PlayerPrefs.SetInt(RaceModeKey, 1);
            PlayerPrefs.SetInt("KambalaLegends.NightLighting", 1);
            host = new GameObject("RaceFlowValidation");
            PrototypeRace race = host.AddComponent<PrototypeRace>();
            Invoke(race, "Start");

            bool ready = Read<bool>(race, "readyScreen");
            bool assist = Read<bool>(race, "assistedRhythmEnabled");
            bool timeTrial = Read<bool>(race, "timeTrialMode");
            bool nightLighting = Read<bool>(race, "nightLightingEnabled");
            float sensitivity = Read<float>(race, "balanceSensitivity");
            RaceStateMachine flow = Read<RaceStateMachine>(race, "raceFlow");
            PrototypePairMotion player = Read<PrototypePairMotion>(race, "playerMotion");
            PrototypePairMotion rival = Read<PrototypePairMotion>(race, "rivalMotion");
            if (!ready || flow != null) throw new InvalidOperationException("Fresh launch did not remain at race-ready state.");
            if (!assist || Math.Abs(sensitivity - 1.37f) > .001f)
                throw new InvalidOperationException($"Saved accessibility settings were not loaded: assist={assist}; sensitivity={sensitivity:F2}.");
            if (!timeTrial) throw new InvalidOperationException("Saved time-trial mode was not loaded.");
            if (!nightLighting) throw new InvalidOperationException("Saved night-lighting mode was not loaded.");
            Light[] floodlights = Read<Light[]>(race, "raceFloodlights");
            if (floodlights == null || floodlights.Length != 8)
                throw new InvalidOperationException("Race course did not create its eight floodlights.");
            foreach (Light floodlight in floodlights)
                if (floodlight == null || !floodlight.enabled)
                    throw new InvalidOperationException("Night mode did not enable every course floodlight.");
            var officials=Read<RaceOfficials>(race,"officials");
            if(!officials || officials.Count!=5 || officials.gameObject.activeSelf)
                throw new InvalidOperationException("Incorrect judge setup at title");
            var testClock=new RaceStateMachine(1);
            officials.UpdateRace(testClock,0,0,false,false,false,false);
            if(officials.LitMask!=0) throw new InvalidOperationException("False start light");
            testClock.Tick(1);
            officials.UpdateRace(testClock,90,150,false,false,true,false);
            if(officials.LitMask!=11) throw new InvalidOperationException("Rival finish lamp");
            officials.UpdateRace(testClock,150,0,true,true,false,false);
            if(officials.LitMask!=5) throw new InvalidOperationException("Solo lamp");
            officials.UpdateRace(null,0,0,false,false,false,false);
            foreach(RaceCalls.Cue call in System.Enum.GetValues(typeof(RaceCalls.Cue)))
                if(call!=RaceCalls.Cue.None)
                    foreach(string lang in new[]{"kn-","tcy-"})
                        if(!Resources.Load<Texture2D>("Localization/Calls/"+lang+call))
                            throw new InvalidOperationException("Missing race caption "+lang+call);
            var surface = Read<MeshRenderer>(race, "laneSurface");
            var props = new MaterialPropertyBlock();
            surface.GetPropertyBlock(props);
            if (props.GetVector("_LampRow").x != 11.75f) throw new InvalidOperationException("Night reflections missing.");
            race.ApplyLightingMode(false);
            surface.GetPropertyBlock(props);
            if (props.GetVector("_LampRow") != Vector4.zero) throw new InvalidOperationException("Day reflections enabled.");
            foreach (Light floodlight in floodlights)
                if (floodlight.enabled) throw new InvalidOperationException("Day mode left a floodlight enabled.");
            race.ApplyLightingMode(true);
            foreach (Light floodlight in floodlights)
                if (!floodlight.enabled) throw new InvalidOperationException("Night mode did not restore its floodlights.");
            if (player == null || rival == null || !player.paused || !rival.paused)
                throw new InvalidOperationException("Race pair did not remain paused at the ready screen.");
            Transform rivalPair = Read<Transform>(race, "rivalPair");
            if (rivalPair == null || rivalPair.gameObject.activeSelf)
                throw new InvalidOperationException("Time-trial rival pair was visible before race start.");

            int startsBefore = RaceRecordStore.Load().racesStarted;
            Write(race, "startRaceRequested", true);
            Invoke(race, "Update");

            ready = Read<bool>(race, "readyScreen");
            flow = Read<RaceStateMachine>(race, "raceFlow");
            if (ready || flow == null || flow.Phase != RaceStateMachine.RacePhase.Countdown)
                throw new InvalidOperationException("Start request did not transition into countdown.");
            if (player.paused || rival.paused) throw new InvalidOperationException("Buffalo pair remained paused after race start.");
            var suspend = typeof(PrototypeRace).GetMethod("OnApplicationPause", BindingFlags.NonPublic | BindingFlags.Instance);
            if (suspend == null) throw new InvalidOperationException("Application suspension handler is missing.");
            suspend.Invoke(race, new object[] { true });
            suspend.Invoke(race, new object[] { true });
            suspend.Invoke(race, new object[] { false });
            if (flow.Phase != RaceStateMachine.RacePhase.Paused)
                throw new InvalidOperationException("Suspension did not leave the race paused.");
            flow.TogglePause();
            if (flow.Phase != RaceStateMachine.RacePhase.Countdown)
                throw new InvalidOperationException("Resuming did not restore the countdown.");
            Debug.Log("APPLICATION_SUSPEND_VALIDATION=PASS");
            if (rivalPair.gameObject.activeSelf) throw new InvalidOperationException("Time-trial rival pair became visible at race start.");
            int startsAfter = RaceRecordStore.Load().racesStarted;
            if (startsAfter != startsBefore + 1)
                throw new InvalidOperationException($"Race start count changed unexpectedly: before={startsBefore}; after={startsAfter}.");

            var records = new RaceRecordBook();
            records.RegisterStart();
            records.RecordFinish(10f, true, false);
            if (records.racesFinished != 1 || records.wins != 0)
                throw new InvalidOperationException("Time-trial result incorrectly counted as a race win.");
            var line = new RaceFinish(150f);
            line.Sample(12f, .02f, 80f, 80.2f, 149.9f, 150.1f);
            if (line.Complete || line.RivalMs != 11990)
                throw new InvalidOperationException("Rival triggered an invalid player finish.");
            line.Sample(20f, .02f, 149.9f, 150.1f, 160f, 160f);
            if (line.Won || line.PlayerMs != 19990 || line.RivalMs != 11990)
                throw new InvalidOperationException("Incorrect lane times.");
            line.Reset(true);
            line.Sample(15f, .02f, 149.9f, 150f, 149.9f, 150f);
            if (!line.Complete || line.Won || line.Tied || line.RivalMs != 0)
                throw new InvalidOperationException("Solo race included rival.");

            if (!RaceRhythm.TryGetHeldBeat(.55f, -1, out int firstBeat) || firstBeat != 1)
                throw new InvalidOperationException("Held rhythm did not catch the first beat window.");
            if (RaceRhythm.TryGetHeldBeat(.70f, firstBeat, out _))
                throw new InvalidOperationException("Held rhythm triggered twice on one beat.");
            if (!RaceRhythm.TryGetHeldBeat(1.27f, firstBeat, out int secondBeat) || secondBeat != 2)
                throw new InvalidOperationException("Held rhythm did not advance to the next beat while held.");

            Matrix4x4 safeAreaMatrix = PrototypeRace.BuildSafeAreaGuiMatrix(new Rect(50f, 30f, 1020f, 840f), 1080f, 900f);
            Vector3 mappedTopLeft = safeAreaMatrix.MultiplyPoint3x4(Vector3.zero);
            Vector3 mappedBottomRight = safeAreaMatrix.MultiplyPoint3x4(new Vector3(1080f, 900f, 0f));
            if (Vector3.Distance(mappedTopLeft, new Vector3(50f, 30f, 0f)) > .01f ||
                Vector3.Distance(mappedBottomRight, new Vector3(1070f, 870f, 0f)) > .01f)
                throw new InvalidOperationException("Mobile safe-area GUI transform does not map into the usable rectangle.");

            report = $"RACE_READY_FLOW_VALIDATION=PASS; initiallyReady=true; initiallyPaused=true; accessibilityLoaded=true; savedTimeTrialLoaded=true; dayNightModeLoaded=true; eightFloodlightsToggle=PASS; rivalHidden=PASS; timeTrialFinishLogic=PASS; quickRaceFinishLogic=PASS; timeTrialDoesNotCountWin=PASS; assistedBeatWindows=PASS; safeAreaMapping=PASS; startedPhase={flow.Phase}; startsBefore={startsBefore}; startsAfter={startsAfter}";
            Debug.Log(report);
        }
        catch (Exception exception)
        {
            report = "RACE_READY_FLOW_VALIDATION=FAIL; " + exception;
            Debug.LogError(report);
            failed = true;
        }
        finally
        {
            if (host != null) UnityEngine.Object.DestroyImmediate(host);
            if (priorJson == "__KAMBALA_ABSENT__") PlayerPrefs.DeleteKey(RecordsKey);
            else PlayerPrefs.SetString(RecordsKey, priorJson);
            if (hadAssistSetting) PlayerPrefs.SetInt("KambalaLegends.AssistedRhythm", priorAssistSetting);
            else PlayerPrefs.DeleteKey("KambalaLegends.AssistedRhythm");
            if (hadSensitivitySetting) PlayerPrefs.SetFloat("KambalaLegends.BalanceSensitivity", priorSensitivitySetting);
            else PlayerPrefs.DeleteKey("KambalaLegends.BalanceSensitivity");
            if (hadRaceMode) PlayerPrefs.SetInt(RaceModeKey, priorRaceMode);
            else PlayerPrefs.DeleteKey(RaceModeKey);
            if (hadNightLighting) PlayerPrefs.SetInt("KambalaLegends.NightLighting", priorNightLighting);
            else PlayerPrefs.DeleteKey("KambalaLegends.NightLighting");
            PlayerPrefs.Save();
            System.IO.File.WriteAllText(LogPath, report + "\n" +
                "The test temporarily changed and then restored local race-record, race-mode, night-lighting, and accessibility keys.\n");
        }
        if (failed) EditorApplication.Exit(1);
    }

    static void Invoke(object target, string methodName)
    {
        MethodInfo method = target.GetType().GetMethod(methodName, BindingFlags.Instance | BindingFlags.NonPublic);
        if (method == null) throw new MissingMethodException(target.GetType().Name, methodName);
        method.Invoke(target, null);
    }

    static T Read<T>(object target, string fieldName)
    {
        FieldInfo field = target.GetType().GetField(fieldName, BindingFlags.Instance | BindingFlags.NonPublic);
        if (field == null) throw new MissingFieldException(target.GetType().Name, fieldName);
        return (T)field.GetValue(target);
    }

    static void Write<T>(object target, string fieldName, T value)
    {
        FieldInfo field = target.GetType().GetField(fieldName, BindingFlags.Instance | BindingFlags.NonPublic);
        if (field == null) throw new MissingFieldException(target.GetType().Name, fieldName);
        field.SetValue(target, value);
    }
}
