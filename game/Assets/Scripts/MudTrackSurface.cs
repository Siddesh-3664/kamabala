using UnityEngine;

/// <summary>Shared analytic height for the prototype mud mesh and hoof VFX ground placement.</summary>
public static class MudTrackSurface
{
    public static float HeightAt(float worldX, float worldZ)
    {
        const float width = 8f;
        float u = Mathf.Clamp01(worldX / width + .5f);
        float rutA = Mathf.Exp(-Mathf.Pow((worldX + 1.05f) * 2.2f, 2f));
        float rutB = Mathf.Exp(-Mathf.Pow((worldX - 1.05f) * 2.2f, 2f));
        float gridX = u * 24f;
        float ripple = .012f * Mathf.Sin(worldZ * .73f + gridX * 1.9f) +
                       .009f * Mathf.Sin(worldZ * .31f - gridX * 3.1f);
        // The earthen division blends into the wet field surface. Its center
        // wanders slightly along the course and its shoulders remain shallow.
        float bankCenter = .08f * Mathf.Sin(worldZ * .21f);
        float bankWidth = .48f + .04f * Mathf.Sin(worldZ * .37f);
        float bank = Mathf.Exp(-Mathf.Pow((worldX - bankCenter) / bankWidth, 2f));
        return -.018f - .045f * (rutA + rutB) + ripple
             + bank * (.075f + .008f * Mathf.Sin(worldZ * .43f));
    }
}

public static class FieldSurface
{
    public static float HeightAt(float x, float z)
    {
        return -.34f + .035f * Mathf.Sin(x * .035f + z * .014f)
                              * Mathf.Cos(z * .027f - x * .009f);
    }
}
