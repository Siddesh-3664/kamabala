Shader "Kambala/Coastal Sky"
{
    Properties
    {
        _CloudNoise ("Cloud noise", 2D) = "gray" {}
        _SunDir ("Sun direction", Vector) = (0,0.7,0.7,0)
        _Night ("Night", Range(0,1)) = 0
        _DayHorizon ("Day horizon", Color) = (0.70,0.79,0.83,1)
        _DayZenith ("Day zenith", Color) = (0.24,0.49,0.72,1)
        _NightHorizon ("Night horizon", Color) = (0.12,0.17,0.23,1)
        _NightZenith ("Night zenith", Color) = (0.025,0.045,0.10,1)
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _CloudNoise;
            float4 _SunDir, _DayHorizon, _DayZenith, _NightHorizon, _NightZenith;
            float _Night;
            struct appdata { float4 vertex : POSITION; };
            struct v2f { float4 pos : SV_POSITION; float3 direction : TEXCOORD0; };
            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.direction = v.vertex.xyz;
                return o;
            }
            fixed4 frag(v2f i) : SV_Target
            {
                float3 d = normalize(i.direction);
                float height = saturate(d.y);
                float gradient = pow(height, .55);
                float3 horizon = lerp(_DayHorizon.rgb, _NightHorizon.rgb, _Night);
                float3 zenith = lerp(_DayZenith.rgb, _NightZenith.rgb, _Night);
                float3 color = lerp(horizon, zenith, gradient);
                float2 cloudUV = d.xz / max(.055, d.y) * .16;
                float n = tex2D(_CloudNoise, cloudUV).r;
                float cloud = smoothstep(.49, .67, n) * smoothstep(.035, .22, d.y);
                float3 cloudColor = lerp(float3(.88,.89,.86), float3(.16,.20,.28), _Night);
                color = lerp(color, cloudColor, cloud * lerp(.62,.32,_Night));
                float alignment = saturate(dot(d, normalize(_SunDir.xyz)));
                float glow = pow(alignment, 32) * .14 + smoothstep(.9995,.9998,alignment) * .65;
                color += glow * lerp(float3(1,.83,.58),float3(.65,.74,.95),_Night);
                return float4(color,1);
            }
            ENDCG
        }
    }
    Fallback Off
}
