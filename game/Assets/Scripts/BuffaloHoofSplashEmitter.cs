using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Pooled droplets, surface churn and spray triggered by hoof plants.</summary>
public sealed class BuffaloHoofSplashEmitter : MonoBehaviour
{
    const int DropletsPerImpact = 16;
    const float PerHoofCooldown = .045f;
    const float RippleDuration = .43f;
    static Mesh sharedDropletMesh;
    static Mesh sharedRippleMesh;

    Animator animator;
    PrototypePairMotion pairMotion;
    static Material wakeMaterial;
    ParticleSystem wake;
    PrototypeRaceAudio raceAudio;
    ParticleSystem spray;
    bool initialized;
    readonly Transform[] hooves = new Transform[4];
    readonly float[] lastImpact = { -10f, -10f, -10f, -10f };
    readonly Transform[] rippleObjects = new Transform[4];
    readonly Renderer[] rippleRenderers = new Renderer[4];
    readonly MaterialPropertyBlock[] ripplePropertyBlocks = new MaterialPropertyBlock[4];
    readonly float[] rippleStartTimes = { -10f, -10f, -10f, -10f };
    readonly bool[] rippleActive = new bool[4];
    readonly Vector3[] strike = new Vector3[4];
    readonly float[] strength = new float[4];
    int impacts;

    static readonly string[] HoofNames =
    {
        "hind_L_hoof", "hind_R_hoof", "front_L_hoof", "front_R_hoof"
    };

    public static int AttachToPair(Transform pair)
    {
        if (!pair) return 0;
        int attached = 0;
        foreach (Animator candidate in pair.GetComponentsInChildren<Animator>(true))
            if (AttachToAnimator(candidate)) attached++;
        return attached;
    }

    public static bool AttachToAnimator(Animator candidate)
    {
        if (!candidate) return false;
        Transform[] hierarchy = candidate.GetComponentsInChildren<Transform>(true);
        foreach (string name in HoofNames)
        {
            bool found = false;
            foreach (Transform child in hierarchy)
                if (child.name == name) { found = true; break; }
            if (!found) return false;
        }
        if (!candidate.GetComponent<BuffaloHoofSplashEmitter>())
            candidate.gameObject.AddComponent<BuffaloHoofSplashEmitter>();
        return true;
    }

    void Awake()
    {
        Initialize();
    }

    public void InitializeForReview() => Initialize();

    public int CurrentParticleCount => spray ? spray.particleCount : 0;
    public int ActiveRippleCount
    {
        get { int count = 0; foreach (bool active in rippleActive) if (active) count++; return count; }
    }

    void Initialize()
    {
        if (initialized) return;
        initialized = true;
        pairMotion=GetComponentInParent<PrototypePairMotion>();
        animator = GetComponent<Animator>();
        if (!animator) animator = GetComponentInChildren<Animator>(true);
        if (!animator) { enabled = false; return; }

        Transform[] hierarchy = GetComponentsInChildren<Transform>(true);
        for (int i = 0; i < HoofNames.Length; i++)
            foreach (Transform candidate in hierarchy)
                if (candidate.name == HoofNames[i]) { hooves[i] = candidate; break; }

        int found = 0;
        foreach (Transform hoof in hooves) if (hoof) found++;
        if (found != HoofNames.Length)
        {
            Debug.LogWarning($"BUFFALO_SPLASH_DISABLED; rig={name}; foundHooves={found}/4; animation-event VFX requires the authored quadruped hoof bones.");
            enabled = false;
            return;
        }

        Material material = Resources.Load<Material>("PrototypeMaterials/WaterDroplet");
        Material rippleMaterial = Resources.Load<Material>("PrototypeMaterials/WaterRipple");
        if (!material || !rippleMaterial)
        {
            Debug.LogWarning("BUFFALO_SPLASH_DISABLED; WaterDroplet or WaterRipple material missing.");
            enabled = false;
            return;
        }

        CreateWake();
        if (!sharedDropletMesh) sharedDropletMesh = CreateDropletMesh();
        if (!sharedRippleMesh) sharedRippleMesh = CreateRippleMesh();
        for (int i = 0; i < rippleObjects.Length; i++)
        {
            var ring = new GameObject("Pooled water ripple " + HoofNames[i]);
            ring.transform.SetParent(transform, false);
            ringObjectsSetup(ring, i, rippleMaterial);
        }
        var child = new GameObject("Pooled hoof splash droplets");
        child.transform.SetParent(transform, false);
        spray = child.AddComponent<ParticleSystem>();
        // A newly added system can start immediately in play mode; stop it
        // before changing duration, which Unity forbids while it is playing.
        spray.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var main = spray.main;
        main.duration = 1f;
        main.loop = false;
        main.playOnAwake = false;
        main.startLifetime = new ParticleSystem.MinMaxCurve(.24f, .40f);
        main.startSpeed = 0f;
        main.startSize = new ParticleSystem.MinMaxCurve(.01f, .022f);
        main.startColor = new Color(.80f, .72f, .62f, .66f);
        main.gravityModifier = 1.3f;
        main.maxParticles = 112;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.scalingMode = ParticleSystemScalingMode.Hierarchy;
        main.useUnscaledTime = false;

        var emission = spray.emission;
        emission.enabled = false;
        var shape = spray.shape;
        shape.enabled = false;
        var renderer = spray.GetComponent<ParticleSystemRenderer>();
        renderer.renderMode = ParticleSystemRenderMode.Mesh;
        renderer.mesh = sharedDropletMesh;
        renderer.sharedMaterial = material;
        renderer.shadowCastingMode = ShadowCastingMode.Off;
        renderer.receiveShadows = false;
        renderer.enableGPUInstancing = true;
        spray.Play();
        if (Application.isPlaying)
        {
            raceAudio = GetComponent<PrototypeRaceAudio>();
            if (!raceAudio) raceAudio = gameObject.AddComponent<PrototypeRaceAudio>();
            raceAudio.InitializeHooves();
        }
        Debug.Log($"BUFFALO_SPLASH_POOL_READY; rig={name}; pooledParticleCapacity={main.maxParticles}; dropletMeshTriangles={sharedDropletMesh.triangles.Length / 3}; ripplePool=4");
    }

    void ringObjectsSetup(GameObject ring, int index, Material material)
    {
        rippleObjects[index] = ring.transform;
        ring.AddComponent<MeshFilter>().sharedMesh = sharedRippleMesh;
        rippleRenderers[index] = ring.AddComponent<MeshRenderer>();
        rippleRenderers[index].sharedMaterial = material;
        rippleRenderers[index].shadowCastingMode = ShadowCastingMode.Off;
        rippleRenderers[index].receiveShadows = false;
        rippleRenderers[index].enabled = false;
        var block = ripplePropertyBlocks[index] = new MaterialPropertyBlock();
        rippleRenderers[index].GetPropertyBlock(block);
        block.SetColor("_Color", new Color(.46f, .50f, .49f, .46f));
        rippleRenderers[index].SetPropertyBlock(block);
    }

    void Update() => TickRipples(Time.time);

    public void AdvanceReviewEffects(float elapsed) => TickRipples(Time.time + elapsed);

    void TickRipples(float now)
    {
        for (int i = 0; i < rippleObjects.Length; i++)
        {
            if (!rippleActive[i] || !rippleObjects[i]) continue;
            float t = Mathf.Clamp01((now - rippleStartTimes[i]) / RippleDuration);
            if (t >= 1f)
            {
                rippleRenderers[i].enabled = false;
                rippleObjects[i].SetParent(transform, true);
                rippleActive[i] = false;
                continue;
            }
            var wave = new HoofWave(t,strength[i]);
            float radius = wave.Radius;
            rippleObjects[i].position = strike[i] - Vector3.forward*wave.Trail;
            rippleObjects[i].localScale = new Vector3(radius, .003f+wave.Height, radius*(1+.28f*strength[i]));
            var block = ripplePropertyBlocks[i];
            // This pool owns the block. Avoid reading it back for every active crest.
            float opacity=(.32f+.38f*strength[i])*(1f-t)*(1f-.45f*t);
            block.SetColor("_Color", new Color(.48f, .314f, .165f, opacity));
            rippleRenderers[i].SetPropertyBlock(block);
        }
    }

    /// <summary>Unity animation event receiver. The argument is a named *_hoof rig bone.</summary>
    public void OnHoofPlant(string hoofBone)
    {
        if (!initialized && enabled) Initialize();
        if (!enabled || !animator || animator.speed < .01f || !spray) return;
        int foot = System.Array.IndexOf(HoofNames, hoofBone);
        if (foot < 0 || !hooves[foot]) return;
        if (Time.time - lastImpact[foot] < PerHoofCooldown) return;
        lastImpact[foot] = Time.time;

        Vector3 contact = hooves[foot].position;
        contact.y = MudTrackSurface.HeightAt(contact.x, contact.z) + .016f;
        float power=pairMotion ? Mathf.Clamp01(pairMotion.travelSpeed/10f) : .65f;
        if (raceAudio) raceAudio.PlayHoof(power);
        EmitWake(contact, power, foot);
        StartRipple(foot, contact, power);
        // Private impact noise avoids consuming the gameplay random stream.
        uint seed=unchecked((uint)(impacts*6131+foot*179+19+Mathf.RoundToInt(contact.x*100)));
        float Sample()
        {
            seed=unchecked(seed*1664525u+1013904223u);
            return (seed>>8)/16777216f;
        }
        float away=contact.x < transform.position.x ? -1f : 1f;
        int drops=Application.isPlaying ? Mathf.RoundToInt(Mathf.Lerp(5,DropletsPerImpact,power)) : DropletsPerImpact;
        for (int i = 0; i < drops; i++)
        {
            float lateral=(i%4==0 ? -away : away)*(.18f+1.95f*Sample())*power;
            float lift=(.68f+4.05f*Sample())*(.34f+.71f*power);
            float lifetime=2*lift/(9.81f*1.3f);
            var particle = new ParticleSystem.EmitParams
            {
                position = contact + new Vector3(.062f*(Sample()-.5f),0,.1f*(Sample()-.5f)),
                velocity = new Vector3(lateral,lift,-(.24f+2.18f*Sample())*power),
                startLifetime = lifetime,
                startSize = .0038f+.0105f*Sample(),
                startColor = new Color(.87f,.74f,.54f,.44f+.36f*Sample())
            };
            spray.Emit(particle, 1);
        }
        impacts++;
        if (impacts == 1) Debug.Log($"BUFFALO_HOOF_SPLASH_FIRST_IMPACT; event={hoofBone}; pooledParticles={spray.particleCount}; poolCapacity={spray.main.maxParticles}");
    }

    // All animals share one edge-broken, translucent spray texture.
    // Bake it once, keeping noise sampling out of the mobile fragment shader.
    internal static Material WakeMaterial()
    {
        if (wakeMaterial) return wakeMaterial;
        var shader = Resources.Load<Shader>("SiltSpray");
        if (!shader || !shader.isSupported) return null;
        const int size = 128;
        var map = new Texture2D(size, size, TextureFormat.RGBA32, true) {
            name = "Aerated muddy water", wrapMode = TextureWrapMode.Clamp
        };
        var pixels = new Color32[size * size];
        for (int y = 0; y < size; y++)
        for (int x = 0; x < size; x++)
        {
            float u = (x + .5f) / size, v = (y + .5f) / size;
            float radius = new Vector2(2*u-1, 2*v-1).magnitude;
            float eddy = Mathf.PerlinNoise(6*u, 6*v);
            float foam = Mathf.PerlinNoise(21*u, 21*v);
            float glints = Mathf.PerlinNoise(53*u, 53*v);
            float air = Mathf.Clamp01(.5f + (foam-.5f)*1.6f + (glints-.5f)*1.2f);
            float edge = Mathf.Clamp01((.93f-radius)*4);
            float density = Mathf.Clamp01((eddy-.44f)*3 + air + .65f-radius);
            pixels[y*size+x] = new Color(.51f+.44f*air,.36f+.50f*air,.22f+.52f*air,edge*density);
        }
        map.SetPixels32(pixels);
        map.Apply(true, true);
        wakeMaterial = new Material(shader) { mainTexture = map, enableInstancing = false };
        return wakeMaterial;
    }

    void CreateWake()
    {
        var material = WakeMaterial();
        if (!material) return;
        var child = new GameObject("Hoof wake");
        child.transform.SetParent(transform, false);
        wake = child.AddComponent<ParticleSystem>();
        wake.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var main = wake.main;
        main.playOnAwake = false;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.scalingMode = ParticleSystemScalingMode.Shape;
        main.gravityModifier = 1f;
        // At five gait cycles/s, 20 impacts/s occupy about 180 slots
        // at full pace. Leave room for clustered contacts.
        main.maxParticles = 224;
        var emission = wake.emission;
        emission.enabled = false;
        var shape = wake.shape;
        shape.enabled = false;
        var fade = wake.colorOverLifetime;
        var gradient = new Gradient();
        gradient.SetKeys(new[] { new GradientColorKey(Color.white,0), new GradientColorKey(Color.white,1) },
            new[] { new GradientAlphaKey(.65f,0), new GradientAlphaKey(1,.16f),
                    new GradientAlphaKey(.62f,.55f), new GradientAlphaKey(0,1) });
        fade.color = gradient;
        fade.enabled = true;
        var growth = wake.sizeOverLifetime;
        growth.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.EaseInOut(0,.38f,1,1));
        growth.enabled = true;
        var renderer = wake.GetComponent<ParticleSystemRenderer>();
        renderer.sharedMaterial = material;
        renderer.shadowCastingMode = ShadowCastingMode.Off;
        renderer.receiveShadows = false;
        wake.Play();
    }

    void EmitWake(Vector3 contact, float speed, int foot)
    {
        if (!wake || speed < .04f) return;
        // Separate random stream so the visual pass never changes race randomness.
        uint seed = unchecked((uint)(impacts*7919 + foot*47 + 173 + Mathf.RoundToInt(contact.x*100)));
        float Sample()
        {
            seed = unchecked(1664525u * seed + 1013904223u);
            return (seed >> 8) / 16777216f;
        }
        int plumes=5+Mathf.RoundToInt(10*speed);
        for (int i=0; i<plumes; i++)
        {
            // Low churn spreads along the surface. Faster jets break above it.
            bool jet = i%3==2;
            float heightSpeed = (jet ? 2.4f + 2.35f*Sample() : 1.05f + 1.32f*Sample()) * (.38f + .72f*speed);
            float outward=contact.x<transform.position.x ? -1f : 1f;
            float lateral = (i%3==0 ? -outward : outward) * (.32f + 1.9f*Sample()) * speed;
            wake.Emit(new ParticleSystem.EmitParams {
                position = contact + new Vector3((Sample()-.5f)*.13f,0,(Sample()-.5f)*.18f),
                velocity = new Vector3(lateral, heightSpeed, (.42f - (foot<2 ? 4.1f : 3.1f)*Sample()) * speed),
                startLifetime = 2 * heightSpeed / 9.81f,
                rotation = Sample() * 360f,
                startSize = (jet ? .062f+.106f*Sample() : .19f+.23f*Sample()) * (.46f+.65f*speed),
                startColor = new Color(1,.96f,.91f,jet ? .62f : .69f)
            }, 1);
        }
    }

    void StartRipple(int foot, Vector3 contact, float power)
    {
        Transform ring = rippleObjects[foot];
        ring.SetParent(null, true);
        strength[foot]=power;
        strike[foot]=contact-Vector3.up*.009f;
        ring.SetPositionAndRotation(strike[foot], Quaternion.Euler(0f,(impacts*13+foot*7)%25-12,0f));
        ring.localScale = new Vector3(.055f, .003f, .055f);
        rippleRenderers[foot].enabled = true;
        rippleStartTimes[foot] = Time.time;
        rippleActive[foot] = true;
    }

    void OnDisable()
    {
        if (wake) wake.Clear(false);
        if (spray) spray.Clear(false);
        for (int i = 0; i < rippleActive.Length; i++)
        {
            rippleActive[i] = false;
            if (rippleRenderers[i]) rippleRenderers[i].enabled = false;
            lastImpact[i] = -10f;
        }
    }

    void OnDestroy()
    {
        for (int i = 0; i < rippleObjects.Length; i++)
            if (rippleObjects[i] && rippleObjects[i].parent == null)
            {
                if (Application.isPlaying) Destroy(rippleObjects[i].gameObject);
                else DestroyImmediate(rippleObjects[i].gameObject);
            }
    }

    static Mesh CreateDropletMesh()
    {
        const int rings = 5, sides = 8;
        var vertices = new Vector3[(rings + 1) * sides];
        var triangles = new int[rings * sides * 6];
        for (int y = 0; y <= rings; y++)
        {
            float latitude = Mathf.Lerp(-Mathf.PI * .5f, Mathf.PI * .5f, y / (float)rings);
            float radius = Mathf.Cos(latitude) * (.76f - .2f * Mathf.Sin(latitude));
            float height = Mathf.Sin(latitude) * 1.24f;
            for (int x = 0; x < sides; x++)
            {
                float angle = x * Mathf.PI * 2f / sides;
                vertices[y * sides + x] = new Vector3(Mathf.Cos(angle) * radius, height, Mathf.Sin(angle) * radius);
            }
        }
        int index = 0;
        for (int y = 0; y < rings; y++)
        for (int x = 0; x < sides; x++)
        {
            int a = y * sides + x;
            int b = y * sides + (x + 1) % sides;
            int c = a + sides;
            int d = b + sides;
            triangles[index++] = a; triangles[index++] = c; triangles[index++] = b;
            triangles[index++] = b; triangles[index++] = c; triangles[index++] = d;
        }
        var mesh = new Mesh { name = "WaterDroplet_LowCost_Sphere" };
        mesh.vertices = vertices;
        mesh.triangles = triangles;
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        return mesh;
    }

    static Mesh CreateRippleMesh()
    {
        const int sides = 32;
        // An asymmetric raised lip, open around the hoof, with a longer trailing edge.
        var vertices = new Vector3[sides*3];
        var triangles = new int[sides*12];
        int cursor=0;
        for(int i=0;i<sides;i++)
        {
            float a=i*Mathf.PI*2f/sides;
            var radial=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
            float rim=.83f+.057f*Mathf.Sin(7*a)+.036f*Mathf.Cos(11*a);
            float height=(.74f+.16f*Mathf.Sin(9*a)+.10f*Mathf.Cos(5*a))*(.73f-.27f*radial.z);
            int first=i*3;
            vertices[first]=radial*(rim-.23f);
            vertices[first+1]=radial*rim+Vector3.up*height;
            vertices[first+2]=radial*(rim+.19f);
            for(int band=0;band<2;band++)
            {
                int j=first+band, k=((i+1)%sides)*3+band;
                triangles[cursor++]=j; triangles[cursor++]=k; triangles[cursor++]=j+1;
                triangles[cursor++]=j+1; triangles[cursor++]=k; triangles[cursor++]=k+1;
            }
        }
        var mesh=new Mesh {name="Pooled hoof splash crown",vertices=vertices,triangles=triangles};
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        return mesh;
    }
}
