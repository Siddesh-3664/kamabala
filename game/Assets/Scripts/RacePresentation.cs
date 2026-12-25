using UnityEngine;

public sealed partial class PrototypeRace
{
    bool leagueMode, studio, finishReplay;
    float openingStart=-1;
    bool opening=true;
    static readonly Color Gold=new(.98f,.76f,.37f);
    static readonly Color Ink=new(.025f,.085f,.085f,.96f);
    const float FirstCut=2.65f, SecondCut=5.15f, FilmDuration=8.4f;
    static readonly Color Jade=new(.28f,.84f,.69f);
    static GUIStyle titleStyle;
    float revealStart;
    int lastPage=-1;
    static readonly string[] Events={"QUICK","TIME TRIAL","CAREER","TRAINING","CUP","LEAGUE"};
    int Mode => leagueMode?5:championshipMode?4:trainingMode?3:careerMode?2:timeTrialMode&&!SplashEvent?1:0;

    Vector3 PreviewAim()=>studio ? TeamStudio.Focus==0 ? new Vector3(0,1,-1.72f)
        : new Vector3(TeamStudio.Focus==1?-.6f:.6f,1,.45f) : new Vector3(0,1,-.3f);
    Vector3 PreviewAngle()=>studio ? TeamStudio.Focus==0 ? new Vector3(-2,.25f,-1.9f)
        : new Vector3(TeamStudio.Focus==1?-2:2,.35f,2.35f) : new Vector3(-3.4f,.52f,3.55f);

    bool OpeningShot()
    {
        if(IsPlaytest && !SweepOpening) opening=false;
        if(!opening) return false;
        if(!UnityEngine.Rendering.SplashScreen.isFinished) return true;
        if(openingStart<0) openingStart=Time.unscaledTime;
        float t=Time.unscaledTime-openingStart;
        if(t>=FilmDuration || Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.Space))
        { opening=false; lastPage=-1; return false; }
        var p=playerPair.position;
        var lens=raceCamera.transform;
        if(t<FirstCut)
        {
            // Descend over the lane divider with the entire start line in frame.
            float f=t/FirstCut;
            float middle=timeTrialMode?0:2.1f;
            lens.position=p+Vector3.Lerp(new Vector3(middle+1,9,25),new Vector3(middle,3.6f,10),f);
            lens.LookAt(p+new Vector3(middle,1,0));
            raceCamera.fieldOfView=47-5*f;
        }
        else if(t<SecondCut)
        {
            // Lateral track along the runner, clear of the pair and the yoke.
            float f=(t-FirstCut)/(SecondCut-FirstCut);
            lens.position=p+new Vector3(-3.35f,1.08f+.35f*f,-2.9f+2*f);
            lens.LookAt(p+new Vector3(0,1.08f,-1.65f+.6f*f));
            raceCamera.fieldOfView=33;
        }
        else
        {
            float f=Mathf.SmoothStep(0,1,(t-SecondCut)/(FilmDuration-SecondCut));
            lens.position=p+Vector3.Lerp(new Vector3(-.4f,.85f,3.2f),new Vector3(-3.35f,1.6f,4.3f),f);
            lens.LookAt(p+new Vector3(0,1.08f,.8f-f));
            raceCamera.fieldOfView=37+5*f;
        }
        return true;
    }

    bool DrawFilm(float w,float h)
    {
        if(!(opening && readyScreen && (!IsPlaytest || SweepOpening)) && !finishReplay) return false;
        float t=openingStart<0 ? 0 : Mathf.Max(0,Time.unscaledTime-openingStart);
        RaceHud.Fill(new Rect(0,0,w,54),Color.black);
        RaceHud.Fill(new Rect(0,h-104,w,104),Color.black);
        string heading=finishReplay?"REPLAY    /    "+DisciplineName:t<FirstCut?"COASTAL KARNATAKA":t<SecondCut?"RUNNER    /    "+TeamStudio.Runner:DisciplineName+"    /    150 m";
        string subject=finishReplay?(SplashEvent?status:$"{status}    {line.PlayerMs/1000f:0.000} s"):t<FirstCut?(nightLightingEnabled?"Night meeting":"Race day"):t<SecondCut?TeamStudio.Pair:"KAMBALA LEGENDS";
        Letter(new Rect(40,h-100,w-260,34),heading,16,false,true);
        Letter(new Rect(40,h-69,w-240,56),subject,32);
        float fraction=finishReplay?1-Mathf.Clamp01((tape.Duration-cursor)/Mathf.Min(tape.Duration,2.6f)):Mathf.Clamp01(t/FilmDuration);
        RaceHud.Fill(new Rect(0,h-106,w*fraction,3),Gold);
        float fade=finishReplay?0:
            Mathf.Max(Mathf.Max(1-t*2,1-Mathf.Abs(t-FirstCut)*6),Mathf.Max(1-Mathf.Abs(t-SecondCut)*6,1-(FilmDuration-t)*3));
        if(fade>0) RaceHud.Fill(new Rect(0,0,w,h),new Color(0,0,0,Mathf.Clamp01(fade)));
        if(Tile(new Rect(w-180,h-79,144,56),"SKIP"))
        {
            if(finishReplay) exitReplay=true;
            else { opening=false; lastPage=-1; }
        }
        return true;
    }

    static void Letter(Rect r,string text,int size,bool center=false,bool gold=false)
    {
        if(Event.current.type!=EventType.Repaint) return;
        var style=titleStyle ??= new GUIStyle(GUI.skin.label){wordWrap=true,clipping=TextClipping.Clip,richText=false};
        style.fontSize=size;
        style.fontStyle=size>=20 || gold ? FontStyle.Bold : FontStyle.Normal;
        style.alignment=center?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft;
        style.normal.textColor=gold?Gold:new Color(.96f,.96f,.9f);
        LocalizedUI.Label(r,text,style);
    }
    static bool Tile(Rect r,string text,bool active=false)
    {
        bool hover=r.Contains(Event.current.mousePosition);
        RaceHud.Round(r,active?new Color(.078f,.30f,.265f):hover?new Color(.14f,.31f,.29f):new Color(.075f,.17f,.17f),9);
        if(active) RaceHud.Round(new Rect(r.x+18,r.yMax-4,r.width-36,3),Gold,1.5f);
        Letter(r,text,17,true,active);
        return GUI.Button(r,GUIContent.none,GUIStyle.none);
    }

    static bool Confirm(Rect r,string text)
    {
        bool hover=r.Contains(Event.current.mousePosition);
        RaceHud.Round(new Rect(r.x,r.y+3,r.width,r.height),new Color(.38f,.23f,.06f),13);
        RaceHud.Round(r,hover?new Color(1,.85f,.55f):Gold,13);
        var old=GUI.color;
        GUI.color=new Color(.06f,.12f,.12f);
        Letter(r,text,23,true);
        GUI.color=old;
        return GUI.Button(r,GUIContent.none,GUIStyle.none);
    }

    void SelectEvent(int i)
    {
        if(discipline!=0) SetDiscipline(0);
        leagueMode=i==5;
        championshipMode=i==4;
        trainingMode=i==3;
        careerMode=i==2;
        timeTrialMode=i==1 || trainingMode;
        rivalPair.gameObject.SetActive(!timeTrialMode);
        PlayerPrefs.SetInt("KambalaLegends.RaceMode",i);
        PlayerPrefs.Save();
    }

    void DrawPaddock(float w,bool mobile)
    {
        int page=studio?6:showSettings?7:showHowToPlay?8:Mode;
        if(lastPage!=page){ lastPage=page; revealStart=Time.unscaledTime; }
        float reveal=Mathf.SmoothStep(0,1,(Time.unscaledTime-revealStart)/.25f);
        RaceHud.Round(new Rect(22,20,676,692),new Color(0,0,0,.32f),18);
        RaceHud.Round(new Rect(20,14,676,692),Ink,18);
        RaceHud.Round(new Rect(48,80,620*reveal,2),Gold,1);
        Letter(new Rect(48,25,398,51),"KAMBALA LEGENDS",32);
        Letter(new Rect(430,29,238,44),(nightLightingEnabled?"NIGHT   /   ":"DAY   /   ")+DisciplineName,15,true,true);
        if(Tile(new Rect(48,92,148,54),leagueMode && !studio && !showSettings && !showHowToPlay?"ALL RACES":"RACE",!studio&&!showSettings&&!showHowToPlay))
            { if(leagueMode && !studio && !showSettings && !showHowToPlay) SelectEvent(0); studio=showSettings=showHowToPlay=false; }
        if(Tile(new Rect(205,92,148,54),"MY TEAM",studio))
        { studio=true; showSettings=showHowToPlay=false; }
        if(Tile(new Rect(362,92,148,54),"HOW TO PLAY",showHowToPlay))
        { showHowToPlay=true; studio=showSettings=false; }
        if(Tile(new Rect(519,92,149,54),"SETTINGS",showSettings))
        { showSettings=true; studio=showHowToPlay=false; }
        if(studio)
        {
            TeamStudio.Draw(new Rect(48,156,620,540),playerPair);
            RaceHud.Panel(new Rect(720,580,w-742,112));
            string focused=TeamStudio.Focus==0 ? RaceRoster.Jockeys[RaceRoster.Jockey].trait :
                RaceRoster.Buffaloes[TeamStudio.Focus==1?RaceRoster.Left:RaceRoster.Right].trait;
            Letter(new Rect(739,588,w-780,51),TeamStudio.Focus==0?TeamStudio.Runner:TeamStudio.Pair,22);
            Letter(new Rect(739,640,w-780,36),focused,17,false,true);
            return;
        }
        if(showSettings){ Options(); return; }
        if(showHowToPlay)
        {
            Letter(new Rect(48,180,620,60),DisciplineName+"   /   150 m",30);
            if(SplashEvent)
                Letter(new Rect(48,248,620,290),"Keep the board level with the balance controls. Save stamina for the approach to the banner.\n\nSurge before 100 m and keep the spray centred at 2.12 m or higher. The time is only a reference.",21);
            else Letter(new Rect(48,248,620,290),mobile?
                "01    Tap LAUNCH as the countdown ends.\n\n02    Hold SURGE to gain speed. Ease off to recover.\n\n03    Tap on the beat and steer towards the centre.\n\n04    Cross first to win. League draws earn a point.":
                "01    Press SPACE as the countdown ends.\n\n02    Hold SPACE to surge. Ease off to recover.\n\n03    Tap J on the beat. Use A and D to balance.\n\n04    C changes camera. ESC pauses the race.",21);
            if(Confirm(new Rect(48,599,620,70),"PRACTISE")){ SelectEvent(3); showHowToPlay=false; }
            return;
        }
        if(!leagueMode) for(int i=0;i<6;i++)
            if(Tile(new Rect(48+i%3*209,164+i/3*59,202,52),Events[i],Mode==i)) SelectEvent(i);
        if(!timeTrialMode) ShowRival(UpcomingRival);
        if(leagueMode)
        {
            CoastalLeague.Draw(new Rect(48,156,620,440));
        }
        else EventDetails();
        string action=leagueMode?(CoastalLeague.Complete?"NEW SEASON":"RACE NEXT HEAT"):championshipMode?(championship.Complete?"NEXT CUP":"RACE ROUND "+(championship.completedRounds+1)):trainingMode?"START DRILL":timeTrialMode?"START TIME TRIAL":"START RACE";
        if(Confirm(new Rect(48,602,620,74),SplashEvent?"START SPLASH TRIAL":action))
        {
            if(leagueMode && CoastalLeague.Complete){CoastalLeague.NewSeason(); return;}
            if(championshipMode && championship.Complete){championship=championship.NextCup(); championship.Save();}
            startRaceRequested=true;
        }
        float right=w-742;
        RaceHud.Panel(new Rect(720,502,right,194));
        Letter(new Rect(740,510,right-40,46),TeamStudio.Pair,21);
        Letter(new Rect(740,558,right-40,32),"Runner     "+TeamStudio.Runner,18);
        buffaloCare.Recover(BuffaloCare.Now);
        float ready=Mathf.Clamp01(1-buffaloCare.fatigue);
        Letter(new Rect(740,593,155,32),$"Recovery   {ready:P0}",16,false,true);
        RaceHud.Round(new Rect(898,606,right-198,7),new Color(.13f,.24f,.24f),4);
        RaceHud.Round(new Rect(898,606,(right-198)*ready*reveal,7),ready<.35f?Gold:Jade,4);
        if(Tile(new Rect(730,640,right*.45f,48),"REST")){buffaloCare.RestInStable(BuffaloCare.Now);buffaloCare.Save();}
        if(Tile(new Rect(730+right*.46f,640,right*.54f-20,48),"ACHIEVEMENTS")) showAchievements=true;
    }

    void EventDetails()
    {
        if(Mode==0)
        {
            for(int i=0;i<4;i++)
                if(Tile(new Rect(48+i*157,287,150,56),Disciplines[i],discipline==i) && discipline!=i) SetDiscipline(i);
            if(SplashEvent)
            {
                Letter(new Rect(48,358,620,55),"Solo target practice    /    2.12 m",24,false,true);
                Letter(new Rect(48,418,620,92),"Keep the plank centred. Surge before the 100 m banner so the spray strikes its marked centre.",19);
                Letter(new Rect(48,522,620,54),"Target hits   "+PlayerPrefs.GetInt(HitsKey,0)+"    /    Attempts   "+PlayerPrefs.GetInt(TrialsKey,0),18,false,true);
                return;
            }
        }
        else Letter(new Rect(48,296,620,48),championshipMode?championship.Title:trainingMode?"Practice   /   12 seconds":"Hagga   /   150 m",28);
        if(careerMode || trainingMode)
        {
            for(int i=0;i<3;i++)
            {
                bool open=trainingMode || careerProgress.IsUnlocked(i);
                if(Tile(new Rect(48+i*209,360,202,60),trainingMode?TrainingDrill.Name(i):open?CareerSeries.Name(i):"LOCKED",
                    i==(trainingMode?selectedDrill:careerProgress.selectedEvent)) && open)
                {
                    if(trainingMode) selectedDrill=i;
                    else if(careerProgress.Select(i)) CareerProgressStore.Save(careerProgress);
                }
            }
        }
        else if(championshipMode)
            Letter(new Rect(48,352,620,66),$"You  {championship.playerPoints}    /    Field  {championship.rivalPoints}     •     "+(championship.Complete ? championship.Champion?"Champion":"Cup complete":"Win two of three heats"),19,false,true);
        else if(!timeTrialMode)
        {
            for(int i=0;i<3;i++)
            {
                if(!Tile(new Rect(48+i*209,354,202,62),RivalTeam.At(i).Pair,quickRival==i)) continue;
                quickRival=i;
                PlayerPrefs.SetInt(QuickRivalKey,i);
                PlayerPrefs.Save();
            }
        }
        else Letter(new Rect(48,354,620,62),"TIME TRIAL     /     SOLO",17,false,true);
        var foe=RivalTeam.At(UpcomingRival);
        RaceHud.Round(new Rect(48,428,620,90),new Color(.06f,.14f,.14f),10);
        Letter(new Rect(62,432,592,82),trainingMode?TrainingDrill.Instruction(selectedDrill):timeTrialMode?"Beat your personal best over 150 m":"Against   "+foe.Pair+"   /   "+foe.Jockey+"\n"+foe.Strategy,19);
        Letter(new Rect(48,526,620,52),$"{raceRecords.racesFinished} races     {raceRecords.wins} wins     "+(raceRecords.hasPersonalBest?$"Best  {raceRecords.personalBestSeconds:0.000} s":"No time recorded"),18,false,true);
    }

    void DrawRaceBreak(float w,float h,bool paused,bool finished,bool countdown,bool mobile)
    {
        float x=w*.5f-310,y=h*.5f-204;
        if(countdown)
        {
            if(Tile(new Rect(w-194,64,166,54),"PAUSE")) pauseTouchRequested=true;
            bool go=raceFlow.CountdownRemaining<=RaceLaunchTiming.WindowSeconds;
            string cue=launchTiming.Result==RaceLaunchTiming.Rating.Early?"EARLY":
                launchTiming.Result==RaceLaunchTiming.Rating.OnTime?"READY":go?"SET":Mathf.CeilToInt(raceFlow.CountdownRemaining).ToString();
            RaceHud.Round(new Rect(x+190,104,240,91),Ink,12);
            Letter(new Rect(x+190,104,240,88),cue,46,true,go);
            float remaining=Mathf.Clamp01(raceFlow.CountdownRemaining/3f);
            RaceHud.Round(new Rect(x+204,183,212*remaining,6),go?Jade:Gold,3);
            Rect launch=new Rect(x+142,h-132,336,78);
            if(Confirm(launch,go?"LAUNCH NOW":"LAUNCH") && !Application.isMobilePlatform) launchTouchPressed=true;
            Letter(new Rect(x,h-52,620,42),mobile?"Tap LAUNCH at SET. Gates open on green.":"Press SPACE at SET. Gates open on green.",18,true);
            return;
        }
        if(!paused && !finished) return;
        RaceHud.Fill(new Rect(0,0,w,h),new Color(0,0,0,.32f));
        RaceHud.Round(new Rect(x-24,y-12,668,436),Ink,16);
        RaceHud.Round(new Rect(x,y-12,620,4),Gold,2);
        Letter(new Rect(x,y,620,40),Events[Mode]+"     /     "+(trainingMode?TrainingDrill.Name(selectedDrill):DisciplineName+"    150 m"),17,true,true);
        Letter(new Rect(x,y+42,620,58),paused?"PAUSED":status,32,true);
        if(paused)
        {
            Letter(new Rect(x,y+110,620,48),$"{playerDistance:0} m     /     {raceFlow.Elapsed:0.000} s",24,true);
            if(Confirm(new Rect(x,y+200,620,76),"RESUME")) pauseTouchRequested=true;
            if(Tile(new Rect(x,y+300,620,68),"QUIT TO MAIN MENU")) quitToMenuRequested=true;
            return;
        }
        if(SplashEvent) Letter(new Rect(x,y+102,620,48),$"Spray at target   {splashSample:0.00} m     /     Mark   {BoardTrial.Mark:0.00} m",21,true);
        else if(timeTrialMode || trainingMode)
        {
            string timing=trainingMode?trainingDrill.Metrics(stamina):$"Your time   {line.PlayerMs/1000f:0.000} s";
            Letter(new Rect(x,y+102,620,48),timing,22,true);
        }
        else
        {
            // Some heats stop at the player's crossing. Never extrapolate a missing time.
            string gap=line.RivalMs==0?"Unavailable":line.Tied?"Level":$"{Mathf.Abs(line.PlayerMs-line.RivalMs)/1000f:0.000} s";
            ResultColumn(x,y+94,"YOUR TIME",$"{line.PlayerMs/1000f:0.000} s",line.Won);
            ResultColumn(x+208,y+94,"RIVAL TIME",line.RivalMs>0?$"{line.RivalMs/1000f:0.000} s":"No split",!line.Won&&!line.Tied);
            ResultColumn(x+416,y+94,"MARGIN",gap,false);
        }
        string record=SplashEvent?"Kane Halage    /    Target practice":trainingMode?(trainingPassed?"Drill complete":"Try again after a rest"):
            leagueMode?CoastalLeague.Summary:championshipMode?$"{championship.Title}    {championship.playerPoints} - {championship.rivalPoints}":
            finishSetPersonalBest?"NEW PERSONAL BEST":$"Personal best   {raceRecords.personalBestSeconds:0.000} s";
        Letter(new Rect(x,y+151,620,42),record,20,true,true);
        Letter(new Rect(x,y+193,620,48),ResultHint(mobile),17,true);
        string next=leagueMode?"LEAGUE TABLE":trainingMode?"BACK TO TRAINING":championshipMode?
            (championship.Complete?"CUP RESULTS":line.Tied?"REPEAT HEAT":"NEXT ROUND"):careerNewUnlock?"NEXT EVENT":"RACE AGAIN";
        if(Confirm(new Rect(x,y+250,620,76),next)) restartTouchRequested=true;
        if(tape.Duration>0 && Tile(new Rect(x,y+342,302,60),"WATCH REPLAY")) replayRequested=true;
        if(Tile(new Rect(x+318,y+342,302,60),"MAIN MENU")) ReturnToMenu();
    }

    static void ResultColumn(float x,float y,string label,string result,bool winner)
    {
        RaceHud.Round(new Rect(x,y,204,58),winner?new Color(.07f,.27f,.22f):new Color(.06f,.15f,.15f),8);
        Letter(new Rect(x,y,204,25),label,14,true,winner);
        Letter(new Rect(x,y+23,204,33),result,20,true);
    }

    void Options()
    {
        float settingX=60,settingY=178;
        var s=raceLabel;
                bool assisted=MenuSwitch(new Rect(settingX,settingY,590,44),assistedRhythmEnabled,"Hold rhythm input for beat assistance");
                if (assisted != assistedRhythmEnabled)
				{
					assistedRhythmEnabled = assisted;
					PlayerPrefs.SetInt("KambalaLegends.AssistedRhythm", assisted ? 1 : 0);
					PlayerPrefs.Save();
				}
				bool nightLighting=MenuSwitch(new Rect(settingX,settingY+51,352,44),nightLightingEnabled,"Night event floodlights");
                if(LocalizedUI.Button(new Rect(settingX+362,settingY+51,228,44),RaceQuality.Name,utilityStyle))
                {
                    RaceQuality.Cycle();
				}
				if (nightLighting != nightLightingEnabled)
				{
					nightLightingEnabled = nightLighting;
					PlayerPrefs.SetInt("KambalaLegends.NightLighting", nightLighting ? 1 : 0);
					PlayerPrefs.Save();
					ApplyLightingMode(nightLighting);
				}
				var settingStyle=new GUIStyle(s){fontSize=17,alignment=TextAnchor.MiddleLeft};
                GUI.Label(new Rect(settingX+12,settingY+102,263,44),$"Balance sensitivity  {balanceSensitivity:0.00}",settingStyle);
                float adjusted=Adjustment(settingX+277,settingY+102,balanceSensitivity,.5f,1.5f);
                adjusted = Mathf.Clamp(Mathf.Round(adjusted * 100f) / 100f, 0.5f, 1.5f);
				if (!Mathf.Approximately(adjusted, balanceSensitivity))
				{
					balanceSensitivity = adjusted;
					PlayerPrefs.SetFloat("KambalaLegends.BalanceSensitivity", balanceSensitivity);
					PlayerPrefs.Save();
				}
				GUI.Label(new Rect(settingX+12,settingY+153,263,44),$"Sound  {PrototypeRaceAudio.Volume:P0}",settingStyle);
                float volume=Adjustment(settingX+277,settingY+153,PrototypeRaceAudio.Volume,0,1);
                if (Mathf.Abs(volume - PrototypeRaceAudio.Volume) > 0.005f)
				{
					PrototypeRaceAudio.Volume = volume;
				}
        if(Tile(new Rect(60,402,270,55),LocalizedUI.Kannada?"English":"Kannada"))
        { LocalizedUI.ToggleLanguage(); captions.Load(); }
        captions.Selector(new Rect(344,402,308,55),utilityStyle);
        if(Tile(new Rect(60,480,592,55),"REPLAY OPENING")){opening=true;openingStart=-1;}
        if(Tile(new Rect(60,556,592,55),RacePerformanceCapture.Active?"SAVE FPS CAPTURE":"START FPS CAPTURE"))
        { if(RacePerformanceCapture.Active) RacePerformanceCapture.Stop(); else RacePerformanceCapture.Start(); }
    }
}

