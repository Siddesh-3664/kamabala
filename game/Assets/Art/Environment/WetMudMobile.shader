Shader "Kambala/Wet Mud Mobile"
{
    Properties
    {
        _MainTex ("Mud Base Color", 2D) = "white" {}
        _BumpMap ("Mud Normal", 2D) = "bump" {}
        _MetallicGlossMap ("Mud Smoothness Map", 2D) = "white" {}
        _BumpScale ("Normal Strength", Range(0,1)) = 0.24
        _Glossiness ("Dry Mud Smoothness", Range(0,1)) = 0.18
        _GlossMapScale ("Smoothness Map Strength", Range(0,1)) = 1
        _PuddleGloss ("Shallow Water Smoothness", Range(0,1)) = 0.76
        _PuddleCoverage ("Water Coverage", Range(0.1,0.9)) = 0.53
        _WorldScale ("Puddle Scale", Range(0.04,0.5)) = 0.14
        _RippleSpeed ("Ripple Speed", Range(0,0.2)) = 0.035
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        LOD 200
        CGPROGRAM
        #pragma surface surf Standard vertex:ShiftWater
        #pragma target 3.0
        #include "UnityCG.cginc"
        #include "UnityStandardUtils.cginc"

        sampler2D _MainTex;
        sampler2D _BumpMap;
        sampler2D _MetallicGlossMap;
        half _BumpScale;
        half _Glossiness;
        half _GlossMapScale;
        half _PuddleGloss;
        half _PuddleCoverage;
        half _WorldScale;
        half _RippleSpeed;
        float4 _LampRow; // x offset, height, first z, station pitch. Zero by day.

        float4 _LeftWake, _RightWake;
        // A pair generates two widening ridges. Gate the wake to the wet
        // channel, taper it over the run-out and leave the far bank at rest.
        inline float2 wakeAt(float2 p)
        {
            float4 team=p.x<0 ? _LeftWake : _RightWake;
            float behind=team.y-p.y;
            float age=max(0,behind)/max(1,team.w);
            float bank=smoothstep(.45,.83,abs(p.x))*(1-smoothstep(3.34,3.85,abs(p.x)));
            float envelope=team.z*bank*smoothstep(-.68,.18,behind)*(1-smoothstep(.14,1,age));
            // Separate the two hoof paths near the pair. A shallow bow wave
            // spreads outside the team while the two troughs refill.
            float lateral=abs(p.x-team.x);
            if(team.z <= 0 || bank <= 0 || behind < -1.0 || age >= 1) return float2(0,0);
            float path=abs(lateral-.605);
            float edge=lateral-(.73+max(0,behind)*.17);
            float ridge=1-smoothstep(.015,.29+age*.22,abs(edge));
            float trench=(1-smoothstep(.055,.30,path))*(1-smoothstep(.05,.55,age));
            float bow=(1-smoothstep(.03,.39,abs(behind+.32+path*.52)))*(1-smoothstep(.08,.52,path));
            return float2(envelope*ridge+team.z*bank*bow, envelope*(.26+.74*trench)*(1-smoothstep(.05,.57,edge)));
        }

        void ShiftWater(inout appdata_full v)
        {
            float2 p=mul(unity_ObjectToWorld,v.vertex).xz;
            float2 wake=wakeAt(p);
            v.vertex.y+=.059*wake.x-.031*wake.y;
        }

        struct Input
        {
            float2 uv_MainTex;
            float2 uv_BumpMap;
            float3 worldPos;
            float3 viewDir;
        };

        inline float hash21(float2 p)
        {
            p = frac(p * float2(123.34, 456.21));
            p += dot(p, p + 45.32);
            return frac(p.x * p.y);
        }

        inline float valueNoise(float2 p)
        {
            float2 cell = floor(p);
            float2 f = frac(p);
            f = f * f * (3.0 - 2.0 * f);
            float a = hash21(cell);
            float b = hash21(cell + float2(1,0));
            float c = hash21(cell + float2(0,1));
            float d = hash21(cell + float2(1,1));
            return lerp(lerp(a,b,f.x), lerp(c,d,f.x), f.y);
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float2 worldXZ = IN.worldPos.xz;
            float broad = valueNoise(worldXZ * _WorldScale);
            float detail = valueNoise(worldXZ * (_WorldScale * 3.7) + 17.1);
            float puddleField = broad * 0.72 + detail * 0.28;
            float puddle = smoothstep(_PuddleCoverage, _PuddleCoverage + 0.16, puddleField);
            // Both race channels retain shallow, opaque muddy water. Keep the
            // outside shoulders and raised division less saturated.
            float across = abs(worldXZ.x);
            float wetEdge = across + (detail-.5)*.28 + (broad-.5)*.16;
            float waterLane = smoothstep(0.40, 0.78, wetEdge)
                            * (1.0 - smoothstep(3.38, 3.82, wetEdge));
            puddle = max(puddle, waterLane * (.83+.15*detail));
            // The exposed center bank dries above the shallow water level.
            puddle *= 1.0 - 0.86 * smoothstep(0.025, 0.18, IN.worldPos.y);

            // Share world coordinates across the track and adjoining banks.
            float2 soilUV = worldXZ * .42 + float2(broad, detail) * .045;
            float2 secondaryUV = float2(worldXZ.x * .83 - worldXZ.y * .55,
                                         worldXZ.x * .55 + worldXZ.y * .83) * .17;
            fixed4 soil = lerp(tex2D(_MainTex, soilUV), tex2D(_MainTex, secondaryUV), .22);
            fixed4 packedMud = tex2D(_MetallicGlossMap, soilUV);
            float variation = lerp(0.82, 1.12, detail);
            o.Albedo = soil.rgb * variation * lerp(1.0, 0.78, puddle);

            float2 drift = _Time.y * _RippleSpeed * float2(1.0, 0.63);
            float2 rippleUvA = soilUV * float2(1.2, 3.7) + drift;
            float2 rippleUvB = soilUV * 2.3 - drift.yx * 0.72;
            half3 n1 = UnpackNormal(tex2D(_BumpMap, rippleUvA));
            half3 n2 = UnpackNormal(tex2D(_BumpMap, rippleUvB));
            half3 rippleNormal = normalize(half3(n1.xy + n2.xy * 0.38, max(0.35, n1.z)));
            o.Normal = normalize(lerp(UnpackScaleNormal(tex2D(_BumpMap, soilUV), _BumpScale), rippleNormal, puddle * 0.24));
            // Opaque silt below a rippled surface. Use the scene haze as a cheap
            // sky approximation so the grazing reflection follows day/night lighting.
            half flooded = waterLane * puddle;
            half2 wake=wakeAt(worldXZ);
            half churn=saturate(wake.x*.64+wake.y*(.48+.38*n1.y));
            o.Normal=normalize(half3(o.Normal.xy+churn*(n2.xy-.42*n1.xy),o.Normal.z));
            half grazing = 1 - saturate(dot(normalize(IN.viewDir), o.Normal));
            half sky = .018h + (.12h+.10h*detail) * grazing * grazing * grazing * grazing;
            half3 silt = half3(.275,.161,.084) * (.68 + .40 * broad + .22 * detail);
            o.Albedo = lerp(o.Albedo, silt * (1 - sky), flooded * .81);
            half aeration=smoothstep(.08,.78,n1.x*.56+n2.y*.44+.37);
            half froth = saturate(churn*(.42+1.55*aeration));
            o.Albedo=lerp(o.Albedo,half3(.42,.278,.14)+aeration*.16,froth*.79);
            o.Emission = unity_FogColor.rgb * sky * flooded * (1-.74*churn);
            // Project mirrored lamp positions onto the water plane. The regular
            // spacing lets us select one station for both banks without a loop.
            if (_LampRow.w > 0 && flooded > .01)
            {
                float eye = max(.05, _WorldSpaceCameraPos.y);
                float t = eye / (eye + _LampRow.y);
                float2 origin = _WorldSpaceCameraPos.xz * (1 - t);
                float station = clamp(round(((worldXZ.y - origin.y) / t - _LampRow.z) / _LampRow.w), 0, 3);
                float2 mirrored = origin + t * float2(_LampRow.x, _LampRow.z + station * _LampRow.w);
                float2 offset = float2(abs(worldXZ.x - origin.x) - t * _LampRow.x, worldXZ.y - mirrored.y);
                offset += float2(.13, .68) * rippleNormal.xy;
                offset /= float2(.085 + .25 * t, .35 + 2.8 * t);
                half streak = rcp(1 + dot(offset, offset));
                o.Emission += half3(1,.84,.67) * (streak * streak * 1.35 + .15 * streak) * flooded * (1-.87*churn);
            }
            o.Metallic = 0.0;
            half drySmoothness = lerp(_Glossiness, packedMud.a, _GlossMapScale);
            half waterGloss=min(_PuddleGloss,.56h+.13h*detail+.04h*broad);
            o.Smoothness = lerp(drySmoothness, waterGloss, puddle)*(1-.51*froth);
            o.Occlusion = 1.0;
            o.Alpha = 1.0;
        }
        ENDCG
    }
    FallBack "Standard"
}
