using System.IO;
using UnityEngine;

/// <summary>One shared mesh and two shared materials for the rail enclosures and crowd.</summary>
public sealed class RailPavilion : MonoBehaviour
{
    Mesh geometry;
    Material canopy;
    public Material Fabric { get; private set; }
    static readonly int Passing = Shader.PropertyToID("_Passing");
    static readonly int Night = Shader.PropertyToID("_EventNight");

    public void Initialize(Material source)
    {
        var data=Resources.Load<TextAsset>("RailPavilion");
        var shader=Resources.Load<Shader>("Marquee");
        if(!data || !shader || !source) throw new InvalidDataException("Missing spectator enclosure resources.");
        using var input=new BinaryReader(new MemoryStream(data.bytes));
        if(input.ReadUInt32()!=0x31564150) throw new InvalidDataException("Pavilion format mismatch.");
        int count=input.ReadInt32(), n=input.ReadInt32();
        if(count<=0 || count>5000 || n<=0 || n>15000 || n%3!=0 || input.BaseStream.Length!=12+count*16+n*2)
            throw new InvalidDataException("Invalid pavilion dimensions.");
        var points=new Vector3[count];
        var tint=new Color32[count];
        var indices=new int[n];
        for(int i=0;i<count;i++)
        {
            points[i]=new Vector3(input.ReadSingle(),input.ReadSingle(),input.ReadSingle());
            tint[i]=new Color32(input.ReadByte(),input.ReadByte(),input.ReadByte(),input.ReadByte());
        }
        for(int i=0;i<n;i++) indices[i]=input.ReadUInt16();
        geometry=new Mesh {name="Scalloped canopy and lanterns",vertices=points,colors32=tint,triangles=indices};
        geometry.RecalculateNormals();
        geometry.UploadMeshData(true);
        canopy=new Material(shader){enableInstancing=true};
        Fabric=new Material(source){enableInstancing=true};
    }

    public void Place(int side,float station)
    {
        var panel=new GameObject("Covered rail");
        panel.transform.SetParent(transform,false);
        panel.transform.localPosition=new Vector3(side*7.82f,0,station);
        panel.transform.localRotation=Quaternion.Euler(0,side<0 ? 180 : 0,0);
        panel.AddComponent<MeshFilter>().sharedMesh=geometry;
        panel.AddComponent<MeshRenderer>().sharedMaterial=canopy;
    }

    public void Lighting(bool night)
    {
        canopy.SetFloat(Night,night ? 1 : 0);
        Fabric.SetFloat(Night,night ? 1 : 0);
    }

    public void React(float playerZ,float rivalZ,float energy)
    {
        Fabric.SetVector(Passing,new Vector4(playerZ,rivalZ,energy,0));
    }

    void OnDestroy()
    {
        Release(geometry); Release(canopy); Release(Fabric);
    }
    static void Release(Object obj)
    {
        if(!obj) return;
        if(Application.isPlaying) Destroy(obj); else DestroyImmediate(obj);
    }
}
