Shader "Kambala/Judge clothing"
{
    Properties
    {
        _MainTex ("Official",2D)="white" {}
        _Shirt ("Shirt",Color)=(1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        CGPROGRAM
        #pragma surface surf Standard
        #pragma target 3.0
        sampler2D _MainTex;
        half _Night;
        half4 _Shirt;
        struct Input { float2 uv_MainTex; float4 color:COLOR; };
        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            half3 base=tex2D(_MainTex,IN.uv_MainTex).rgb;
            base*=lerp(half3(1,1,1),_Shirt.rgb,smoothstep(.32,.67,min(base.r,min(base.g,base.b))));
            half3 trim=IN.color.rgb;
            #ifndef UNITY_COLORSPACE_GAMMA
                trim=GammaToLinearSpace(trim);
            #endif
            o.Albedo=lerp(base,trim,IN.color.a);
            o.Emission=o.Albedo*_Night*half3(.17,.136,.096);
            o.Smoothness=.2;
            o.Occlusion=1;
            o.Alpha=1;
        }
        ENDCG
    }
    Fallback "Diffuse"
}
