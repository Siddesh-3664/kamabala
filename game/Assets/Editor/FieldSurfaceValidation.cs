using UnityEngine;

public static class FieldSurfaceValidation
{
    public static void Run()
    {
        for (int z = 0; z <= 150; z++)
        {
            float center = MudTrackSurface.HeightAt(0, z);
            float shoulder = MudTrackSurface.HeightAt(.6f, z);
            if (center <= shoulder || center - shoulder > .12f)
                throw new System.Exception($"Invalid shallow center bank at {z}m.");
            for (int x = -20; x <= 20; x++)
            {
                float a = MudTrackSurface.HeightAt(x * .2f, z);
                float b = MudTrackSurface.HeightAt(x * .2f + .01f, z);
                if (float.IsNaN(a) || Mathf.Abs(a - b) > .015f)
                    throw new System.Exception($"Discontinuous mud surface at {x}, {z}.");
            }
        }
        Debug.Log("FIELD_SURFACE_VALIDATION=PASS; samples=6192; centerBank=shallow; continuity=PASS");
    }
}
