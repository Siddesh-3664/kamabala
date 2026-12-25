using System;
using System.Globalization;
class ImpactTests
{
    static void Main()
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        for(int p=0;p<=10;p++)
        {
            float prior=0,peak=0;
            for(int i=0;i<=100;i++)
            {
                var w=new HoofWave(i*.01f,p*.1f);
                if(w.Radius<prior || w.Height<0 || w.Height>.27f || (i==100 && w.Height>.00001f))
                    throw new Exception("unbounded wave");
                peak=Math.Max(peak,w.Height);
                prior=w.Radius;
                if(p==10 && i%10==0)Console.WriteLine($"{i} {w.Radius:F5} {w.Height:F5} {w.Trail:F5}");
            }
            if(Math.Abs(peak-(.025f+.21f*p*.1f))>.002f)throw new Exception("peak");
        }
        for(int i=0;i<=100;i++)
        {
            float r=(i-50)*.01f;
            float front=MuscleActivation.Flex(r,true,10);
            if(front<0 || front>100 || front!=MuscleActivation.Flex(-r,false,10) ||
                front<MuscleActivation.Flex(r,true,0)) throw new Exception("flex");
        }
        Console.WriteLine("PASS wave profile and muscle activation");
    }
}

