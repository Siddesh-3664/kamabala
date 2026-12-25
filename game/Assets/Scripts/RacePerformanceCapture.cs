using System;
using System.IO;
using UnityEngine;
using UnityEngine.Profiling;

/// <summary>Opt-in local capture of rendered gameplay frame intervals across races.</summary>
public static class RacePerformanceCapture
{
    const int Capacity = 120000;
    const double DurationLimit = 900;
    static float[] frames;
    static int count;
    static double seconds;
    static double nextMemorySample;
    static long peakAllocated;
    static string started, qualityAtStart;
    static int target;
    static int slowCount, framesOver100, gcStart, lastShotFrame;
    static SlowFrame worst;
    static readonly SlowFrame[] slow=new SlowFrame[64];
    [Serializable] public struct SlowFrame
    {
        public int sample, framesSinceScreenshot, gcCollections;
        public float intervalMs, raceSeconds, metres;
        public string camera;
    }
    public static bool IsSlow(float ms,int fps) => ms > 2000f / (fps>0 ? fps : 60);
    public static void MarkScreenshot() => lastShotFrame=Time.frameCount;
    public static bool Active => frames != null;
    public static string LastResult { get; private set; } = "";

    [Serializable]
    public sealed class Report
    {
        public string startedUtc, device, operatingSystem, graphicsDevice, unityVersion, quality;
        public int targetFps, frames, slowFrameCount, framesOver100Ms, gcCollections;
        public SlowFrame worstFrame;
        public SlowFrame[] firstSlowFrames;
        public bool qualityChanged;
        public double gameplaySeconds, averageFps;
        public float medianMs, p95Ms, p99Ms, worstMs;
        public long unityAllocatedBytesAtEnd, peakSampledUnityAllocatedBytes;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Initialize()
    {
        Application.quitting -= StopOnQuit;
        Application.quitting += StopOnQuit;
    }

    static void StopOnQuit() { if (Active) Stop(); }

    public static void Start()
    {
        if (Active) return;
        frames = new float[Capacity];
        count = slowCount = framesOver100 = 0;
        worst=default;
        lastShotFrame=-1;
        gcStart=GC.CollectionCount(0);
        seconds = 0;
        nextMemorySample = 0;
        peakAllocated = 0;
        started = DateTime.UtcNow.ToString("o");
        target = Application.targetFrameRate;
        qualityAtStart = RaceQuality.Name;
        LastResult = "";
    }

    public static void Sample(float frameSeconds, float elapsed=0, float distance=0, string view="")
    {
        if (!Active || float.IsNaN(frameSeconds) || float.IsInfinity(frameSeconds) || frameSeconds <= 0f) return;
        float ms=frameSeconds*1000f;
        frames[count++] = ms;
        bool delayed=IsSlow(ms,target);
        if(ms>100) framesOver100++;
        if(delayed || ms>worst.intervalMs)
        {
            var record=new SlowFrame { sample=count, intervalMs=ms, raceSeconds=elapsed, metres=distance,
                camera=view, framesSinceScreenshot=lastShotFrame<0?-1:Time.frameCount-lastShotFrame,
                gcCollections=GC.CollectionCount(0)-gcStart };
            if(delayed && slowCount++<slow.Length) slow[slowCount-1]=record;
            if(ms>worst.intervalMs) worst=record;
        }
        seconds += frameSeconds;
        if (seconds >= nextMemorySample)
        {
            peakAllocated = Math.Max(peakAllocated, Profiler.GetTotalAllocatedMemoryLong());
            nextMemorySample = seconds + 1;
        }
        if (seconds >= DurationLimit || count >= Capacity) Stop();
    }

    public static float Percentile(float[] sorted, int length, float fraction)
    {
        if (sorted == null || length < 1 || length > sorted.Length) return 0f;
        int index = Mathf.Clamp(Mathf.CeilToInt(Mathf.Clamp01(fraction) * length) - 1, 0, length - 1);
        return sorted[index];
    }

    public static void Stop()
    {
        if (!Active) return;
        var samples = frames;
        frames = null;
        if (count == 0) { LastResult = "No gameplay frames captured"; return; }
        Array.Sort(samples, 0, count);
        long endMemory = Profiler.GetTotalAllocatedMemoryLong();
        var details=new SlowFrame[Math.Min(slowCount,slow.Length)];
        Array.Copy(slow,details,details.Length);
        var report = new Report {
            slowFrameCount=slowCount, framesOver100Ms=framesOver100, worstFrame=worst,
            firstSlowFrames=details, gcCollections=GC.CollectionCount(0)-gcStart,
            startedUtc = started, device = SystemInfo.deviceModel, operatingSystem = SystemInfo.operatingSystem,
            graphicsDevice = SystemInfo.graphicsDeviceName, unityVersion = Application.unityVersion,
            quality = qualityAtStart, qualityChanged = qualityAtStart != RaceQuality.Name, targetFps = target, frames = count, gameplaySeconds = seconds,
            averageFps = count / seconds, medianMs = Percentile(samples, count, .5f),
            p95Ms = Percentile(samples, count, .95f), p99Ms = Percentile(samples, count, .99f),
            worstMs = samples[count - 1], unityAllocatedBytesAtEnd = endMemory,
            peakSampledUnityAllocatedBytes = Math.Max(peakAllocated, endMemory)
        };
        try
        {
            string directory = Path.Combine(Application.persistentDataPath, "Performance");
            Directory.CreateDirectory(directory);
            string path = Path.Combine(directory, "race-" + DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fff") + ".json");
            File.WriteAllText(path, JsonUtility.ToJson(report, true));
            LastResult = path;
            Debug.Log("Race performance report: " + path);
        }
        catch (Exception e)
        {
            LastResult = "Could not save performance report";
            Debug.LogWarning(LastResult + ": " + e.Message);
        }
    }
}
