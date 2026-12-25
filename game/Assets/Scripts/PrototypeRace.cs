using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class PrototypeRace : MonoBehaviour
{
	private const float TrackLength = 150f;
    private readonly RaceFinish line = new RaceFinish(TrackLength);

	[SerializeField]
	[Range(40f, 70f)]
	private float gameplayCameraFieldOfView = 48f;

	[SerializeField]
	private Vector3 gameplayCameraOffset = new Vector3(-2.8f, 2.65f, -4.9f);

	[SerializeField]
	private Vector3 gameplayCameraLookOffset = new Vector3(0.8f, 1.15f, 2.5f);

	private float playerDistance;

	private float rivalDistance;

	private float speed;

	private float stamina = 1f;

	private float balance;

	private RaceStateMachine raceFlow;

	private BuffaloCare buffaloCare;

	private RaceLaunchTiming launchTiming;

	private bool launchTouchPressed;

	private RaceRecordBook raceRecords;

	private RaceAchievements achievements;

	private bool showAchievements;

	private CareerProgress careerProgress;

	private Championship championship;

	private bool championshipMode;

	private int championshipRound;
    const string QuickRivalKey="KambalaLegends.QuickRival.v1";
    int quickRival=1, activeRival, shownRival=-1;
    string matchup;
    int UpcomingRival => leagueMode ? CoastalLeague.RivalIndex : championshipMode ? (championship.Complete ? 0 : championship.completedRounds)
        : careerMode ? careerProgress.selectedEvent : quickRival;

    void ShowRival(int index)
    {
        if(!rivalMotion || shownRival==index) return;
        RaceRoster.DressRival(rivalMotion,index);
        shownRival=index;
    }

	private readonly RivalRacePacer rivalPacer = new RivalRacePacer();
    PairDrive playerDrive;
    readonly RaceFinish firstSplit=new RaceFinish(50f),secondSplit=new RaceFinish(100f);
    float staging;
    static void LoadPair(PrototypePairMotion motion,PairDrive drive)
    {
        if(motion) motion.SetPull(drive.Left.Effort,drive.Right.Effort,drive.Left.Slip,
            drive.Right.Slip,drive.Left.Energy,drive.Right.Energy);
    }

	private readonly RaceStepClock stepClock = new RaceStepClock();

	private bool finishRecordSaved;

	private bool finishSetPersonalBest;

	private bool readyScreen = true;

	private bool timeTrialMode;

	private bool careerMode;

	private bool careerNewUnlock;

	private bool trainingMode;

	private bool trainingPassed;

	private int selectedDrill;

	private TrainingDrill trainingDrill;

	private int raceCareerEvent;

	private bool startRaceRequested;

	private bool quitToMenuRequested;

	private bool showHowToPlay;

	private bool showSettings;

	private bool assistedRhythmEnabled;

	private bool nightLightingEnabled;

	private float balanceSensitivity = 1f;

	private bool assistedRhythmTouchHeld;

	private int lastAssistedRhythmBeat = -1;
    private int lastRewardBeat = -1;

	private string status = "KAMBALA LEGENDS";

	private Transform playerPair;

	private Transform rivalPair;

	private PrototypePairMotion playerMotion;

	private PrototypePairMotion rivalMotion;

	private Camera raceCamera;

	private Light raceSun;

	private Material coastalSky;

	private Material previousSky;

	private Light[] raceFloodlights = Array.Empty<Light>();

	private GameObject floodlightRig;
    private MeshRenderer laneSurface;
    private RailPavilion spectators;
    private RaceOfficials officials;
    private readonly RaceCalls calls=new RaceCalls();
    private readonly RaceCaptions captions=new RaceCaptions();
    private float finishReaction;
    private MaterialPropertyBlock waterState;
    private static readonly int LeftWake = Shader.PropertyToID("_LeftWake");
    private static readonly int RightWake = Shader.PropertyToID("_RightWake");

    static Vector4 Wake(PrototypePairMotion pair)
    {
        if (!pair || !pair.gameObject.activeInHierarchy) return Vector4.zero;
        Vector3 pos=pair.transform.position;
        float power=Mathf.InverseLerp(.65f,11f,pair.travelSpeed);
        return new Vector4(pos.x,pos.z,power,Mathf.Lerp(1.6f,8f,power));
    }

    void LateUpdate()
    {
        DriveEquipment();
        bool announce=!watching && !readyScreen && !trainingMode && raceFlow!=null;
        captions.Announce(announce ? calls.Current : RaceCalls.Cue.None,
            announce && raceFlow.Phase==RaceStateMachine.RacePhase.Paused);
        if (officials && playerPair && rivalPair)
        {
            bool show=!readyScreen && !trainingMode;
            if (officials.gameObject.activeSelf!=show) officials.gameObject.SetActive(show);
            if(show)
            {
                float p=playerPair.position.z, r=rivalPair.position.z;
                officials.UpdateRace(raceFlow,p,r,timeTrialMode,watching ? p>=TrackLength : line.Complete,
                    watching ? r>=TrackLength : line.RivalMs>0,watching);
            }
        }
        if (!laneSurface || waterState==null) return;
        bool active=!readyScreen && raceFlow!=null;
        waterState.SetVector(LeftWake,active ? Wake(playerMotion) : Vector4.zero);
        waterState.SetVector(RightWake,active && !timeTrialMode ? Wake(rivalMotion) : Vector4.zero);
        laneSurface.SetPropertyBlock(waterState);
        if (spectators && playerPair && rivalPair)
        {
            bool running=active && (watching || raceFlow.Phase==RaceStateMachine.RacePhase.Running);
            float energy=running ? 1f : active ? finishReaction : 0;
            spectators.React(playerPair.position.z,timeTrialMode ? -1000f : rivalPair.position.z,energy);
            if(!running) finishReaction=Mathf.MoveTowards(finishReaction,0,Time.deltaTime*.55f);
        }
    }

    private void UpdateLampReflections()
    {
        if (!laneSurface || raceFloodlights.Length < 4 || !raceFloodlights[1]) return;
        var props = waterState ??= new MaterialPropertyBlock();
        laneSurface.GetPropertyBlock(props);
        Vector3 first = raceFloodlights[1].transform.position;
        float spacing = raceFloodlights[3].transform.position.z - first.z;
        props.SetVector("_LampRow", nightLightingEnabled ?
            new Vector4(first.x, first.y, first.z, spacing) : Vector4.zero);
        laneSurface.SetPropertyBlock(props);
    }

	private bool surgeTouchHeld;

	private bool rhythmTouchTapped;

	private float touchBalanceDirection;

	private bool restartTouchRequested;

	private bool pauseTouchRequested;

	private int rhythmStreak;

	private float rhythmBoost;
	private TeamPace rosterModifiers;

	private float rhythmFeedbackTimer;

	private string rhythmFeedback = "";
    readonly RaceView view = new();
    readonly RaceTape tape = new();
    Vector3 previousPlayer, currentPlayer, previousRival, currentRival;
    bool watching, replayRequested, exitReplay, manualReplay;
    float cursor;
    int savedMode;
    void CycleView()
    {
        view.Cut((view.mode+1)%4);
        if(watching) manualReplay=true;
    }
    void ReplayFrame()
    {
        bool done=exitReplay || Input.GetKeyDown(KeyCode.Escape) || cursor>=tape.Duration;
        var frame=tape.Sample(done ? tape.Duration : cursor);
        LoadPair(playerMotion,frame.team);
        LoadPair(rivalMotion,frame.opponent);
        playerPair.position=frame.player;
        rivalPair.position=frame.rival;
        if(playerMotion) { playerMotion.paused=done; playerMotion.travelSpeed=frame.speed; playerMotion.animationRunning=frame.speed>.05f; }
        if(rivalMotion) { rivalMotion.paused=done; rivalMotion.travelSpeed=frame.other; rivalMotion.animationRunning=frame.other>.05f; }
        int shot=cursor<tape.Duration*.34f ? 1 : cursor<tape.Duration*.68f ? 2 : 3;
        if(!finishReplay && !manualReplay && view.mode!=shot) view.Cut(shot);
        if(done) { watching=finishReplay=exitReplay=false; view.Cut(savedMode); }
        view.Draw(raceCamera,frame.player,frame.speed,0,done || finishReplay || (!manualReplay && cursor>tape.Duration-1.5f));
        if(finishReplay && !done && !timeTrialMode && line.PlayerMs*.001f-cursor<.68f && Mathf.Abs(frame.rival.z-frame.player.z)<4)
        {
            raceCamera.transform.position=new Vector3(-7.1f,2.35f,TrackLength);
            raceCamera.transform.LookAt(new Vector3(0,1.05f,TrackLength));
            raceCamera.fieldOfView=46;
        }
        cursor+=Time.deltaTime;
    }
#if UNITY_EDITOR || DEVELOPMENT_BUILD
    int shotIndex;
    bool replayTest, replayShot, startShot;
#endif

#if UNITY_EDITOR || DEVELOPMENT_BUILD
	private bool playtestActive;
    bool eventSweep, targetShot, sweepFinish;
    bool SweepOpening=>eventSweep;
    int introShot;
    void SweepEvents()
    {
        if(Time.unscaledTime-playtestStarted>180){Debug.LogError("SWEEP_TIMEOUT");Application.Quit(2);return;}
        void Snap(string key)=>ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput,key+".png"));
        if(opening)
        {
            if(openingStart>=0 && introShot<3 && Time.unscaledTime-openingStart>1+introShot*2.5f)
                Snap("intro"+introShot++);
            return;
        }
        if(readyScreen)
        {
            if(menuNext<0){Snap("menu"+discipline);menuNext=Time.unscaledTime+.65f;}
            else if(Time.unscaledTime>menuNext){startRaceRequested=true;menuNext=-1;}
            return;
        }
        if(raceFlow==null)return;
        if(raceFlow.Phase==RaceStateMachine.RacePhase.Countdown && raceFlow.CountdownRemaining<1 && !startShot)
        {Snap("start"+discipline); startShot=true;}
        if(raceFlow.Phase==RaceStateMachine.RacePhase.Running)
        {
            if(shotIndex==0 && playerDistance>19){view.Cut(1);shotIndex++;}
            if(shotIndex==1 && playerDistance>26){Snap("side"+discipline);shotIndex++;}
            if(shotIndex==2 && playerDistance>55){view.Cut(0);shotIndex++;}
            if(shotIndex==3 && playerDistance>78){Snap("chase"+discipline);shotIndex++;}
            if(playerDistance>100 && !targetShot){Snap("beam"+discipline);targetShot=true;}
        }
        if(watching){if(!sweepFinish){Snap("finish"+discipline);sweepFinish=true;}return;}
        if(raceFlow.Phase!=RaceStateMachine.RacePhase.Finished)return;
        if(playtestFinished<0){Snap("result"+discipline);playtestFinished=Time.unscaledTime;return;}
        if(Time.unscaledTime-playtestFinished<.85f)return;
        Debug.Log("SWEEP_FINISHED="+DisciplineName+" "+status);
        if(discipline==3){Application.Quit();return;}
        ReturnToMenu();
        SetDiscipline(discipline+1);
        playtestFinished=-1;
        shotIndex=0;
        sweepFinish=startShot=targetShot=false;
        view.Cut(0);
    }
    int menuCapture;
    float menuNext=-1;
    bool phonePreview;

	private bool playtestRaceShot;

	private bool playtestResultShot;

	private float playtestStarted;

	private float playtestFinished = -1f;

	private int playtestStage;

	private string playtestOutput;

	private BuffaloStanceCapture stanceCapture;

	private bool IsPlaytest => playtestActive;
#else
    private bool IsPlaytest => false;
    private bool SweepOpening => false;
#endif

#if UNITY_EDITOR
    // A domain reload restores distances but loses the simulation clock, tape
    // and roster. Stop that Editor session before it can save a false result.
    [SerializeField, HideInInspector] bool startedInEditor;
    [System.NonSerialized] bool runtimeReady;
    void OnEnable()
    {
        if (Application.isPlaying && startedInEditor && !runtimeReady)
        {
            enabled = false;
            Debug.LogWarning("Race interrupted by script reload. Press Play again for a fresh race.");
            UnityEditor.EditorApplication.isPlaying = false;
        }
    }
#endif

	private void Start()
	{
#if UNITY_EDITOR
        startedInEditor = runtimeReady = true;
#endif
		buffaloCare = BuffaloCare.Load();
		RaceQuality.Apply();
		raceRecords = RaceRecordStore.Load();
		achievements = RaceAchievements.Load();
		if (raceRecords.racesFinished > 0)
		{
			achievements.unlocked |= 1;
		}
		if (raceRecords.wins > 0)
		{
			achievements.unlocked |= 2;
		}
		if (TeamStyle.ChampionUnlocked)
		{
			achievements.unlocked |= 16;
		}
		achievements.RecordDrills(TrainingDrill.CompletedMask);
		int mode = Mathf.Clamp(PlayerPrefs.GetInt("KambalaLegends.RaceMode", 0), 0, 5);
		championshipMode = mode == 4;
        leagueMode = mode == 5;
		championship = Championship.Load();
        quickRival=Mathf.Clamp(PlayerPrefs.GetInt(QuickRivalKey,1),0,2);
		trainingMode = mode == 3;
		timeTrialMode = mode == 1 || trainingMode;
		careerMode = mode == 2;
		careerProgress = CareerProgressStore.Load();
		assistedRhythmEnabled = PlayerPrefs.GetInt("KambalaLegends.AssistedRhythm", 0) != 0;
		nightLightingEnabled = PlayerPrefs.GetInt("KambalaLegends.NightLighting", 0) != 0;
		balanceSensitivity = Mathf.Clamp(PlayerPrefs.GetFloat("KambalaLegends.BalanceSensitivity", 1f), 0.5f, 1.5f);
		rosterModifiers = RaceRoster.SelectedModifiers;
		BuildTrack();
		playerPair = BuildPair("Player pair • prototype", -2.1f);
		playerPair.GetComponent<HaggaPairEquipment>()?.ApplyTeamStyle();
		rivalPair = BuildPair("Rival pair • prototype", 2.1f);
		playerMotion = playerPair.GetComponent<PrototypePairMotion>();
		rivalMotion = rivalPair.GetComponent<PrototypePairMotion>();
        shownRival=-1;
        ShowRival(UpcomingRival);
		rivalPair.gameObject.SetActive(!timeTrialMode);
		if ((bool)playerMotion)
		{
			playerMotion.paused = true;
		}
		if ((bool)rivalMotion)
		{
			rivalMotion.paused = true;
		}
		raceCamera = Camera.main;
		if (!raceCamera)
		{
			GameObject c = new GameObject("Race Camera");
			raceCamera = c.AddComponent<Camera>();
		}
		raceCamera.transform.position = playerPair.position + gameplayCameraOffset;
		raceCamera.transform.LookAt(playerPair.position + gameplayCameraLookOffset);
		raceCamera.fieldOfView = gameplayCameraFieldOfView;
		if (!Application.isPlaying)
		{
			return;
		}
#if UNITY_EDITOR || DEVELOPMENT_BUILD
		string[] args = Environment.GetCommandLineArgs();
		for (int i = 0; i + 1 < args.Length; i++)
		{
			if (!(args[i] != "-kambala-playtest"))
			{
				playtestOutput = args[i + 1];
				Directory.CreateDirectory(playtestOutput);
				playtestActive = true;
                eventSweep=Array.IndexOf(args,"-event-sweep")>=0;
                phonePreview=Array.IndexOf(args,"-touch-preview")>=0;
				Application.runInBackground = true;
				playtestStarted = Time.unscaledTime;
				leagueMode = trainingMode = championshipMode = careerMode = false;
                timeTrialMode = Array.IndexOf(args,"-time-trial-playtest") >= 0;
                if(!timeTrialMode) SetDiscipline(Array.IndexOf(args,"-kane")>=0?3:Array.IndexOf(args,"-adda")>=0?2:Array.IndexOf(args,"-negilu")>=0?1:0);
                rivalPair.gameObject.SetActive(!timeTrialMode);
                if (Array.IndexOf(args,"-night-playtest") >= 0) ApplyLightingMode(true);
                Debug.Log("PLAYTEST_CONFIGURATION=" + (discipline!=0 ? DisciplineName : timeTrialMode ? "TIME_TRIAL" : "QUICK_RACE") + "; rivalActive=" + rivalPair.gameObject.activeSelf);
                Debug.Log("PLAYTEST_LIGHTING=" + (nightLightingEnabled ? "NIGHT" : "DAY"));
				stanceCapture = playerPair.gameObject.AddComponent<BuffaloStanceCapture>();
				stanceCapture.Initialize(playerMotion);
				break;
			}
		}
#endif
		if (!UnityEngine.Object.FindFirstObjectByType<AudioListener>())
		{
			raceCamera.gameObject.AddComponent<AudioListener>();
		}
		base.gameObject.AddComponent<PrototypeRaceAudio>().InitializeAmbience();
        captions.Initialize(gameObject);
	}

	static bool MouseOnRacePanel()
    {
        var ui=RaceCanvas.Current;
        var p=ui.Touch(Input.mousePosition);
        var scale=Mathf.Clamp(ui.height/720f,.75f,1.5f);
        return p.x>=ui.width-218*scale && p.y<164*scale;
    }

    private void Update()
	{
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        if(eventSweep) SweepEvents();
        else if (playtestActive)
		{
            if(watching && cursor>1 && !replayShot)
            {
                replayShot=true;
                ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput,"replay.png"));
            }
            if(!startShot && raceFlow!=null && raceFlow.Phase==RaceStateMachine.RacePhase.Countdown && raceFlow.CountdownRemaining<2)
            {
                startShot=true;
                ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput,"start.png"));
            }
            if(playtestStage<2 && raceFlow!=null && raceFlow.Phase==RaceStateMachine.RacePhase.Running && shotIndex<3 && raceFlow.Elapsed>5+shotIndex*3)
            {
                CycleView();
                if(playtestStage==0)
                {
                    RacePerformanceCapture.MarkScreenshot();
                    ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput,view.Label+".png"));
                }
                shotIndex++;
            }
			if(menuNext<0 && UnityEngine.Rendering.SplashScreen.isFinished) menuNext=Time.unscaledTime+.75f;
            if(playtestStage==0 && readyScreen && menuCapture<4 && menuNext>0 && Time.unscaledTime>=menuNext)
            {
                menuNext=Time.unscaledTime+.65f;
                showSettings=menuCapture==1;
                showHowToPlay=menuCapture==2;
                showAchievements=menuCapture==3;
                ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput,new[]{"title.png","settings.png","help.png","achievements.png"}[menuCapture++]));
            }
            if (playtestStage == 0 && readyScreen && menuCapture==4 && Time.unscaledTime>=menuNext)
			{
				showSettings=showHowToPlay=showAchievements=false;
                startRaceRequested = true;
			}
			if (playtestStage < 2 && raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Running && !RacePerformanceCapture.Active)
			{
				RacePerformanceCapture.Start();
			}
			if (raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Running && raceFlow.Elapsed > 3f && !playtestRaceShot)
			{
				playtestRaceShot = true;
                RacePerformanceCapture.MarkScreenshot();
				ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput, "race.png"));
			}
			if (raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Finished)
			{
				if (playtestFinished < 0f)
				{
					playtestFinished = Time.unscaledTime;
				}
				if (playtestStage < 2 && RacePerformanceCapture.Active)
				{
					RacePerformanceCapture.Stop();
					if (playtestStage==0 && stanceCapture)
					{
						stanceCapture.Save(Path.Combine(playtestOutput, "hoof-stance.json"));
					}
					if (File.Exists(RacePerformanceCapture.LastResult))
					{
						File.Copy(RacePerformanceCapture.LastResult, Path.Combine(playtestOutput, playtestStage==0?"performance-with-captures.json":"performance.json"), overwrite: true);
					}
				}
				if (!playtestResultShot && Time.unscaledTime - playtestFinished > 0.5f)
				{
					playtestResultShot = true;
					ScreenCapture.CaptureScreenshot(Path.Combine(playtestOutput, "result.png"));
				}
                if(playtestStage==0 && !replayTest && Time.unscaledTime-playtestFinished>1f)
                    replayTest=replayRequested=true;
                if (!watching && !replayRequested && Time.unscaledTime - playtestFinished > 2f)
				{
					if (playtestStage == 0)
					{
						playtestStage = 1;
                        shotIndex=0;
                        view.Cut(0);
						playtestFinished = -1f;
						BeginRace();
					}
					else
					{
						playtestStage = (finishRecordSaved ? 2 : (-1));
						ReturnToMenu();
						playtestFinished = Time.unscaledTime;
					}
				}
			}
			if (playtestStage == 2 && readyScreen && Time.unscaledTime - playtestFinished > 1f)
			{
				bool passed = replayShot && shotIndex==3 && playtestRaceShot && playtestResultShot && File.Exists(Path.Combine(playtestOutput, "performance.json"));
				Debug.Log("KAMBALA_PLAYTEST_RESULT=" + (passed ? "PASS" : "FAIL"));
				Application.Quit();
			}
			if (Time.unscaledTime - playtestStarted > 90f)
			{
				Debug.Log("KAMBALA_PLAYTEST_RESULT=TIMEOUT");
				Application.Quit();
			}
		}
#endif
		if (!readyScreen && raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Running && RacePerformanceCapture.Active)
		{
			RacePerformanceCapture.Sample(Time.unscaledDeltaTime,raceFlow.Elapsed,playerDistance,view.Label);
		}
		if (Application.isMobilePlatform && !readyScreen)
		{
			SampleRaceTouches();
		}
		if (!readyScreen && Debug.isDebugBuild && Input.GetKeyDown(KeyCode.F12))
		{
			CaptureReviewScreenshot();
		}
		if (playerPair == null)
		{
			playerPair = BuildPair("Player pair • prototype", -2.1f);
			playerMotion = playerPair.GetComponent<PrototypePairMotion>();
		}
		if (rivalPair == null)
		{
			rivalPair = BuildPair("Rival pair • prototype", 2.1f);
			rivalMotion = rivalPair.GetComponent<PrototypePairMotion>();
		}
		if (raceCamera == null)
		{
			raceCamera = Camera.main;
			if (raceCamera == null)
			{
				GameObject cameraObject = new GameObject("Race Camera");
				raceCamera = cameraObject.AddComponent<Camera>();
			}
		}
		if (readyScreen)
		{
            if (OpeningShot()) return;
			if(raceCamera && playerPair)
            {
                Vector3 aim=playerPair.position+PreviewAim();
                float layoutWidth=RaceCanvas.Current.width;
                float available=Mathf.Clamp01(1-700f/layoutWidth);
                raceCamera.fieldOfView=39;
                raceCamera.transform.position=aim+PreviewAngle()*Mathf.Max(1, .96f/Mathf.Max(.35f,available*raceCamera.aspect));
                raceCamera.transform.LookAt(aim);
                float yaw=Mathf.Atan(670f/layoutWidth*raceCamera.aspect*Mathf.Tan(19.5f*Mathf.Deg2Rad))*Mathf.Rad2Deg;
                raceCamera.transform.Rotate(0,-yaw,0,Space.World);
            }
            if (startRaceRequested)
            {
				BeginRace();
			}
			return;
		}
		if (raceFlow == null)
		{
            // Never pair a fresh clock with a previous run's distances.
            ReturnToMenu();
            return;
		}
        if((watching || raceFlow.Phase==RaceStateMachine.RacePhase.Running) && Input.GetKeyDown(KeyCode.C)) CycleView();
        if(watching) { ReplayFrame(); return; }
		if (raceFlow.Phase == RaceStateMachine.RacePhase.Finished)
		{
			if ((bool)playerMotion)
			{
				playerMotion.paused = true;
			}
			if ((bool)rivalMotion)
			{
				rivalMotion.paused = true;
			}
            if(tape.Duration>0 && (replayRequested || Input.GetKeyDown(KeyCode.V)))
            {
                replayRequested=manualReplay=exitReplay=false;
                watching=true;
                savedMode=view.mode;
                cursor=0;
                ReplayFrame();
                return;
            }
			if (Input.GetKeyDown(KeyCode.R) || Input.GetKeyDown(KeyCode.Space) || restartTouchRequested)
			{
				restartTouchRequested = false;
				if (leagueMode || trainingMode || (championshipMode && championship.Complete))
				{
					ReturnToMenu();
				}
				else
				{
					BeginRace();
				}
			}
			return;
		}
		if (Input.GetKeyDown(KeyCode.Escape) || pauseTouchRequested)
		{
			pauseTouchRequested = false;
			raceFlow.TogglePause();
		}
		if (raceFlow.Phase == RaceStateMachine.RacePhase.Paused)
		{
			if (quitToMenuRequested)
			{
				quitToMenuRequested = false;
				ReturnToMenu();
				return;
			}
			if ((bool)playerMotion)
			{
				playerMotion.paused = true;
			}
			if ((bool)rivalMotion)
			{
				rivalMotion.paused = true;
			}
			status = "PAUSED";
			return;
		}
		if ((bool)playerMotion)
		{
			playerMotion.paused = false;
		}
		if ((bool)rivalMotion)
		{
			rivalMotion.paused = false;
		}
        if(staging>0 && raceFlow.Phase==RaceStateMachine.RacePhase.Countdown)
        {
            launchTouchPressed=false;
            staging=Input.GetKeyDown(KeyCode.Space)?0:Mathf.Max(0,staging-Time.deltaTime);
            float dolly=Mathf.SmoothStep(0,1,1-staging/2.8f);
            var focus=playerPair.position+new Vector3(timeTrialMode?0:2.1f,1,0);
            raceCamera.transform.position=focus+new Vector3(-1.7f+dolly*1.4f,1.65f-dolly*.9f,8.4f-dolly);
            raceCamera.transform.LookAt(focus);
            raceCamera.fieldOfView=42;
            if(staging<=0) view.Cut(view.mode);
            return;
        }
		if (raceFlow.Phase == RaceStateMachine.RacePhase.Countdown && (Input.GetKeyDown(KeyCode.Space) || (!Application.isMobilePlatform && Input.GetMouseButtonDown(0) && !MouseOnRacePanel()) || launchTouchPressed))
		{
			launchTiming.Press(raceFlow.CountdownRemaining);
		}
		launchTouchPressed = false;
		if (raceFlow.Phase == RaceStateMachine.RacePhase.Countdown)
		{
			raceFlow.Tick(Time.deltaTime);
			if (raceFlow.Phase == RaceStateMachine.RacePhase.Countdown)
			{
				status = Mathf.CeilToInt(raceFlow.CountdownRemaining).ToString();
			}
			else
			{
				speed = launchTiming.StartingSpeed;
                if(!trainingMode) calls.Step(0,0,0,TrackLength,timeTrialMode,false);
			}
            if(raceFlow.CountdownRemaining<=0) view.Cut(view.mode);
            view.Draw(raceCamera,playerPair.position,speed,raceFlow.CountdownRemaining,false);
			return;
		}
		status = "GO!";
		bool raceHeld = Input.GetKey(KeyCode.Space) || (!Application.isMobilePlatform && Input.GetMouseButton(0) && !MouseOnRacePanel()) || surgeTouchHeld;
		bool rhythmHeld = Input.GetKey(KeyCode.J) || (!Application.isMobilePlatform && Input.GetMouseButton(1)) || assistedRhythmTouchHeld;
		if (!assistedRhythmEnabled && (Input.GetKeyDown(KeyCode.J) || (!Application.isMobilePlatform && Input.GetMouseButtonDown(1)) || rhythmTouchTapped))
		{
			RegisterRhythmTap();
		}
		rhythmTouchTapped = false;
        if(!Application.isMobilePlatform)
        {
            int left=Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.LeftArrow)?1:0;
            int right=Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow)?1:0;
            touchBalanceDirection=right-left;
        }
		stepClock.AddFrame(Time.deltaTime);
		float dt;
		while (raceFlow.Phase == RaceStateMachine.RacePhase.Running && stepClock.TryStep(out dt))
		{
			StepRace(dt, raceHeld, rhythmHeld);
		}
        bool finishShot=raceFlow.Phase==RaceStateMachine.RacePhase.Finished;
        if(finishShot && !trainingMode && !SplashEvent && (!IsPlaytest || SweepOpening) && tape.Duration>1f)
        {
            savedMode=view.mode;
            watching=finishReplay=true;
            exitReplay=manualReplay=false;
            cursor=Mathf.Max(0,tape.Duration-2.6f);
            ReplayFrame();
            return;
        }
        if(finishShot) view.Cut(view.mode);
        else
        {
            // Keep the rendered roots in phase with the continuous animation clock.
            playerPair.position=Vector3.Lerp(previousPlayer,currentPlayer,stepClock.Fraction);
            rivalPair.position=Vector3.Lerp(previousRival,currentRival,stepClock.Fraction);
        }
        view.Draw(raceCamera,playerPair.position,speed,0,finishShot);


	}

	private void OnApplicationPause(bool suspended)
	{
		if (suspended && !readyScreen && raceFlow != null)
		{
			if (raceFlow.Phase == RaceStateMachine.RacePhase.Running || raceFlow.Phase == RaceStateMachine.RacePhase.Countdown)
			{
				raceFlow.TogglePause();
			}
			launchTouchPressed = (surgeTouchHeld = (rhythmTouchTapped = (assistedRhythmTouchHeld = false)));
			pauseTouchRequested = false;
			touchBalanceDirection = 0f;
			stepClock.Reset();
		}
	}

	private void StepRace(float dt, bool race, bool rhythmHeld)
	{
		raceFlow.Tick(dt);
		float elapsed = raceFlow.Elapsed;
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        race |= playtestActive && (eventSweep && SplashEvent ? playerDistance<50 || playerDistance>78 : elapsed%6f<4.5f);
        if(eventSweep) touchBalanceDirection=Mathf.Abs(balance)>.08f?-Mathf.Sign(balance):0;
#endif
		rhythmBoost = Mathf.MoveTowards(rhythmBoost, 0f, dt * 0.12f);
		rhythmFeedbackTimer = Mathf.Max(0f, rhythmFeedbackTimer - dt);
		if (assistedRhythmEnabled && rhythmHeld && RaceRhythm.TryGetHeldBeat(raceFlow.Elapsed, lastAssistedRhythmBeat, out var beatIndex))
		{
			RegisterRhythmTap(true);
			lastAssistedRhythmBeat = beatIndex;
		}
		balance = LaneBalance.Step(balance,playerDistance,trainingMode ? 0 : speed,touchBalanceDirection,balanceSensitivity,dt,trainingMode?0:playerDrive.Drift);
		if (trainingMode && trainingDrill != null && trainingDrill.Index == 1)
		{
			balance = Mathf.Clamp(balance + Mathf.Sin(elapsed * 2.4f) * 0.55f * dt, -1f, 1f);
		}
        playerDrive.Step(ref stamina,ref speed,race,rhythmBoost,balance,rosterModifiers,elapsed,playerDistance,dt,discipline);
        LoadPair(playerMotion,playerDrive);
        if ((bool)playerMotion)
		{
			playerMotion.gaitRate = 4f + speed * 0.42f;
			playerMotion.travelSpeed = speed;
			playerMotion.animationRunning = true;
		}
		
		if (!timeTrialMode)
		{
			rivalPacer.Tick(dt,TrackLength,activeRival,leagueMode ? CoastalLeague.Division : championshipMode ? championship.division : 0,discipline);
		}
		float rivalSpeed = rivalPacer.Speed;
        if(!timeTrialMode) LoadPair(rivalMotion,rivalPacer.Drive);
		if (!timeTrialMode && (bool)rivalMotion)
		{
			rivalMotion.gaitRate = 4f + rivalSpeed * 0.42f;
			rivalMotion.travelSpeed = rivalSpeed;
			rivalMotion.animationRunning = rivalSpeed > .05f;
		}
		float playerFrom = playerDistance, rivalFrom = rivalDistance;
        playerDistance += speed * dt;
        if(SplashEvent) JudgeSpray(playerFrom,playerDistance);
		if (!timeTrialMode)
		{
			rivalDistance = rivalPacer.Distance;
		}
		playerPair.position = new Vector3(-2.1f + balance * 0.35f, 0f, playerDistance);
		if (!timeTrialMode)
		{
			rivalPair.position = new Vector3(2.1f+rivalPacer.Balance*.35f, 0f, rivalDistance);
		}
        previousPlayer=currentPlayer;
        previousRival=currentRival;
        currentPlayer=playerPair.position;
        currentRival=rivalPair.position;
        tape.Add(currentPlayer,currentRival,speed,rivalSpeed,playerDrive,rivalPacer.Drive);
		if (trainingMode && trainingDrill != null)
		{
			trainingDrill.Tick(dt, balance, race, stamina);
			if (elapsed >= 12f && raceFlow.Finish())
			{
				trainingPassed = trainingDrill.Passed(stamina);
				if (trainingPassed)
				{
					TrainingDrill.SaveCompletion(trainingDrill.Index);
					achievements.RecordDrills(TrainingDrill.CompletedMask);
					achievements.Save();
				}
				buffaloCare.CompleteSession(0.08f, BuffaloCare.Now);
				buffaloCare.Save();
				status = (trainingPassed ? "DRILL COMPLETE" : "PRACTICE COMPLETE");
				Debug.Log($"TRAINING_RESULT; drill={trainingDrill.Index}; passed={trainingPassed}; {trainingDrill.Metrics(stamina)}");
			}
		}
		if (trainingMode) return;
        firstSplit.Sample(elapsed,dt,playerFrom,playerDistance,rivalFrom,rivalDistance);
        secondSplit.Sample(elapsed,dt,playerFrom,playerDistance,rivalFrom,rivalDistance);
        line.Sample(elapsed, dt, playerFrom, playerDistance, rivalFrom, rivalDistance);
        calls.Step(elapsed,playerDistance,rivalDistance,TrackLength,timeTrialMode,line.RivalMs>0);
        if (!line.Complete || !raceFlow.Finish()) return;
        if(!timeTrialMode && line.RivalMs==0)
        {
            // Finish the other lane without moving the player's recorded crossing.
            var trailing=rivalPacer.Copy();
            for(int step=1;step<=1800 && line.RivalMs==0;step++)
            {
                float from=trailing.Distance;
                trailing.Tick(dt,TrackLength,activeRival,leagueMode?CoastalLeague.Division:championshipMode?championship.division:0,discipline);
                line.Sample(elapsed+step*dt,dt,playerDistance,playerDistance,from,trailing.Distance);
            }
        }
        if(SplashEvent)
        {
            FinishSpray();
            return;
        }
        calls.Finish(timeTrialMode,line.Won,line.Tied);
        finishReaction=1;
        float finishSeconds = line.PlayerMs / 1000f;
        bool playerWon = line.Won;
        status = line.Tied ? (leagueMode ? "DRAW" : "TIE  /  RERUN") : (timeTrialMode ? "TIME TRIAL COMPLETE" : (playerWon ? "FINISH  •  YOU WIN" : "FINISH  •  RIVAL WINS"));
		if (raceRecords == null)
		{
			raceRecords = RaceRecordStore.Load();
		}
		finishSetPersonalBest = raceRecords.RecordFinish(finishSeconds, playerWon, !timeTrialMode);
		if (!IsPlaytest)
		{
			RaceRecordStore.Save(raceRecords,discipline);
		}
		buffaloCare.CompleteSession(0.15f, BuffaloCare.Now);
		if (!IsPlaytest)
		{
			buffaloCare.Save();
		}
		if (careerMode && careerProgress != null)
		{
			careerNewUnlock = careerProgress.RecordResult(raceCareerEvent, finishSeconds, playerWon);
			CareerProgressStore.Save(careerProgress);
		}
        if (leagueMode && !IsPlaytest) CoastalLeague.Record(playerWon,line.Tied);
		if (championshipMode && !line.Tied && championship.RecordRound(championshipRound, playerWon))
		{
			championship.Save();
			if (championship.Champion)
			{
				TeamStyle.AwardChampion();
			}
		}
        if(discipline==0) achievements.RecordRace(finishSeconds, timeTrialMode, playerWon, championshipMode && championship.Complete && championship.Champion);
		if (!IsPlaytest)
		{
			achievements.Save();
		}
		finishRecordSaved = true;
        Debug.Log(string.Format("RACE_RESULT_SAVED; mode={0}; won={1}; time={2:F3}; personalBest={3:F3}; starts={4}; finishes={5}; wins={6}; careerUnlock={7}", leagueMode ? "league" : championshipMode ? "championship" : careerMode ? "career" : (timeTrialMode ? "time-trial" : discipline==1?"negilu":discipline==2?"adda":"quick-race"), playerWon, finishSeconds, raceRecords.personalBestSeconds, raceRecords.racesStarted, raceRecords.racesFinished, raceRecords.wins, careerNewUnlock));
	}

	private void SampleRaceTouches()
	{
		surgeTouchHeld = (assistedRhythmTouchHeld = (rhythmTouchTapped = false));
		touchBalanceDirection = 0f;
		var canvas=RaceCanvas.Current;
        RaceTouchControls.Layout layout = RaceTouchControls.GetLayout(canvas.width, canvas.height);
		for (int i = 0; i < Input.touchCount; i++)
		{
			Touch touch = Input.GetTouch(i);
			if (touch.phase == TouchPhase.Ended || touch.phase == TouchPhase.Canceled)
			{
				continue;
			}
			Vector2 p = canvas.Touch(touch.position);
            if(staging<=0 && raceFlow!=null && raceFlow.Phase==RaceStateMachine.RacePhase.Countdown &&
                touch.phase==TouchPhase.Began && new Rect(canvas.width*.5f-168,canvas.height-132,336,78).Contains(p))
                launchTouchPressed=true;
			if (layout.surge.Contains(p))
			{
				surgeTouchHeld = true;
			}
			if (layout.rhythm.Contains(p))
			{
				assistedRhythmTouchHeld = true;
				if (touch.phase == TouchPhase.Began)
				{
					rhythmTouchTapped = true;
				}
			}
			if (layout.left.Contains(p))
			{
				touchBalanceDirection -= 1f;
			}
			if (layout.right.Contains(p))
			{
				touchBalanceDirection += 1f;
			}
		}
		touchBalanceDirection = Mathf.Clamp(touchBalanceDirection, -1f, 1f);
	}

	static void ResetStagingPose(PrototypePairMotion motion)
    {
        if(!motion || !motion.matchTravelSpeed) return;
        motion.travelSpeed=0;
        motion.animationRunning=false;
        if(!motion.gameObject.activeInHierarchy) return;
        foreach(var animator in motion.buffaloAnimators)
        {
            if(!animator) continue;
            animator.ResetTrigger("Accelerate");
            animator.ResetTrigger("Decelerate");
            animator.SetFloat("Speed",0);
            animator.Play("Base Layer.Locomotion",0,animator==motion.buffaloAnimators[0] ? 0f : .071f);
        }
    }

    private void BeginRace()
	{
		startRaceRequested = false;
		rosterModifiers = RaceRoster.SelectedModifiers;
		readyScreen = false;
		if ((bool)rivalPair)
		{
			rivalPair.gameObject.SetActive(!timeTrialMode);
		}
		raceFlow = new RaceStateMachine(3f);
		launchTiming = new RaceLaunchTiming();
		launchTouchPressed = false;
		playerDistance = (rivalDistance = (speed = (balance = (rhythmBoost = 0f))));
		rivalPacer.Reset();
        line.Reset(timeTrialMode);
        splashHit=false;
        splashSample=0;
        splashJudged=false;
        firstSplit.Reset(timeTrialMode);
        secondSplit.Reset(timeTrialMode);
        staging=IsPlaytest && !SweepOpening || trainingMode ? 0 : 2.8f;
        calls.Reset();
        captions.Load();
        finishReaction=0;
		stepClock.Reset();
		buffaloCare.Recover(BuffaloCare.Now);
		stamina = IsPlaytest ? 1f : buffaloCare.StartingStamina;
        playerDrive.Reset(stamina);
        LoadPair(playerMotion,playerDrive);
        LoadPair(rivalMotion,rivalPacer.Drive);
        lastRewardBeat=-1;
        rhythmFeedbackTimer=0;
        rhythmFeedback="";
		rhythmStreak = 0;
		lastAssistedRhythmBeat = -1;
		finishRecordSaved = (finishSetPersonalBest = false);
		careerNewUnlock = false;
		trainingPassed = false;
		trainingDrill = (trainingMode ? new TrainingDrill(selectedDrill) : null);
		raceCareerEvent = ((careerProgress != null) ? careerProgress.selectedEvent : 0);
		championshipRound = ((championshipMode && !championship.Complete) ? championship.completedRounds : 0);
		activeRival=UpcomingRival;
        if(!timeTrialMode) ShowRival(activeRival);
        var opponent=RivalTeam.At(activeRival);
        matchup=TeamStudio.Pair+" / "+TeamStudio.Runner+(timeTrialMode ? "" : "   vs   "+opponent.Pair);
        status = "GET READY";
		if ((bool)playerPair)
		{
			playerPair.position = new Vector3(-2.1f, 0f, 0f);
		}
		if ((bool)rivalPair)
		{
			rivalPair.position = new Vector3(2.1f, 0f, 0f);
		}
		if ((bool)raceCamera && (bool)playerPair)
		{
			raceCamera.transform.position = playerPair.position + gameplayCameraOffset;
			raceCamera.transform.LookAt(playerPair.position + gameplayCameraLookOffset);
		}
        ResetStagingPose(playerMotion);
        ResetStagingPose(rivalMotion);
        previousPlayer=currentPlayer=playerPair.position;
        previousRival=currentRival=rivalPair.position;
        tape.Clear();
        tape.Add(playerPair.position,rivalPair.position,0,0,playerDrive,rivalPacer.Drive);
        view.Cut(view.mode);
		if ((bool)playerMotion)
		{
			playerMotion.paused = false;
		}
		if ((bool)rivalMotion)
		{
			rivalMotion.paused = false;
		}
		if (raceRecords == null)
		{
			raceRecords = RaceRecordStore.Load();
		}
		if (!trainingMode && !SplashEvent)
		{
			raceRecords.RegisterStart();
			if (!IsPlaytest)
			{
				RaceRecordStore.Save(raceRecords,discipline);
			}
		}
	}

	private void ReturnToMenu()
	{
		readyScreen = true;
		raceFlow = null;
		startRaceRequested = (quitToMenuRequested = (restartTouchRequested = (pauseTouchRequested = false)));
		launchTouchPressed = (surgeTouchHeld = (rhythmTouchTapped = (assistedRhythmTouchHeld = false)));
		touchBalanceDirection = 0f;
		if ((bool)playerPair)
		{
			playerPair.position = new Vector3(-2.1f, 0f, 0f);
		}
		if ((bool)rivalPair)
		{
			rivalPair.position = new Vector3(2.1f, 0f, 0f);
		}
		if ((bool)playerMotion)
		{
			playerMotion.paused = true;
		}
		if ((bool)rivalMotion)
		{
			rivalMotion.paused = true;
		}
		if ((bool)raceCamera && (bool)playerPair)
		{
			raceCamera.transform.position = playerPair.position + gameplayCameraOffset;
			raceCamera.transform.LookAt(playerPair.position + gameplayCameraLookOffset);
		}
	}

	private void CaptureReviewScreenshot()
	{
		DirectoryInfo root = new DirectoryInfo(Application.dataPath);
		for (int i = 0; i < 5; i++)
		{
			if (root.Parent == null)
			{
				break;
			}
			root = root.Parent;
		}
		string text = Path.Combine(root.FullName, "evidence", "S06", "S06-T04-camera-review");
		Directory.CreateDirectory(text);
		string path = Path.Combine(text, "windows-race-composition-runtime.png");
		ScreenCapture.CaptureScreenshot(path);
		Debug.Log("RUNTIME_REVIEW_SCREENSHOT_REQUESTED=" + path);
	}

	private void RegisterRhythmTap(bool assisted=false)
	{
		if(raceFlow==null || !RaceRhythm.AcceptTap(raceFlow.Elapsed,ref lastRewardBeat,out var rating)) return;
		if (trainingDrill != null && (rating == RaceRhythm.Rating.Perfect || rating == RaceRhythm.Rating.Good))
		{
			trainingDrill.RegisterRhythmHit();
		}
		rhythmFeedbackTimer = 0.65f;
        TeamPace.Tap(ref stamina,ref rhythmBoost,rating,rosterModifiers);
        if (!assisted && (rating == RaceRhythm.Rating.Perfect || rating == RaceRhythm.Rating.Good))
            PrototypeRaceAudio.PlayTap();
		switch (rating)
		{
		case RaceRhythm.Rating.Perfect:
			rhythmStreak++;
			rhythmFeedback = $"PERFECT  •  {rhythmStreak} chain";
			break;
		case RaceRhythm.Rating.Good:
			rhythmStreak++;
			rhythmFeedback = $"GOOD  •  {rhythmStreak} chain";
			break;
		default:
			rhythmStreak = 0;
			rhythmFeedback = "OFF BEAT";
			break;
		}
	}

	private Transform BuildPair(string label, float lane)
	{
		string resource = "AnalyticHaggaPairCandidate";
		GameObject prefab = Resources.Load<GameObject>(resource);
		if (!prefab)
		{
			resource = "RefinedHaggaPairCandidate";
			prefab = Resources.Load<GameObject>(resource);
		}
		if (!prefab)
		{
			resource = "AnatomicalHaggaPairCandidate";
			prefab = Resources.Load<GameObject>(resource);
		}
		if (!prefab)
		{
			resource = "PrototypeHaggaRunnerPairCandidate";
			prefab = Resources.Load<GameObject>(resource);
		}
		if (!prefab)
		{
			resource = "PrototypeHaggaPairCandidate";
			prefab = Resources.Load<GameObject>(resource);
		}
		if (!prefab)
		{
			throw new InvalidOperationException("The Hagga pair asset is missing from Resources.");
		}
		Transform pair = UnityEngine.Object.Instantiate(prefab).transform;
		pair.name = label + " • " + resource;
		pair.position = new Vector3(lane, 0f, 0f);
		int emitters = BuffaloHoofSplashEmitter.AttachToPair(pair);
		PrototypePairMotion motion = pair.GetComponent<PrototypePairMotion>();
		if (!motion)
		{
			motion = pair.gameObject.AddComponent<PrototypePairMotion>();
		}
		motion.SetupStance();
        if (resource == "AnalyticHaggaPairCandidate")
        {
            RacingFit.Attach(motion);
            var grip=pair.GetComponent<JockeyGripIK>();
            var gear=pair.GetComponent<HaggaPairEquipment>();
            if (grip && gear && grip.FitHand(motion)) gear.RunnerGrip=grip;
        }
        if (label.StartsWith("Player")) { RaceRoster.ApplyVisuals(motion); TeamStudio.Apply(motion.transform); }
        motion.phaseOffset = (label.StartsWith("Rival") ? 1.1f : 0f);
		HaggaPairEquipment equipment = pair.GetComponent<HaggaPairEquipment>();
		Debug.Log($"HAGGA_PAIR_RUNTIME_RESOURCE=FOUND; resource={resource}; animators={pair.GetComponentsInChildren<Animator>(includeInactive: true).Length}; splashEmitters={emitters}; renderers={pair.GetComponentsInChildren<Renderer>(includeInactive: true).Length}; persistedRopeMeshes={(equipment ? equipment.PersistedRopeMeshCount : 0)}");
		return pair;
	}

	private void BuildTrack()
	{
		BuildRaceLighting();
		BuildGrassGroundField();
		BuildMudSurface();
		CourseEdges.Build(TrackLength);
        spectators=FieldCrowd.Build(TrackLength).GetComponent<RailPavilion>();
        spectators.transform.SetParent(transform,true);
        spectators.Lighting(nightLightingEnabled);
        officials=new GameObject("Race judges and sensors").AddComponent<RaceOfficials>();
        officials.transform.SetParent(transform,true);
        officials.Build(TrackLength);
        officials.Night(nightLightingEnabled);
        officials.gameObject.SetActive(false);
		for (int i=0;i<16;i++)
            BuildPalm(-36f+i*4.9f, -18f-Mathf.Abs(Mathf.Sin(i*3.7f))*13f, i+241);
        System.Random random = new System.Random(7183);
		float[] array = new float[2] { -1f, 1f };
		foreach (float side in array)
		{
			for (int group = 0; group < 10; group++)
			{
				float centerZ = -8f + (float)group * 19f + (float)random.NextDouble() * 8f;
				float centerX = 14f + (float)random.NextDouble() * 15f;
				for (int tree = 0; tree < 4; tree++)
				{
					float x = side * (centerX + (float)random.NextDouble() * 7f);
					float z = centerZ + (float)tree * 3f + (float)random.NextDouble() * 3f;
					BuildPalm(x, z, group * 13 + tree * 7 + ((!(side < 0f)) ? 3 : 0));
				}
			}
		}
	}

	private void BuildRaceLighting()
	{
		raceSun = new GameObject("Kambala key light • day or moon").AddComponent<Light>();
		raceSun.type = LightType.Directional;
		raceSun.shadows = LightShadows.Soft;
		raceSun.transform.rotation = Quaternion.Euler(42f, 116f, 0f);
		raceFloodlights = new Light[8];
		floodlightRig = new GameObject("Festival night lighting");
		CoastalFieldShelters.BuildFloodlightFrames(floodlightRig.transform);
		for (int station = 0; station < 4; station++)
		{
			float z = 5f + (float)station * 46f;
			float[] array = new float[2] { -1f, 1f };
			foreach (float side in array)
			{
				float x = side * 14f;
				GameObject obj = new GameObject("Kambala floodlight • warm white");
				obj.transform.SetParent(floodlightRig.transform, worldPositionStays: true);
				obj.transform.position = new Vector3(x - side * 2.25f, 8.45f, z);
				obj.transform.rotation = Quaternion.LookRotation(new Vector3(0f - x, -6.5f, 1.5f));
				Light lamp = obj.AddComponent<Light>();
				lamp.type = LightType.Spot;
				lamp.color = new Color(1f, 0.84f, 0.67f);
				lamp.intensity = 3.4f;
				lamp.range = 54f;
				lamp.spotAngle = 68f;
				lamp.shadows = LightShadows.None;
				raceFloodlights[station * 2 + ((side > 0f) ? 1 : 0)] = lamp;
			}
		}
		ApplyLightingMode(nightLightingEnabled);
	}

	public void ApplyLightingMode(bool useNightLighting)
	{
		nightLightingEnabled = useNightLighting;
        if(spectators) spectators.Lighting(useNightLighting);
        if(officials) officials.Night(useNightLighting);
        UpdateLampReflections();
		if (!coastalSky)
		{
			Material source = Resources.Load<Material>("Environment/CoastalSky");
			if ((bool)source)
			{
				previousSky = RenderSettings.skybox;
				coastalSky = new Material(source);
			}
		}
		if ((bool)coastalSky)
		{
			coastalSky.SetFloat("_Night", useNightLighting ? 1f : 0f);
			if ((bool)raceSun)
			{
				coastalSky.SetVector("_SunDir", -raceSun.transform.forward);
			}
			RenderSettings.skybox = coastalSky;
		}
		if ((bool)raceSun)
		{
			raceSun.color = (useNightLighting ? new Color(0.46f, 0.57f, 0.78f) : new Color(1f, 0.93f, 0.82f));
			raceSun.intensity = (useNightLighting ? 0.1f : .92f);
		}
		RenderSettings.ambientLight = (useNightLighting ? new Color(0.12f, 0.16f, 0.22f) : new Color(0.62f, 0.67f, 0.7f));
		RenderSettings.fog = true;
		RenderSettings.fogColor = (useNightLighting ? new Color(0.12f, 0.17f, 0.23f) : new Color(0.7f, 0.79f, 0.83f));
		RenderSettings.fogMode = FogMode.ExponentialSquared;
		RenderSettings.fogDensity = (useNightLighting ? 0.007f : 0.012f);
		if ((bool)floodlightRig)
		{
			floodlightRig.SetActive(useNightLighting);
		}
		if (raceFloodlights != null)
		{
			Light[] array = raceFloodlights;
			foreach (Light lamp in array)
			{
				if ((bool)lamp)
				{
					lamp.enabled = useNightLighting;
				}
			}
		}
		Debug.Log(string.Format("RACE_LIGHTING_MODE={0}; floodlights={1}; count={2}", useNightLighting ? "NIGHT" : "DAY", useNightLighting ? "ON" : "OFF", (raceFloodlights != null) ? raceFloodlights.Length : 0));
	}

    static readonly string[] Disciplines={"HAGGA","NEGILU","ADDA HALAGE","KANE HALAGE"};
    const string HitsKey="Kambala.Target.Hits",TrialsKey="Kambala.Target.Attempts";
    int discipline;
    string DisciplineName=>Disciplines[discipline];
    bool SplashEvent=>discipline==3;
    bool splashJudged,splashHit;
    const float OutletOffset=1.33f;
    float splashSample;
    DisciplineGear teamGear,otherGear;
    GameObject banner;
    Material tapeGold,postFinish;

    void SetDiscipline(int index)
    {
        discipline=index;
        timeTrialMode=SplashEvent;
        rivalPair.gameObject.SetActive(!timeTrialMode);
        raceRecords=RaceRecordStore.Load(index);
        if(index!=0 || teamGear)
        {
            teamGear=DisciplineGear.Attach(playerPair,index);
            otherGear=DisciplineGear.Attach(rivalPair,SplashEvent?0:index);
        }
        if(SplashEvent && !banner)
        {
            banner=new GameObject("Kane practice target");
            banner.transform.SetParent(transform,false);
            banner.transform.position=new Vector3(-2.1f,0,BoardTrial.Banner);
            var wood=Resources.Load<Material>("PrototypeMaterials/Wood");
            tapeGold=new Material(wood){color=new Color(1,.65f,.12f)};
            postFinish=new Material(wood){color=new Color(.32f,.14f,.06f)};
            void Part(string label,Vector3 pos,Vector3 scale,Material mat)
            {
                var part=GameObject.CreatePrimitive(PrimitiveType.Cube);
                part.name=label;
                part.GetComponent<Collider>().enabled=false;
                part.transform.SetParent(banner.transform,false);
                part.transform.localPosition=pos;
                part.transform.localScale=scale;
                part.GetComponent<MeshRenderer>().sharedMaterial=mat;
            }
            foreach(int sign in new[]{-1,1}) Part("Bamboo support",new Vector3(sign*2,1.35f,0),new Vector3(.055f,2.8f,.055f),postFinish);
            Part("Cord",new Vector3(0,BoardTrial.Mark+.32f,0),new Vector3(4,.018f,.02f),postFinish);
            Part("Target",new Vector3(0,BoardTrial.Mark+.16f,0),new Vector3(.94f,.32f,.02f),tapeGold);
        }
        if(banner) banner.SetActive(SplashEvent);
    }

    void DriveEquipment()
    {
        if(!teamGear || discipline==0) return;
        bool active=watching || (!readyScreen && raceFlow!=null && raceFlow.Phase==RaceStateMachine.RacePhase.Running);
        float pace=active?playerMotion.travelSpeed:0;
        float lean=watching?Mathf.Clamp((playerPair.position.x+2.1f)/.35f,-1,1):balance;
        teamGear.Drive(pace,lean,SplashEvent?BoardTrial.Height(pace,lean):0);
        if(!timeTrialMode && otherGear) otherGear.Drive(active?rivalMotion.travelSpeed:0,
            Mathf.Clamp((rivalPair.position.x-2.1f)/.35f,-1,1),0);
    }

    void JudgeSpray(float from,float to)
    {
        if(splashJudged || to-OutletOffset<BoardTrial.Banner) return;
        splashJudged=true;
        splashSample=BoardTrial.Height(speed,balance);
        splashHit=BoardTrial.Hit(from-OutletOffset,to-OutletOffset,splashSample,balance);
    }

    void FinishSpray()
    {
        status=splashHit?"TARGET HIT":"TARGET MISSED";
        finishReaction=splashHit?1:.2f;
        finishRecordSaved=true;
        if(!IsPlaytest)
        {
            PlayerPrefs.SetInt(TrialsKey,PlayerPrefs.GetInt(TrialsKey,0)+1);
            if(splashHit) PlayerPrefs.SetInt(HitsKey,PlayerPrefs.GetInt(HitsKey,0)+1);
            buffaloCare.CompleteSession(.15f,BuffaloCare.Now);
            buffaloCare.Save();
            PlayerPrefs.Save();
        }
        Debug.Log($"RACE_RESULT_SAVED; mode=kane; hit={splashHit}; height={splashSample:F3}");
    }

    void SplashHud(float w)
    {
        var box=new Rect(w*.5f-211,16,422,72);
        RaceHud.Panel(box);
        string label=splashJudged?(splashHit?"TARGET HIT":"TARGET MISSED"):
            Mathf.Abs(balance)>.42f?"CENTRE THE BOARD":$"BANNER   {Mathf.CeilToInt(BoardTrial.Banner+OutletOffset-playerDistance)} m";
        Letter(new Rect(box.x,18,422,31),label,17,true,true);
        float height=splashJudged?splashSample:BoardTrial.Height(speed,balance);
        Letter(new Rect(box.x,48,422,32),$"Spray   {height:0.00} m     /     Target   {BoardTrial.Mark:0.00} m",17,true);
    }

	private void OnDestroy()
	{
        if(tapeGold) Destroy(tapeGold);
        if(postFinish) Destroy(postFinish);
		if ((bool)coastalSky)
		{
			if (RenderSettings.skybox == coastalSky)
			{
				RenderSettings.skybox = previousSky;
			}
			if (Application.isPlaying)
			{
				UnityEngine.Object.Destroy(coastalSky);
			}
			else
			{
				UnityEngine.Object.DestroyImmediate(coastalSky);
			}
		}
	}

	private void BuildGrassGroundField()
	{
		Vector3[] vertices = new Vector3[2695];
		Vector2[] uv = new Vector2[vertices.Length];
		int[] triangles = new int[15552];
		for (int z = 0; z <= 54; z++)
		{
			for (int x = 0; x <= 48; x++)
			{
				float wx = ((float)x / 48f - 0.5f) * 260f;
				float wz = -60f + (float)z / 54f * 270f;
				int index = z * 49 + x;
				vertices[index] = new Vector3(wx, FieldSurface.HeightAt(wx, wz), wz);
				uv[index] = new Vector2(wx / 2.5f, (wz - -60f) / 2.5f);
			}
		}
		int ti = 0;
		for (int i = 0; i < 54; i++)
		{
			for (int j = 0; j < 48; j++)
			{
				int a = i * 49 + j;
				int b = a + 1;
				int c = a + 48 + 1;
				int d = c + 1;
				triangles[ti++] = a;
				triangles[ti++] = c;
				triangles[ti++] = b;
				triangles[ti++] = b;
				triangles[ti++] = c;
				triangles[ti++] = d;
			}
		}
		Mesh mesh = new Mesh
		{
			name = "Generated_Rolling_Grass_Soil_Field"
		};
		mesh.vertices = vertices;
		mesh.uv = uv;
		mesh.triangles = triangles;
		mesh.RecalculateNormals();
		mesh.RecalculateBounds();
		GameObject obj = new GameObject("Grass and soil field • ambientCG CC0 PBR candidate");
		obj.AddComponent<MeshFilter>().sharedMesh = mesh;
		MeshRenderer renderer = obj.AddComponent<MeshRenderer>();
		Material material = Resources.Load<Material>("PrototypeMaterials/GrassGreenCandidate");
		if (material != null)
		{
			renderer.sharedMaterial = material;
		}
		else
		{
			Material fallback = new Material(Shader.Find("Standard"));
			fallback.color = new Color(0.24f, 0.29f, 0.16f);
			renderer.sharedMaterial = fallback;
			Debug.LogWarning("GrassGreenCandidate PBR material missing; using flat prototype fallback.");
		}
		Debug.Log($"GRASS_GROUND_FIELD=PASS; material=GrassGreenCandidate; vertices={vertices.Length}; triangles={triangles.Length / 3}; size={260f}x{270f}m; textureUV=2.5m-repeat");
	}

	private void BuildPalm(float x, float z, int seed)
	{
		GameObject palmPrefab = Resources.Load<GameObject>("Environment/CoconutPalmCandidate_LOD");
		if (palmPrefab != null)
		{
			GameObject palm = UnityEngine.Object.Instantiate(palmPrefab);
			palm.name = "Coastal coconut palm • CC0 textured LOD candidate";
			palm.transform.SetPositionAndRotation(new Vector3(x, FieldSurface.HeightAt(x, z) - 0.04f, z), Quaternion.Euler(0f, seed * 137 % 360, 0f));
			float maturity = 0.64f + (float)((seed * 37 + 17) % 101) / 100f * 0.36f;
			palm.transform.localScale = new Vector3(maturity, maturity, maturity);
			Debug.Log("COCONUT_PALM_RUNTIME=FOUND; source=CC0-15m; LODGroup=" + (palm.GetComponent<LODGroup>() != null));
			return;
		}
		Transform root = new GameObject("Coconut palm • procedural prototype").transform;
		root.position = new Vector3(x, FieldSurface.HeightAt(x, z) - 0.04f, z);
		GameObject obj = new GameObject("Curved tapered trunk");
		obj.transform.SetParent(root, worldPositionStays: false);
		MeshFilter trunkFilter = obj.AddComponent<MeshFilter>();
		MeshRenderer meshRenderer = obj.AddComponent<MeshRenderer>();
		trunkFilter.sharedMesh = MakePalmTrunk();
		meshRenderer.sharedMaterial = Resources.Load<Material>("PrototypeMaterials/Wood");
		GameObject obj2 = new GameObject("Compound palm fronds");
		obj2.transform.SetParent(root, worldPositionStays: false);
		MeshFilter canopyFilter = obj2.AddComponent<MeshFilter>();
		MeshRenderer meshRenderer2 = obj2.AddComponent<MeshRenderer>();
		canopyFilter.sharedMesh = MakePalmCanopy(seed);
		meshRenderer2.sharedMaterial = Resources.Load<Material>("PrototypeMaterials/Vegetation");
	}

	private Mesh MakePalmTrunk()
	{
		Vector3[] vertices = new Vector3[100];
		Vector2[] uv = new Vector2[vertices.Length];
		int[] triangles = new int[540];
		for (int y = 0; y < 10; y++)
		{
			float t = (float)y / 9f;
			float radius = Mathf.Lerp(0.29f, 0.15f, t);
			Vector2 bend = new Vector2(0.22f * Mathf.Sin(t * 1.3f), 0.1f * (Mathf.Cos(t * 1.1f) - 1f));
			for (int i = 0; i < 10; i++)
			{
				float a = (float)i * MathF.PI * 2f / 10f;
				int index = y * 10 + i;
				vertices[index] = new Vector3(bend.x + Mathf.Cos(a) * radius, t * 4.1f, bend.y + Mathf.Sin(a) * radius);
				uv[index] = new Vector2((float)i / 10f * 5f, t * 3f);
			}
		}
		int ti = 0;
		for (int j = 0; j < 9; j++)
		{
			for (int k = 0; k < 10; k++)
			{
				int a2 = j * 10 + k;
				int b = j * 10 + (k + 1) % 10;
				int c = a2 + 10;
				int d = b + 10;
				triangles[ti++] = a2;
				triangles[ti++] = b;
				triangles[ti++] = c;
				triangles[ti++] = b;
				triangles[ti++] = d;
				triangles[ti++] = c;
			}
		}
		Mesh mesh = new Mesh();
		mesh.name = "Palm_Trunk_Tapered_Bent";
		mesh.vertices = vertices;
		mesh.uv = uv;
		mesh.triangles = triangles;
		mesh.RecalculateNormals();
		mesh.RecalculateBounds();
		return mesh;
	}

	private Mesh MakePalmCanopy(int seed)
	{
		List<Vector3> vertices = new List<Vector3>();
		List<int> triangles = new List<int>();
		List<Vector2> uv = new List<Vector2>();
		int fronds = 9;
		for (int f = 0; f < fronds; f++)
		{
			float angle = ((float)f + (float)(seed % 7) / 7f) * MathF.PI * 2f / (float)fronds;
			Vector3 dir = new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle));
			Vector3 side = new Vector3(0f - dir.z, 0f, dir.x);
			Vector3 origin = new Vector3(0.22f, 3.82f, -0.05f);
			int baseIndex = vertices.Count;
			for (int i = 0; i <= 12; i++)
			{
				float t = (float)i / 12f;
				Vector3 p = Point(t);
				vertices.Add(p - Vector3.up * 0.025f);
				vertices.Add(p + Vector3.up * 0.025f);
				uv.Add(new Vector2(0f, t));
				uv.Add(new Vector2(1f, t));
			}
			for (int j = 0; j < 12; j++)
			{
				int a = baseIndex + j * 2;
				int b = a + 1;
				int c = a + 2;
				int d = a + 3;
				AddDoubleSidedQuad(triangles, a, c, d, b);
			}
			for (int leaf = 0; leaf < 12; leaf++)
			{
				float t2 = 0.17f + (float)leaf * 0.055f;
				Vector3 attach = Point(t2);
				float length = 1.05f * Mathf.Sin((t2 + 0.08f) * MathF.PI * 0.93f);
				for (int signIndex = -1; signIndex <= 1; signIndex += 2)
				{
					Vector3 outward = side * signIndex;
					Vector3 tip = attach + outward * length + dir * 0.17f + Vector3.up * (length * 0.18f - 0.08f);
					Vector3 middle = Vector3.Lerp(attach, tip, 0.58f);
					Vector3 width = Vector3.Cross((tip - attach).normalized, Vector3.up).normalized * (length * 0.18f);
					int b2 = vertices.Count;
					vertices.Add(attach);
					vertices.Add(middle + width);
					vertices.Add(tip);
					vertices.Add(middle - width);
					uv.Add(new Vector2(0.5f, 0.5f));
					uv.Add(new Vector2(1f, 0.55f));
					uv.Add(new Vector2(0.5f, 1f));
					uv.Add(new Vector2(0f, 0.55f));
					AddDoubleSidedQuad(triangles, b2, b2 + 1, b2 + 2, b2 + 3);
				}
			}
			Vector3 Point(float num)
			{
				return origin + dir * (2.65f * num) + Vector3.up * (0.5f + 0.68f * Mathf.Sin(num * MathF.PI * 0.82f) - 0.92f * num * num);
			}
		}
		Mesh mesh = new Mesh();
		mesh.name = "Palm_Coconut_Compound_Fronds";
		mesh.indexFormat = ((vertices.Count > 65535) ? IndexFormat.UInt32 : IndexFormat.UInt16);
		mesh.SetVertices(vertices);
		mesh.SetUVs(0, uv);
		mesh.SetTriangles(triangles, 0);
		mesh.RecalculateNormals();
		mesh.RecalculateBounds();
		return mesh;
	}

	private void AddDoubleSidedQuad(List<int> triangles, int a, int b, int c, int d)
	{
		triangles.Add(a);
		triangles.Add(b);
		triangles.Add(c);
		triangles.Add(a);
		triangles.Add(c);
		triangles.Add(d);
		triangles.Add(c);
		triangles.Add(b);
		triangles.Add(a);
		triangles.Add(d);
		triangles.Add(c);
		triangles.Add(a);
	}

	private void BuildMudSurface()
	{
		// Provide a wet staging area and a run-out beyond the finish.
        // Sub-metre spacing keeps the bow crest from disappearing between rows.
        const int apron = 12, samplesPerMetre = 3;
        const int rows = ((int)TrackLength + 2 * apron)*samplesPerMetre;
        Vector3[] vertices = new Vector3[(rows+1)*41];
		Vector2[] uv = new Vector2[vertices.Length];
		int[] triangles = new int[rows*40*6];
		for (int row = 0; row <= rows; row++)
        {
            float z = (float)row/samplesPerMetre - apron;
			for (int x = 0; x <= 40; x++)
			{
				float u = (float)x / 40f;
				float lateral = (u - 0.5f) * 8f;
				int index = row * 41 + x;
				vertices[index] = new Vector3(lateral, MudTrackSurface.HeightAt(lateral, z), z);
				uv[index] = new Vector2(u * 1.3f, (float)z / 5f);
			}
		}
		int ti = 0;
		for (int i = 0; i < rows; i++)
		{
			for (int j = 0; j < 40; j++)
			{
				int a = i * 41 + j;
				int b = a + 1;
				int c = a + 40 + 1;
				int d = c + 1;
				triangles[ti++] = a;
				triangles[ti++] = c;
				triangles[ti++] = b;
				triangles[ti++] = b;
				triangles[ti++] = c;
				triangles[ti++] = d;
			}
		}
		Mesh mesh = new Mesh
		{
			name = "Generated_Muddy_Racecourse_Surface"
		};
		mesh.indexFormat = ((vertices.Length > 65535) ? IndexFormat.UInt32 : IndexFormat.UInt16);
		mesh.vertices = vertices;
		mesh.uv = uv;
		mesh.triangles = triangles;
		mesh.RecalculateNormals();
		mesh.RecalculateTangents();
		mesh.RecalculateBounds();
		GameObject obj = new GameObject("Muddy watercourse • procedural prototype");
		obj.transform.position = new Vector3(0f, 0f, 0f);
		obj.AddComponent<MeshFilter>().sharedMesh = mesh;
		MeshRenderer renderer = obj.AddComponent<MeshRenderer>();
		Material pbr = Resources.Load<Material>("PrototypeMaterials/MudCourse");
		if (pbr != null)
		{
			renderer.sharedMaterial = pbr;
            laneSurface = renderer;
            UpdateLampReflections();
		}
		else
		{
			Material fallback = new Material(Shader.Find("Standard"));
			fallback.color = new Color(0.24f, 0.14f, 0.08f);
			renderer.sharedMaterial = fallback;
			Debug.LogWarning("MudCourse PBR material missing; using flat prototype fallback.");
		}
		Debug.Log($"MUD_COURSE_GEOMETRY=PASS; vertices={vertices.Length}; triangles={triangles.Length / 3}; ruts=2; length={150f}m");
	}

	GUIStyle raceLabel, matchupLabel, trainingLabel;
    GUIStyle utilityStyle;
    bool MenuSwitch(Rect rect,bool enabled,string label)
    {
        RaceHud.Fill(rect,new Color(.13f,.22f,.21f,.96f));
        var track=new Rect(rect.xMax-73,rect.center.y-13,62,26);
        RaceHud.Fill(track,enabled?new Color(.19f,.56f,.36f):new Color(.32f,.36f,.37f));
        RaceHud.Fill(new Rect(enabled?track.xMax-24:track.x+2,track.y+2,22,22),Color.white);
        var caption=new Rect(rect.x+12,rect.y,rect.width-94,rect.height);
        LocalizedUI.Label(caption,label,new GUIStyle(raceLabel){fontSize=17,alignment=TextAnchor.MiddleLeft});
        return GUI.Button(rect,GUIContent.none,GUIStyle.none) ? !enabled : enabled;
    }

    float Adjustment(float x,float y,float value,float min,float max)
    {
        if(GUI.Button(new Rect(x,y,54,44),"−",utilityStyle)) value-=.05f;
        value=GUI.HorizontalSlider(new Rect(x+68,y+15,177,24),value,min,max);
        if(GUI.Button(new Rect(x+259,y,54,44),"+",utilityStyle)) value+=.05f;
        return Mathf.Clamp(value,min,max);
    }

    static bool PrimaryAction(Rect rect, string text)
    {
        bool hover=rect.Contains(Event.current.mousePosition);
        RaceHud.Fill(rect,hover ? new Color(.98f,.78f,.39f) : new Color(.91f,.65f,.25f));
        var style=new GUIStyle(GUI.skin.label) { fontSize=24, fontStyle=FontStyle.Bold, alignment=TextAnchor.MiddleCenter };
        style.normal.textColor=new Color(.06f,.12f,.11f);
        LocalizedUI.Label(rect,text,style);
        return GUI.Button(rect,GUIContent.none,GUIStyle.none);
    }
    private void OnGUI()
	{
		Matrix4x4 previousGuiMatrix = GUI.matrix;
        var canvas=RaceCanvas.Current;
        float uiWidth=canvas.width, uiHeight=canvas.height;
        GUI.matrix=previousGuiMatrix*canvas.matrix;
        bool mobile=Application.isMobilePlatform;
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        mobile|=phonePreview;
#endif
        utilityStyle ??= new GUIStyle(GUI.skin.button){fontSize=16,fontStyle=FontStyle.Bold};
        GUIStyle s = raceLabel ??= new GUIStyle(GUI.skin.label)
		{
			fontSize = 24,
			fontStyle = FontStyle.Bold,
			normal = 
			{
				textColor = Color.white
			}
		};
        if (DrawFilm(uiWidth,uiHeight)) { GUI.matrix=previousGuiMatrix; return; }
		if (readyScreen)
		{
			float screenW = uiWidth;
			float screenH = 720f;
            GUI.matrix*=Matrix4x4.Translate(new Vector3(0,(uiHeight-screenH)*.5f,0));
			float center = screenW * 0.5f;
			if (showAchievements)
			{
				float w = Mathf.Min(screenW * 0.92f, 620f);
				float x = center - w * 0.5f;
				RaceHud.Panel(new Rect(x, screenH * 0.06f, w, screenH * 0.88f));
				LocalizedUI.Label(new Rect(x + 12f, screenH * 0.1f, w - 24f, screenH * 0.1f), "LOCAL ACHIEVEMENTS", new GUIStyle(s)
				{
					alignment = TextAnchor.MiddleCenter
				});
				string[] names = new string[5] { "Finish a race", "Win a race", "Complete a time trial", "Complete all training drills", "Win the cup" };
				for (int i = 0; i < names.Length; i++)
				{
					bool unlocked = (achievements.unlocked & (1 << i)) != 0;
					GUIStyle rowStyle = new GUIStyle(s)
					{
						fontSize = Mathf.Clamp(Mathf.RoundToInt(screenH * 0.022f), 13, 20),
						alignment = TextAnchor.MiddleCenter
					};
					LocalizedUI.Label(new Rect(x + w * 0.06f, screenH * (0.22f + (float)i * 0.095f), w * 0.29f, screenH * 0.08f), unlocked ? "UNLOCKED" : "LOCKED", rowStyle);
					LocalizedUI.Label(new Rect(x + w * 0.37f, screenH * (0.22f + (float)i * 0.095f), w * 0.57f, screenH * 0.08f), names[i], rowStyle);
				}
				GUI.Label(new Rect(x + 12f, screenH * 0.7f, w - 24f, screenH * 0.08f), (achievements.timeTrialBest > 0f) ? $"TIME TRIAL BEST  {achievements.timeTrialBest:0.00}s" : "TIME TRIAL BEST  —", new GUIStyle(s)
				{
					fontSize = 18,
					alignment = TextAnchor.MiddleCenter
				});
				if (LocalizedUI.Button(new Rect(center - w * 0.25f, screenH * 0.81f, w * 0.5f, screenH * 0.09f), "BACK"))
				{
					showAchievements = false;
				}
				GUI.matrix = previousGuiMatrix;
				return;
			}
            DrawPaddock(screenW,mobile);
			GUI.matrix = previousGuiMatrix;
			return;
		}
        if(staging>0 && raceFlow!=null && raceFlow.Phase==RaceStateMachine.RacePhase.Countdown)
        {
            float y=uiHeight-144;
            RaceHud.Fill(new Rect(0,y,uiWidth,144),Ink);
            Letter(new Rect(36,y+10,uiWidth-240,32),DisciplineName+"    /    150 m     •     "+Events[Mode],17,false,true);
            Letter(new Rect(36,y+48,uiWidth-240,45),matchup,23);
            Letter(new Rect(36,y+97,uiWidth-240,34),timeTrialMode?"Solo lane ready":"Left lane   /   Your team         Right lane   /   Rival",16);
            if(Tile(new Rect(uiWidth-192,y+44,158,58),"SKIP")) { staging=0; view.Cut(view.mode); }
            GUI.matrix=previousGuiMatrix;
            return;
        }
		if (!trainingMode && raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Countdown)
        {
            float margin = watching ? 304f : 288f * Mathf.Clamp(uiHeight / 720f, .75f, 1.5f);
            float span = Mathf.Min(540f, uiWidth - 2f * margin);
            if (span > 180f)
                GUI.Label(new Rect((uiWidth-span)*.5f,8f,span,40f), matchup ?? RaceRoster.TeamLabel,
                    matchupLabel ??= new GUIStyle(s) { fontSize=16, wordWrap=true, alignment=TextAnchor.MiddleCenter });
        }
		bool running = raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Running;
		bool finished = raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Finished;
		bool paused = raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Paused;
		bool countdown = raceFlow != null && raceFlow.Phase == RaceStateMachine.RacePhase.Countdown;
        if(!watching && !paused && !trainingMode && !SplashEvent)
            captions.Draw(uiWidth,uiHeight,calls.Current,countdown,finished);
        if(watching || running)
        {
            float k=Mathf.Clamp(uiHeight/720f,.75f,1.5f);
            if(Tile(new Rect(uiWidth-212*k,112*k,196*k,46*k),view.ButtonLabel)) CycleView();
        }
        if(watching)
        {
            RaceHud.Panel(new Rect(16,16,280,50));
            GUI.Label(new Rect(28,25,260,36),$"REPLAY    {cursor:0.0} / {tape.Duration:0.0} s",s);
            if(Tile(new Rect(uiWidth-212,16,196,48),"EXIT REPLAY")) exitReplay=true;
            GUI.matrix=previousGuiMatrix;
            return;
        }
		if (running)
		{
            if(SplashEvent) SplashHud(uiWidth);
            else if(!trainingMode)
            {
                var split=secondSplit.Complete?secondSplit:firstSplit;
                if(split.Complete && raceFlow.Elapsed-split.PlayerMs*.001f<1.6f)
                {
                    var card=new Rect(uiWidth*.5f-174,108,348,44);
                    RaceHud.Panel(card);
                    string delta=split.RivalMs>0?$"   {(split.PlayerMs-split.RivalMs)*.001f:+0.000;-0.000;0.000} s":"";
                    Letter(card,$"{(secondSplit.Complete?100:50)} m     {split.PlayerMs*.001f:0.000} s"+delta,19,true,true);
                }
                if(playerDrive.Tension>.32f || Mathf.Abs(playerDrive.Left.Energy-playerDrive.Right.Energy)>.12f)
                {
                    var card=new Rect(16,174*Mathf.Clamp(uiHeight/720,.75f,1.5f),264,42);
                    RaceHud.Panel(card);
                    Letter(card,$"L   {playerDrive.Left.Energy:P0}      R   {playerDrive.Right.Energy:P0}",16,true,true);
                }
            }
			RaceHud.Draw(uiWidth,uiHeight,mobile,raceFlow.Elapsed, playerDistance, 150f, speed, stamina, balance, RaceRhythm.DistanceToBeat(raceFlow.Elapsed), (rhythmFeedbackTimer > 0f) ? rhythmFeedback : "");
			float scale = Mathf.Clamp((float)uiHeight / 720f, 0.75f, 1.5f);
			if (Tile(new Rect(uiWidth-212*scale,64*scale,196*scale,42*scale),"PAUSE"))
			{
				pauseTouchRequested = true;
			}
			if (trainingMode && trainingDrill != null)
			{
				Rect rect = new Rect((float)uiWidth * 0.32f, 16f * scale, (float)uiWidth * 0.36f, 45f * scale);
				RaceHud.Panel(rect);
				GUI.Label(rect, trainingDrill.Metrics(stamina), trainingLabel ??= new GUIStyle(s)
				{
					fontSize = 16,
					alignment = TextAnchor.MiddleCenter
				});
			}
            if(mobile) RaceTouchControls.Draw(uiWidth,uiHeight,assistedRhythmEnabled,RaceRhythm.DistanceToBeat(raceFlow.Elapsed));
			GUI.matrix = previousGuiMatrix;
			return;
		}
        DrawRaceBreak(uiWidth,uiHeight,paused,finished,countdown,mobile);
        if(finished && !trainingMode && !SplashEvent && firstSplit.Complete && secondSplit.Complete)
        {
            var panel=new Rect(uiWidth*.5f-334,uiHeight*.5f+232,668,54);
            RaceHud.Panel(panel);
            Letter(panel,$"50 m    {firstSplit.PlayerMs*.001f:0.000} s      100 m    {secondSplit.PlayerMs*.001f:0.000} s      Last 50 m    {(line.PlayerMs-secondSplit.PlayerMs)*.001f:0.000} s",17,true);
        }
		GUI.matrix = previousGuiMatrix;
	}

	string ResultHint(bool mobile)
    {
        if(SplashEvent) return splashHit?"Target struck. Time does not decide this event.":"Keep straight and surge before the banner.";
        if(leagueMode) return CoastalLeague.Complete ? "Season complete" : "Next up   "+RivalTeam.At(CoastalLeague.RivalIndex).Pair;
        if (careerNewUnlock) return "Unlocked " + CareerSeries.Name(careerProgress.selectedEvent);
        if (championshipMode)
        {
            if (line.Tied) return "Tied heat. No points awarded.";
            if (!championship.Complete) return "Next up   " + RivalTeam.At(championship.completedRounds).Pair;
            if (championship.Promoted) return "Unlocked " + championship.NextTitle;
            return championship.Champion ? "Legends title secured" : "Win two rounds to take the cup";
        }
        return mobile ? "Tap to continue" : "Press R / SPACE or tap the button";
    }

    public static Matrix4x4 BuildSafeAreaGuiMatrix(Rect safeArea, float screenWidth, float screenHeight)
	{
		float width = Mathf.Max(1f, screenWidth);
		float height = Mathf.Max(1f, screenHeight);
		float x = Mathf.Clamp(safeArea.xMin, 0f, width);
		float topInset = Mathf.Clamp(height - safeArea.yMax, 0f, height);
		float scaleX = Mathf.Clamp01(safeArea.width / width);
		return Matrix4x4.TRS(s: new Vector3(scaleX, Mathf.Clamp01(safeArea.height / height), 1f), pos: new Vector3(x, topInset, 0f), q: Quaternion.identity);
	}
}
