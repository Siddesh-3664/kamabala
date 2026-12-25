Shader "Kambala/Buffalo Hide"
{
    Properties
    {
        _MainTex ("Hide", 2D) = "white" {}
        _Color ("Tint", Color) = (.58,.56,.52,1)
        _BumpMap ("Anatomy normal", 2D) = "bump" {}
        _ORM ("Occlusion and roughness", 2D) = "white" {}
        _Grain ("Surface texture", 2D) = "gray" {}
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0
        #include "UnityStandardUtils.cginc"
        sampler2D _MainTex, _BumpMap, _ORM, _Grain;
        half4 _Color;
        struct Input { float2 uv_MainTex; float3 worldPos; };
        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float2 uv=IN.uv_MainTex;
            half3 base=tex2D(_MainTex,uv).rgb*_Color.rgb;
            half2 orm=tex2D(_ORM,uv).rg;
            half grain=tex2D(_Grain,uv*float2(16,24)).r;
            half dirt=1-smoothstep(.045,.29,IN.worldPos.y+.12*(grain-.5));
            half wet=1-smoothstep(.24,.85,IN.worldPos.y);
            o.Albedo=lerp(base*(.85+.28*grain),half3(.16,.103,.061),dirt*.69);
            o.Normal=UnpackScaleNormal(tex2D(_BumpMap,uv),.86);
            o.Smoothness=clamp(.23+.31*(1-orm.g)+.16*wet+.11*(grain-.5),.15,.59);
            o.Occlusion=lerp(.52,1,orm.r);
            o.Metallic=0;
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Standard"
}
