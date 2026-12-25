Shader "Kambala/Rail spectator"
{
    Properties {
        _MainTex ("Clothing and skin",2D)="white" {}
        _Tint ("Fabric",Color)=(1,1,1,1)
        _Offset ("Gesture timing", Float)=0
        _Weave ("Shirt pattern", Float)=0
    }
    SubShader {
        Tags { "RenderType"="Opaque" }
        CGPROGRAM
        #pragma surface surf Standard vertex:vert addshadow
        #pragma target 3.0
        sampler2D _MainTex;
        UNITY_INSTANCING_BUFFER_START(RailProps)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Tint)
            UNITY_DEFINE_INSTANCED_PROP(float, _Offset)
            UNITY_DEFINE_INSTANCED_PROP(float, _Weave)
        UNITY_INSTANCING_BUFFER_END(RailProps)
        float4 _Passing;
        half _EventNight;
        struct Input { float2 uv_MainTex; float2 clothXY; };
        void vert(inout appdata_full v, out Input data)
        {
            UNITY_INITIALIZE_OUTPUT(Input,data);
            data.clothXY=v.vertex.xy;
            float phase=UNITY_ACCESS_INSTANCED_PROP(RailProps,_Offset);
            float2 distanceToTeam=_Passing.xy-unity_ObjectToWorld._m23;
            float dz=abs(distanceToTeam.x)<abs(distanceToTeam.y)?distanceToTeam.x:distanceToTeam.y;
            // Include a short, individual reaction lag as the team passes the stand.
            float nearTeam=(1-smoothstep(3,15,abs(dz-frac(phase*3.73)*3)))*_Passing.z;
            float wave=.5+.5*sin(_Time.y*(1.6+frac(phase)*.85)+phase);
            float response=.5+.5*sin(_Time.y*5.6+phase);
            half upper=smoothstep(.87,1.53,v.vertex.y);
            v.vertex.xyz+=v.texcoord1.xyz*lerp(wave*.55,.68+.32*response,nearTeam);
            v.vertex.z+=upper*nearTeam*(.044+.036*response);
            v.vertex.x+=upper*nearTeam*clamp(dz*.012,-.07,.07)*sign(unity_ObjectToWorld._m03);
        }

        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            half3 c=tex2D(_MainTex,IN.uv_MainTex).rgb;
            half cloth=smoothstep(.32,.66,min(c.r,min(c.g,c.b)));
            float variant=UNITY_ACCESS_INSTANCED_PROP(RailProps,_Weave);
            float2 weave=IN.clothXY*float2(13,16);
            float2 stripe=1-smoothstep(.055,.19,abs(frac(weave)-.5));
            float visible=1-smoothstep(.16,.6,max(fwidth(weave.x),fwidth(weave.y)));
            float panel=smoothstep(.78,.84,IN.clothXY.y)*(1-smoothstep(1.38,1.46,IN.clothXY.y));
            float pattern=variant<.5 ? 0 : variant<1.5 ? stripe.x : variant<2.5 ? stripe.y : max(stripe.x,stripe.y);
            half3 fabric=UNITY_ACCESS_INSTANCED_PROP(RailProps,_Tint).rgb;
            fabric=lerp(fabric,half3(.94,.89,.76),.53*pattern*visible);
            half variation=frac(UNITY_ACCESS_INSTANCED_PROP(RailProps,_Offset)*2.79);
            half3 tint=lerp(half3(.79,.69,.62),half3(1.04,.98,.93),variation);
            o.Albedo=c*lerp(tint,fabric,cloth*panel);
            half lantern=.42+.58*smoothstep(.42,1.68,IN.clothXY.y);
            o.Emission=o.Albedo*half3(.27,.185,.11)*(_EventNight*lantern);
            o.Smoothness=.14;
            o.Metallic=0;
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
