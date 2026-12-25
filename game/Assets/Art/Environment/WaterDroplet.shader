Shader "Kambala/Water Droplet"
{
    Properties
    {
        _Color ("Muddy Water", Color) = (0.66, 0.63, 0.57, 0.6)
        _Glossiness ("Smoothness", Range(0,1)) = 0.92
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" }
        LOD 200
        CGPROGRAM
        #pragma surface surf Standard alpha:fade
        #pragma target 3.0
        #include "UnityCG.cginc"

        fixed4 _Color;
        half _Glossiness;

        struct Input { float3 worldPos; };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            o.Albedo = _Color.rgb;
            o.Metallic = 0.0;
            o.Smoothness = _Glossiness;
            o.Alpha = _Color.a;
        }
        ENDCG
    }
    FallBack "Transparent/VertexLit"
}
