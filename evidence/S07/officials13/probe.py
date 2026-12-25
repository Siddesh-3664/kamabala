import ctypes as c,os,re
from pathlib import Path
base=Path('game/Assets').absolute()
inc=Path('G:/Kamabala/Toolchain/Unity/6000.7.0f1/Editor/Data/Resources/CGIncludes').absolute()
os.chdir(inc)
ptr=c.c_void_p
compile=c.WinDLL('d3dcompiler_47').D3DCompile
common="""#define SHADER_API_D3D11 1
#define SHADER_TARGET 30
#define UNITY_COLORSPACE_GAMMA 1
#define UNITY_PBS_USE_BRDF1 1
#include "HLSLSupport.cginc"
#include "UnityCG.cginc"
"""
failed=False
for filename in ['Art/Buffalo/Analytic/BuffaloHide.shader','Art/Environment/WetMudMobile.shader','Resources/SiltSpray.shader','Resources/TackSurface.shader','Resources/Marquee.shader','Resources/JudgeCloth.shader','Art/Environment/FieldSpectator/Crowd.shader']:
 src=(base/filename).read_text().split('CGPROGRAM')[1].split('ENDCG')[0]
 src=re.sub(r'#pragma.*','',src)
 if 'void surf' in src:
  src='#include "UnityPBSLighting.cginc"\n'+src+"""
float4 main(float4 pos:SV_POSITION,float3 uv:TEXCOORD0):SV_Target {
 Input i=(Input)0;
 """+('i.color=float4(uv,1);i.uv_MainTex=uv.xy;' if 'JudgeCloth' in filename else 'i.color=float4(uv,1);' if 'TackSurface' in filename or 'Marquee' in filename else 'i.uv_MainTex=uv.xy;i.clothXY=uv.xy;' if 'Crowd' in filename else 'i.worldPos=pos.xyz;i.uv_MainTex=uv.xy;')+"""
 """+('i.viewDir=uv;' if 'viewDir' in src else '')+"""
 SurfaceOutputStandard o=(SurfaceOutputStandard)0;
 surf(i,o);
 return float4(o.Albedo+o.Normal+o.Emission,o.Smoothness+o.Occlusion);
}
"""
  tests=[('main','ps_5_0','')]
  if 'Crowd' in filename:
   src+='float4 crowdVS(float4 p:POSITION,float3 turn:TEXCOORD1):SV_POSITION {appdata_full a=(appdata_full)0; a.vertex=p; a.texcoord1.xyz=turn; Input o;vert(a,o); return a.vertex;}'
   tests.append(('crowdVS','vs_5_0',''))
   tests.extend([('crowdVS','vs_5_0','#define INSTANCING_ON 1\n'),('main','ps_5_0','#define INSTANCING_ON 1\n')])
  if 'WetMud' in filename:
   src+='float4 wakeVS(float4 p:POSITION):SV_POSITION {appdata_full a=(appdata_full)0; a.vertex=p; ShiftWater(a); return a.vertex;}'
   tests.append(('wakeVS','vs_5_0',''))
 else:
  tests=[(e,t,f) for e,t in [('vert','vs_5_0'),('frag','ps_5_0')] for f in ['','#define FOG_EXP2 1\n']]
 for entry,target,fog in tests:
  code=(fog+(common.replace('TARGET 30','TARGET 35') if 'INSTANCING' in fog else common)+src).encode()
  output=ptr();err=ptr()
  r=compile(code,len(code),str(inc/'probe.hlsl').encode(),None,ptr(1),entry.encode(),target.encode(),4096,0,c.byref(output),c.byref(err))
  print(filename,entry,'instanced' if 'INSTANCING' in fog else 'fog' if fog else 'default',r)
  if r:
   failed=True
   if err:
    table=c.cast(err,c.POINTER(c.POINTER(ptr)))[0]
    print(c.WINFUNCTYPE(c.c_char_p,ptr)(table[3])(err).decode()[:750])
raise SystemExit(int(failed))
