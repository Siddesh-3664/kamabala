Shader "Kambala/Grove"
{
    Properties { _Noise ("Leaf variation",2D)="gray"{} }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Cull Off
        CGPROGRAM
        #pragma surface surf Standard
        #pragma target 3.0
        sampler2D _Noise;
        struct Input {float2 uv_Noise; float3 worldPos; float facing:VFACE;};
        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            half2 uv=IN.uv_Noise;
            half n=tex2D(_Noise,IN.worldPos.xz*.24).r;
            half veins=.5+.5*sin(uv.y*140-abs(uv.x-.5)*13);
            half rib=1-smoothstep(.01,.05,abs(uv.x-.5));
            half3 blade=lerp(half3(.046,.145,.048),half3(.28,.39,.085),saturate(n*.78+uv.y*.36));
            o.Albedo=blade*(.88+.12*veins)+rib*half3(.08,.086,.022);
            o.Normal=half3(0,0,IN.facing>0?1:-1);
            o.Smoothness=.16; o.Metallic=0; o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
