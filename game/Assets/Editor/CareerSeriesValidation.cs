using System;
using System.Reflection;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class CareerSeriesValidation
{
    static void Require(bool condition, string message)
    {
        if (!condition) throw new InvalidOperationException(message);
    }

    public static void Run()
    {
        const string modeKey = "KambalaLegends.RaceMode";
        const string recordsKey = "KambalaLegends.RaceRecords.v1";
        bool hadCareer = PlayerPrefs.HasKey(CareerProgressStore.StorageKey);
        string oldCareer = PlayerPrefs.GetString(CareerProgressStore.StorageKey, "");
        bool hadMode = PlayerPrefs.HasKey(modeKey);
        int oldMode = PlayerPrefs.GetInt(modeKey, 0);
        bool hadRecords = PlayerPrefs.HasKey(recordsKey);
        string oldRecords = PlayerPrefs.GetString(recordsKey, "");
        GameObject host = null;
        try
        {
            float referenceDistance = 0f;
            foreach (int renderRate in new[] { 30, 60, 120 })
            {
                var clock = new RaceStepClock();
                var rival = new RivalRacePacer();
                int steps = 0;
                for (int frame = 0; frame < renderRate * 2; frame++)
                {
                    clock.AddFrame(1f / renderRate);
                    while (clock.TryStep(out float dt)) { rival.Tick(dt, 150f, 1); steps++; }
                }
                Require(steps == 120, "Fixed simulation step count");
                if (renderRate == 30) referenceDistance = rival.Distance;
                else Require(Mathf.Abs(rival.Distance - referenceDistance) < .001f, "Render rate independent pacing");
            }
            var boundedClock = new RaceStepClock();
            boundedClock.AddFrame(10f);
            int catchup = 0;
            while (boundedClock.TryStep(out _)) catchup++;
            Require(catchup == 15, "Bounded simulation catch-up");
            Debug.Log("RACE_FIXED_STEP_VALIDATION=PASS");
            var frameTimes = new float[] { 10f, 20f, 30f, 40f, 50f };
            Require(RacePerformanceCapture.Percentile(frameTimes, 5, .5f) == 30f &&
                RacePerformanceCapture.Percentile(frameTimes, 5, .95f) == 50f &&
                RacePerformanceCapture.Percentile(frameTimes, 0, .95f) == 0f, "Frame interval percentiles");
            Require(RacePerformanceCapture.IsSlow(35f,60) && !RacePerformanceCapture.IsSlow(35f,30)
                && RacePerformanceCapture.IsSlow(70f,30) && !RacePerformanceCapture.IsSlow(16.8f,60),
                "Slow frame thresholds");
            Debug.Log("RACE_PERFORMANCE_STATISTICS_VALIDATION=PASS");
            var achievements = new RaceAchievements();
            achievements.RecordRace(float.NaN, false, true, true);
            Require(achievements.unlocked == 0, "Invalid achievement result ignored");
            achievements.RecordRace(18f, true, true, false);
            achievements.RecordRace(17f, true, true, false);
            Require((achievements.unlocked & RaceAchievements.TimeTrial) != 0 &&
                (achievements.unlocked & RaceAchievements.FirstWin) == 0 && achievements.timeTrialBest == 17f, "Separate time trial record");
            achievements.RecordRace(19f, false, true, true);
            achievements.RecordDrills((1 << TrainingDrill.Count) - 1);
            Require(achievements.Valid() && achievements.unlocked == 31, "Achievement milestones");
            var restoredAchievements = JsonUtility.FromJson<RaceAchievements>(JsonUtility.ToJson(achievements));
            Require(restoredAchievements.Valid() && restoredAchievements.timeTrialBest == 17f, "Achievement serialization");
            Debug.Log("RACE_ACHIEVEMENTS_VALIDATION=PASS");
            var launch = new RaceLaunchTiming();
            launch.Press(.2f);
            Require(launch.Result == RaceLaunchTiming.Rating.OnTime && launch.StartingSpeed == 3f, "Timed launch");
            launch = new RaceLaunchTiming();
            launch.Press(2f);
            launch.Press(.1f);
            Require(launch.Result == RaceLaunchTiming.Rating.Early && launch.StartingSpeed == 0f, "Early launch cannot be retried");
            Require(new RaceLaunchTiming().StartingSpeed == 1f, "Automatic launch");
            Debug.Log("RACE_LAUNCH_VALIDATION=PASS");
            var care = new BuffaloCare();
            care.CompleteSession(.5f, 1000);
            Require(care.StartingStamina < 1f && care.fatigue == .5f, "Session load reduces starting stamina");
            care.Recover(1900);
            Require(care.fatigue == 0f, "Recovery advances with elapsed time");
            care.CompleteSession(2f, 1900);
            Require(care.fatigue == 1f, "Fatigue is bounded");
            care.RestInStable(1900);
            Require(care.StartingStamina == 1f, "Stable rest restores stamina");
            Debug.Log("BUFFALO_CARE_VALIDATION=PASS");
            var cup = new Championship();
            Require(cup.Valid() && !cup.RecordRound(1, true), "Cannot skip cup rounds");
            Require(cup.RecordRound(0, true) && !cup.RecordRound(0, true), "Cannot score a round twice");
            Require(cup.RecordRound(1, false) && cup.RecordRound(2, true), "Cup rounds recorded");
            Require(cup.Valid() && cup.Champion && cup.playerPoints == 7 && cup.rivalPoints == 5 && !cup.RecordRound(3, true), "Cup standings");
            Debug.Log("CHAMPIONSHIP_VALIDATION=PASS");
            var safe = new Rect(20f, 40f, 1000f, 600f);
            var point = RaceTouchControls.ToGui(new Vector2(520f, 340f), safe, 1080f, 720f);
            Require(Vector2.Distance(point, new Vector2(540f, 360f)) < .01f, "Touch safe area mapping");
            var controls = RaceTouchControls.GetLayout(1080f, 720f);
            Require(!controls.surge.Overlaps(controls.rhythm) && !controls.left.Overlaps(controls.right), "Touch regions independent");
            Debug.Log("RACE_TOUCH_LAYOUT_VALIDATION=PASS");
            int labelCount = KannadaLabels.Index("Three rounds. A win earns 3 points and a loss earns 1. Highest total wins the cup.") + 1;
            Require(labelCount > 0, "Kannada label index");
            for (int i = 0; i < labelCount; i++)
                Require(Resources.Load<Texture2D>("Localization/kn/" + i) != null, "Missing Kannada label " + i);
            Debug.Log("KANNADA_LABEL_IMPORT=PASS");
            var p = new CareerProgress();
            Require(p.IsValid() && p.IsUnlocked(0) && !p.IsUnlocked(1) && !p.Select(2), "Initial unlocks");
            Require(!p.RecordResult(0, float.NaN, true) && p.attempts[0] == 0, "Invalid result rejected");
            Require(!p.RecordResult(0, 20f, false) && p.attempts[0] == 1 && p.winningBestSeconds[0] == 0f, "Loss does not unlock");
            Require(p.RecordResult(0, 19f, true) && p.selectedEvent == 1 && p.IsUnlocked(1), "First win unlocks district");
            Require(!p.RecordResult(0, 18f, true) && p.winningBestSeconds[0] == 18f, "Repeat win updates best");
            Require(p.RecordResult(1, 17f, true) && p.selectedEvent == 2 && p.IsUnlocked(2), "District unlocks final");
            Require(!p.RecordResult(2, 16f, true) && p.IsValid(), "Final result valid");
            float previousFinish = float.MaxValue;
            for (int difficulty = 0; difficulty < 3; difficulty++)
            {
                var rival = new RivalRacePacer();
                rival.Reset();
                float duration = 0f, previousSpeed = 0f;
                for (int step = 0; step < 3000 && rival.Distance < 150f; step++)
                {
                    rival.Tick(.02f, 150f, difficulty);
                    Require(rival.Speed >= 0f && (step == 0 ? rival.Speed <= 3.15f : Mathf.Abs(rival.Speed - previousSpeed) <= .151f) && rival.Stamina >= 0f && rival.Stamina <= 1f, "Rival speed and stamina bounds");
                    previousSpeed = rival.Speed;
                    duration += .02f;
                }
                Require(rival.Distance >= 150f && duration < previousFinish && rival.Stamina < 1f, "Rival finishes in difficulty order");
                previousFinish = duration;
                rival.Reset();
                Require(rival.Distance == 0f && rival.Speed == 0f && rival.Stamina == 1f, "Rival reset");
            }
            Debug.Log("RIVAL_PACING_VALIDATION=PASS");
            Require(CareerProgressStore.Deserialize("{\"schemaVersion\":999}").selectedEvent == 0, "Future schema reset");
            Require(CareerProgressStore.Deserialize("invalid json").IsValid(), "Corrupt data handled");
            CareerProgressStore.Save(p);
            var loaded = CareerProgressStore.Load();
            Require(loaded.IsValid() && loaded.selectedEvent == 2 && loaded.winningBestSeconds[0] == 18f, "Persistence round trip");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            PlayerPrefs.SetInt(modeKey, 2);
            host = new GameObject("CareerFlowValidation");
            var race = host.AddComponent<PrototypeRace>();
            var flags = BindingFlags.Instance | BindingFlags.NonPublic;
            typeof(PrototypeRace).GetMethod("Start", flags).Invoke(race, null);
            Require((bool)typeof(PrototypeRace).GetField("careerMode", flags).GetValue(race), "Career mode loaded");
            typeof(PrototypeRace).GetMethod("BeginRace", flags).Invoke(race, null);
            Require((int)typeof(PrototypeRace).GetField("raceCareerEvent", flags).GetValue(race) == 2, "Selected event captured at start");
            Require(((Transform)typeof(PrototypeRace).GetField("rivalPair", flags).GetValue(race)).gameObject.activeSelf, "Career rival visible");
            var rhythm = new TrainingDrill(0);
            for (int i = 0; i < 4; i++) rhythm.RegisterRhythmHit();
            Require(rhythm.Passed(1f), "Rhythm drill completion");
            var balance = new TrainingDrill(1);
            balance.Tick(10f, 0f, false, 1f);
            Require(balance.Passed(1f), "Balance drill completion");
            var pacing = new TrainingDrill(2);
            pacing.Tick(3f, 0f, true, .5f);
            pacing.Tick(3f, 0f, false, .5f);
            Require(pacing.Passed(.5f) && !pacing.Passed(.2f), "Pacing requires recovery and stamina");
            var ambience = Resources.Load<AudioClip>("PrototypeAudio/CourseWindWater");
            Require(ambience && ambience.length > 10f && ambience.channels == 2, "Stereo course ambience imported");
            for (int i = 0; i < 3; i++)
            {
                var hoof = Resources.Load<AudioClip>("PrototypeAudio/HoofWet" + i);
                Require(hoof && hoof.length > .4f && hoof.channels == 1, "Mono hoof clip imported");
            }
            Debug.Log("PROTOTYPE_AUDIO_IMPORT_VALIDATION=PASS");
            UnityEngine.Object.DestroyImmediate(host);
            PlayerPrefs.SetInt(modeKey, 3);
            host = new GameObject("TrainingFlowValidation");
            race = host.AddComponent<PrototypeRace>();
            typeof(PrototypeRace).GetMethod("Start", flags).Invoke(race, null);
            Require((bool)typeof(PrototypeRace).GetField("trainingMode", flags).GetValue(race), "Training mode loaded");
            int starts = RaceRecordStore.Load().racesStarted;
            typeof(PrototypeRace).GetMethod("BeginRace", flags).Invoke(race, null);
            Require(RaceRecordStore.Load().racesStarted == starts, "Training does not alter race records");
            Require(!((Transform)typeof(PrototypeRace).GetField("rivalPair", flags).GetValue(race)).gameObject.activeSelf, "Training is solo");
            Debug.Log("TRAINING_DRILL_VALIDATION=PASS");
            Debug.Log("CAREER_SERIES_VALIDATION=PASS");
        }
        finally
        {
            if (host != null) UnityEngine.Object.DestroyImmediate(host);
            if (hadCareer) PlayerPrefs.SetString(CareerProgressStore.StorageKey, oldCareer); else PlayerPrefs.DeleteKey(CareerProgressStore.StorageKey);
            if (hadMode) PlayerPrefs.SetInt(modeKey, oldMode); else PlayerPrefs.DeleteKey(modeKey);
            if (hadRecords) PlayerPrefs.SetString(recordsKey, oldRecords); else PlayerPrefs.DeleteKey(recordsKey);
            PlayerPrefs.Save();
        }
    }
}
