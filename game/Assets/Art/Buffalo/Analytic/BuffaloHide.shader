Shader "Kambala/Buffalo Hide"
{
    Properties
    {
        _MainTex ("Hide", 2D) = "white" {}
        _Color ("Tint", Color) = (.43,.40,.38,1)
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
            // Packed hide relief, water film and suspended silt. Keep UV detail attached during flexion.
            half3 mask=tex2D(_Grain,uv*float2(3,4)).rgb;
            // One second, larger-scale sample breaks repetition across the flanks.
            // Use UVs on the moving skin and reserve world height for the waterline.
            half3 patchMask=tex2D(_Grain,uv.yx*float2(1.31,1.73)+float2(.37,.11)).rgb;
            half height=IN.worldPos.y;
            half hollow=1-saturate(orm.r);
            half film=smoothstep(.29,.73,mask.g*.63+patchMask.g*.37+.08*hollow);
            half low=1-smoothstep(.16,.98,height);
            half wet=saturate(.14+.66*film+.37*low);
            half contact=1-smoothstep(.04,.30,height+.27*(patchMask.g-.5)+.08*(mask.r-.5));
            half flecks=smoothstep(.12,.82,max(mask.b,patchMask.b*.78))*(1-smoothstep(.36,1.22,height));
            half silt=saturate(max(contact,flecks)+low*.34*smoothstep(.51,.75,patchMask.g));
            half3 skin=base*half3(.61,.64,.68)*(.80+.40*mask.r)*(1-.16*wet-.12*hollow);
            half3 clay=lerp(half3(.22,.141,.078),half3(.108,.068,.044),wet);
            o.Albedo=lerp(skin,clay*(.83+.34*patchMask.r),silt*.82);
            // Keep the sculpted normal dominant. Grain scatters the light on dry
            // hide, while deposited grit interrupts the otherwise smooth film.
            half3 n=UnpackScaleNormal(tex2D(_BumpMap,uv),1.03);
            half relief=.16h-.09h*film+.08h*silt;
            half2 pores=half2(mask.r-.5,patchMask.r-.5)*half2(relief,relief*.73);
            o.Normal=normalize(half3(n.xy+pores,n.z));
            half polish=.25+.21*(1-orm.g)+.36*wet+.15*(mask.r-.5)-.09*hollow;
            o.Smoothness=clamp(lerp(polish,.33+.28*contact+.09*film,silt),.22,.77);
            o.Occlusion=lerp(.46,1,orm.r);
            o.Metallic=0;
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Standard"
}
