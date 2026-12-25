using UnityEngine;
using UnityEngine.Rendering;

public static class FieldCrowd
{
    static readonly Color[] Fabric = {
        new(.85f,.81f,.70f), new(.26f,.49f,.61f), new(.88f,.61f,.28f),
        new(.64f,.28f,.18f), new(.21f,.36f,.29f), new(.88f,.90f,.87f),
        new(.29f,.31f,.44f), new(.58f,.36f,.44f),
        new(.85f,.39f,.20f), new(.46f,.66f,.57f), new(.48f,.32f,.55f),
        new(.85f,.78f,.44f), new(.43f,.60f,.73f), new(.81f,.82f,.85f)
    };
    public static GameObject Build(float length)
    {
        var material=Resources.Load<Material>("FieldCrowd/Fabric");
        var meshes=new Mesh[4,2];
        for(int i=0;i<4;i++)
        for(int lod=0;lod<2;lod++)
        {
            meshes[i,lod]=Resources.Load<Mesh>("FieldCrowd/"+(lod==0?"Pose":"Far")+i);
            if(!meshes[i,lod] || !material) throw new System.Exception("Run CrowdBake.Generate before building.");
        }
        var root=new GameObject("Spectators along the field rails");
        var pavilion=root.AddComponent<RailPavilion>();
        pavilion.Initialize(material);
        material=pavilion.Fabric;
        var rng=new System.Random(411);
        float R()=> (float)rng.NextDouble();
        var block=new MaterialPropertyBlock();
        foreach(int side in new[]{-1,1})
        foreach(float station in new[]{3f,21f,40f,60f,81f,103f,125f,145f})
        {
            if(station>length) continue;
            const int size=12;
            int gap=rng.Next(3,10);
            pavilion.Place(side,station);
            int lastPose=-1;
            int detailSlot=rng.Next(3);
            float z;
            for(int j=0;j<size;j++)
            {
                float x=side*(8.16f+R()*.47f);
                z=station-5.15f+j*.86f+(j>=gap?.84f:0f)+(R()-.5f)*.18f;
                var actor=new GameObject("Rail spectator");
                actor.transform.SetParent(root.transform,false);
                actor.transform.position=new Vector3(x,FieldSurface.HeightAt(x,z),z);
                actor.transform.rotation=Quaternion.Euler(0,-90*side+R()*38-19,0);
                actor.transform.localScale=new Vector3(.89f+.24f*R(),.93f+.16f*R(),.9f+.18f*R());
                int pose=lastPose<0 ? rng.Next(4) : (lastPose+rng.Next(1,4))%4;
                lastPose=pose;
                block.SetColor("_Tint",Fabric[rng.Next(Fabric.Length)]);
                block.SetFloat("_Offset",R()*6.28f);
                block.SetFloat("_Weave",rng.Next(4));
                var group=actor.AddComponent<LODGroup>();
                // Keep one detailed face per three positions, even on the near rail.
                bool detailed=j%3==detailSlot;
                var front=new Renderer[2];
                for(int level=0;level<2;level++)
                {
                    var child=new GameObject(level==0?"Near":"Far");
                    child.transform.SetParent(actor.transform,false);
                    child.AddComponent<MeshFilter>().sharedMesh=meshes[pose,detailed ? level : 1];
                    var r=child.AddComponent<MeshRenderer>();
                    r.sharedMaterial=material;
                    r.SetPropertyBlock(block);
                    r.shadowCastingMode=detailed && level==0?ShadowCastingMode.On:ShadowCastingMode.Off;
                    front[level]=r;
                }
                // Stagger a second row behind each gap. Only the front row
                // needs detailed faces and shadows, even at the closest LOD.
                var back=new GameObject("Rear spectator");
                back.transform.SetParent(actor.transform,false);
                float bx=side*(9.21f+R()*.55f), bz=z+.22f+R()*.35f;
                back.transform.position=new Vector3(bx,FieldSurface.HeightAt(bx,bz),bz);
                back.transform.rotation=Quaternion.Euler(0,-90*side+R()*44-22,0);
                // Compensate for front-row scaling so the rear person varies independently.
                Vector3 baseSize=actor.transform.localScale;
                back.transform.localScale=new Vector3((.89f+R()*.24f)/baseSize.x,
                    (.91f+R()*.18f)/baseSize.y,(.94f+R()*.14f)/baseSize.z);
                back.AddComponent<MeshFilter>().sharedMesh=meshes[(pose+rng.Next(1,4))%4,1];
                var rear=back.AddComponent<MeshRenderer>();
                rear.sharedMaterial=material;
                rear.shadowCastingMode=ShadowCastingMode.Off;
                block.SetColor("_Tint",Fabric[rng.Next(Fabric.Length)]);
                block.SetFloat("_Offset",R()*6.28f);
                block.SetFloat("_Weave",rng.Next(4));
                rear.SetPropertyBlock(block);
                // Enable the second row only in the near tier.
                group.SetLODs(new[] {
                    new LOD(.115f,new Renderer[]{front[0],rear}),
                    new LOD(.032f,new Renderer[]{front[1]})
                });
                group.RecalculateBounds();
            }
        }
        return root;
    }
}
