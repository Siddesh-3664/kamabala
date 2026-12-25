Shader "Kambala/Racing Tack"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        CGPROGRAM
        #pragma surface surf Standard
        #pragma target 3.0
        struct Input { float4 color : COLOR; };
        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            half3 dye = IN.color.rgb;
            #ifndef UNITY_COLORSPACE_GAMMA
                dye = GammaToLinearSpace(dye);
            #endif
            half neutral = saturate((min(dye.r,dye.b)-.28)*3);
            o.Albedo=dye;
            o.Metallic=.68*neutral;
            o.Smoothness=.28+.46*neutral;
            o.Occlusion=1;
            o.Alpha=1;
        }
        ENDCG
    }
    Fallback "Diffuse"
}
