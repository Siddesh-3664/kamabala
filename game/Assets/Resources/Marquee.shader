Shader "Kambala/Marquee"
{
    Properties { _EventNight ("Night",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Cull Off
        CGPROGRAM
        #pragma surface surf Standard
        #pragma target 3.0
        half _EventNight;
        struct Input { float4 color:COLOR; float facing:VFACE; };
        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            half3 dye=IN.color.rgb;
            #ifndef UNITY_COLORSPACE_GAMMA
                dye=GammaToLinearSpace(dye);
            #endif
            o.Normal=half3(0,0,IN.facing>0?1:-1);
            o.Albedo=dye;
            o.Emission=dye*_EventNight*(.075+1.85*IN.color.a);
            o.Metallic=0;
            o.Smoothness=.21;
            o.Occlusion=1;
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
