import bpy, numpy as np
body=bpy.data.objects["Domestic water buffalo | textured candidate"]
arm=bpy.data.objects["Bubalus_Rig_CANDIDATE_PROTO"]
print(body.matrix_world,body.matrix_local)
for b in arm.data.bones:
    print(b.name,tuple(round(x,3) for x in b.head_local))
v=np.array([tuple(p.co) for p in body.data.vertices])
for x in np.arange(-1.05,1.35,.1):
    mask=(abs(v[:,0]-x)<.05)&(abs(v[:,1])<.09)
    if mask.any(): print(round(x,2),np.round([v[mask,2].min(),v[mask,2].max(),np.max(abs(v[abs(v[:,0]-x)<.05,1]))],3))
for h in np.arange(.05,.91,.05):
 p=v[(abs(v[:,2]-h)<.026)&(v[:,1]<-.10)&(v[:,0]<-.47)]
 if len(p): print('shaft',round(h,2),np.round([p[:,0].min(),np.median(p[:,0]),p[:,0].max(),np.median(p[:,1])],3))
for h in np.arange(.05,.91,.05):
 p=v[(abs(v[:,2]-h)<.026)&(v[:,1]<-.10)&(v[:,0]>.025)]
 if len(p): print('front',round(h,2),np.round([p[:,0].min(),np.median(p[:,0]),p[:,0].max(),np.median(p[:,1])],3))
