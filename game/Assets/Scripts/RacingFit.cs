using System;
using System.IO;
using UnityEngine;
using Object = UnityEngine.Object;

/// <summary>Keep the imported gait controller, skeleton and hoof events. Replace only the skin.</summary>
public sealed class RacingFit
{
    sealed class Racer
    {
        public SkinnedMeshRenderer skin;
        public Transform[] bones;
        public Transform head, cap;
        public Matrix4x4 bind;
        public readonly Transform[] upper=new Transform[4], joint=new Transform[4];
        public readonly int[] channels=new int[4];
        readonly float[] contraction=new float[4];
        public float scale;

        public bool Prepare(Animator animator, SkinnedMeshRenderer source)
        {
            skin=animator.GetComponentInChildren<SkinnedMeshRenderer>(true);
            if(!skin || !skin.sharedMesh || source.sharedMesh.blendShapeCount!=4) return false;
            var oldBones=skin.bones;
            var newBones=source.bones;
            var oldBind=skin.sharedMesh.bindposes;
            var newBind=source.sharedMesh.bindposes;
            bones=new Transform[newBones.Length];
            for(int i=0;i<bones.Length;i++)
            {
                int j=Array.FindIndex(oldBones,b=>b && b.name==newBones[i].name);
                if(j<0) return false;
                for(int k=0;k<16;k++)
                    if(Mathf.Abs(oldBind[j][k]-newBind[i][k])>.002f) return false;
                bones[i]=oldBones[j];
                if(bones[i].name=="head") {head=bones[i];bind=newBind[i];}
            }
            string[] names={"front_L","hind_L","front_R","hind_R"};
            for(int i=0;i<4;i++)
            {
                upper[i]=Array.Find(bones,b=>b.name==names[i]+"_upper");
                joint[i]=Array.Find(bones,b=>b.name==names[i]+"_lower");
                channels[i]=-1;
                for(int k=0;k<4;k++)
                    if(source.sharedMesh.GetBlendShapeName(k).Contains(names[i])) channels[i]=k;
                if(!joint[i] || !upper[i] || channels[i]<0) return false;
            }
            scale=animator.transform.lossyScale.x;
            return head && scale>.1f;
        }

        public void Pose(Transform pair,float speed,float response,Vector3 load)
        {
            var deform=head.localToWorldMatrix*bind*skin.transform.worldToLocalMatrix;
            cap.SetPositionAndRotation(head.position,deform.rotation*pair.rotation);
            for(int i=0;i<4;i++)
            {
                float reach=Vector3.Dot(pair.forward,joint[i].position-upper[i].position)/scale;
                bool front=(i&1)==0;
                float weight=MuscleActivation.Flex(reach,front,speed);
                // Drive through the hindquarters, brace the shoulders on a slip.
                // Scale the existing flex signal so a relaxed limb stays relaxed.
                float loading=front ? .84f+.24f*load.x+.14f*load.y :
                    .74f+.46f*load.x-.15f*load.y;
                weight=Mathf.Clamp(weight*loading*(.88f+.12f*load.z),0,100);
                contraction[i]=Mathf.Lerp(contraction[i],weight,response);
                skin.SetBlendShapeWeight(channels[i],contraction[i]);
            }
        }
    }

    readonly Racer left=new Racer(), right=new Racer();
    readonly Mesh[] parts=new Mesh[4];
    PrototypePairMotion team;
    Transform root,bridge,tie;
    Material material;
    public Vector3 LeadOrigin => bridge.position;
    public float LeadSag => Mathf.Lerp(.055f,.009f,Mathf.InverseLerp(0,7,team.travelSpeed)*(.46f+.54f*team.LeadLoad));
    int posedFrame=-1;

    public static RacingFit Attach(PrototypePairMotion motion)
    {
        if(!motion || motion.buffaloAnimators.Length!=2) return null;
        var gear=motion.GetComponent<HaggaPairEquipment>();
        if(!gear) return null;
        if(gear.Fit!=null) return gear.Fit;
        var model=Resources.Load<GameObject>("RacingSkin");
        var data=Resources.Load<TextAsset>("RacingTack");
        var shader=Resources.Load<Shader>("TackSurface");
        if(!model || !data || !shader) return null;
        var source=model.GetComponentInChildren<SkinnedMeshRenderer>(true);
        var fit=new RacingFit {root=motion.transform,team=motion};
        var a=motion.buffaloAnimators[0];
        var b=motion.buffaloAnimators[1];
        if(Vector3.Dot(b.transform.position-a.transform.position,fit.root.right)<0) (a,b)=(b,a);
        if(!source || !fit.left.Prepare(a,source) || !fit.right.Prepare(b,source))
        {
            Debug.LogWarning("Racing skin and skeleton differ. Keeping original pair.");
            return null;
        }
        using(var reader=new BinaryReader(new MemoryStream(data.bytes)))
        {
            if(reader.ReadUInt32()!=0x314d414b) return null;
            fit.material=new Material(shader);
            // Negative Blender Y is the animal on the right in Unity.
            fit.right.cap=fit.Part(reader,0,"Right halter");
            fit.left.cap=fit.Part(reader,1,"Left halter");
            fit.bridge=fit.Part(reader,2,"Timber yoke");
            fit.tie=fit.Part(reader,3,"Muzzle braid");
        }
        foreach(var r in new[]{fit.left,fit.right})
        {
            r.skin.sharedMesh=source.sharedMesh;
            r.skin.bones=r.bones;
            r.cap.localScale=Vector3.one*r.scale;
        }
        gear.Fit=fit;
        fit.Sample();
        return fit;
    }

    Transform Part(BinaryReader reader,int slot,string name)
    {
        int count=reader.ReadInt32(),indices=reader.ReadInt32();
        var points=new Vector3[count];
        var colors=new Color32[count];
        var triangles=new int[indices];
        for(int i=0;i<count;i++)
        {
            points[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            colors[i]=new Color32(reader.ReadByte(),reader.ReadByte(),reader.ReadByte(),reader.ReadByte());
        }
        for(int i=0;i<indices;i++) triangles[i]=reader.ReadUInt16();
        var mesh=parts[slot]=new Mesh {name=name,vertices=points,colors32=colors,triangles=triangles};
        mesh.RecalculateNormals();
        mesh.UploadMeshData(true);
        var obj=new GameObject(name);
        obj.transform.SetParent(root,false);
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        obj.AddComponent<MeshRenderer>().sharedMaterial=material;
        return obj.transform;
    }

    static readonly Vector3 Shoulder=new Vector3(0,.144f,-.12f);
    static readonly Vector3 Muzzle=new Vector3(.086f,-.214f,.221f);
    public void Sample()
    {
        float response=!Application.isPlaying || !team.animationRunning ? 1f :
            team.paused || posedFrame==Time.frameCount ? 0f : 1-Mathf.Exp(-Time.deltaTime*48);
        posedFrame=Time.frameCount;
        left.Pose(root,team.travelSpeed,response,team.LeftLoad);
        right.Pose(root,team.travelSpeed,response,team.RightLoad);
        Span(bridge,Shoulder,1.02f);
        Span(tie,Muzzle,.848f);
    }

    void Span(Transform obj,Vector3 offset,float width)
    {
        Vector3 a=left.cap.TransformPoint(offset);
        offset.x=-offset.x;
        Vector3 b=right.cap.TransformPoint(offset);
        var axis=b-a;
        obj.SetPositionAndRotation((a+b)*.5f,Quaternion.FromToRotation(root.right,axis)*root.rotation);
        obj.localScale=new Vector3(axis.magnitude/width,left.scale,left.scale);
    }

    public bool Aligned()
    {
        return Vector3.Distance(bridge.TransformPoint(Vector3.left*.51f),left.cap.TransformPoint(Shoulder))<.002f
            && Vector3.Distance(tie.TransformPoint(Vector3.left*.424f),left.cap.TransformPoint(Muzzle))<.002f
            && bridge.localScale.x>.6f && bridge.localScale.x<1.6f;
    }

    public void Dispose()
    {
        foreach(var mesh in parts) Release(mesh);
        Release(material);
    }
    static void Release(Object resource)
    {
        if(Application.isPlaying) Object.Destroy(resource);
        else Object.DestroyImmediate(resource);
    }
}
