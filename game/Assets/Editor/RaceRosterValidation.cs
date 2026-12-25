using System;
using UnityEngine;

public static class RaceRosterValidation
{
    public static void Run()
    {
        const string left = "KambalaLegends.Roster.Left.v1";
        const string right = "KambalaLegends.Roster.Right.v1";
        const string jockey = "KambalaLegends.Roster.Jockey.v1";
        bool hadLeft = PlayerPrefs.HasKey(left), hadRight = PlayerPrefs.HasKey(right), hadJockey = PlayerPrefs.HasKey(jockey);
        string oldLeft = PlayerPrefs.GetString(left), oldRight = PlayerPrefs.GetString(right), oldJockey = PlayerPrefs.GetString(jockey);
        try
        {
            PlayerPrefs.SetString(left, "veera"); PlayerPrefs.SetString(right, "kiran"); PlayerPrefs.SetString(jockey, "sagar");
            for (int i = 0; i < 12; i++)
            {
                RaceRoster.CycleLeft(); RaceRoster.CycleRight(); RaceRoster.CycleJockey();
                if (RaceRoster.Left == RaceRoster.Right) throw new Exception("Roster selected the same buffalo twice.");
            }
            if (RaceRoster.AnimalIndex("unknown", 2) != 2 || RaceRoster.RunnerIndex("unknown") != 0)
                throw new Exception("Roster ID fallback failed.");
            PlayerPrefs.SetString(left, "giri"); PlayerPrefs.SetString(right, "giri");
            if (RaceRoster.Left == RaceRoster.Right) throw new Exception("Duplicate stored buffalo ID was not repaired on load.");
            for (int a = 0; a < RaceRoster.Buffaloes.Length; a++)
            for (int b = 0; b < RaceRoster.Buffaloes.Length; b++)
            for (int runner = 0; runner < RaceRoster.Jockeys.Length; runner++)
            {
                if (a == b) continue;
                var traits = RaceRoster.ModifiersFor(a, b, runner);
                if (traits.launchAcceleration < -.3f || traits.launchAcceleration > .7f ||
                    traits.topSpeedOffset < -.3f || traits.topSpeedOffset > .3f ||
                    traits.staminaDrain < -.02f || traits.staminaDrain > .02f ||
                    traits.rhythmGain < 0f || traits.rhythmGain > .1f ||
                    traits.balancePenaltyFactor < .75f || traits.balancePenaltyFactor > 1f)
                    throw new Exception("Unbalanced roster trait at " + a + "," + b + "," + runner);
            }
            if (RaceRoster.ModifiersFor(0, 2, 0).rhythmGain <= RaceRoster.ModifiersFor(0, 1, 0).rhythmGain ||
                RaceRoster.ModifiersFor(0, 3, 1).balancePenaltyFactor >= RaceRoster.ModifiersFor(0, 1, 0).balancePenaltyFactor)
                throw new Exception("Roster trait identity failed.");
            PlayerPrefs.SetString(left, "veera"); PlayerPrefs.SetString(right, "megha");
            var prefab = Resources.Load<GameObject>("AnalyticHaggaPairCandidate");
            if (!prefab) throw new Exception("Roster review pair prefab missing.");
            var instance = UnityEngine.Object.Instantiate(prefab);
            try
            {
                var motion = instance.GetComponent<PrototypePairMotion>();
                RaceRoster.ApplyVisuals(motion);
                int tinted = 0;
                foreach (var animator in motion.buffaloAnimators)
                foreach (var renderer in animator.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                for (int slot = 0; slot < renderer.sharedMaterials.Length; slot++)
                {
                    var material = renderer.sharedMaterials[slot];
                    if (!material || material.shader.name != "Kambala/Buffalo Hide") continue;
                    var block = new MaterialPropertyBlock();
                    renderer.GetPropertyBlock(block, slot);
                    if (block.GetColor("_Color").a > 0f) tinted++;
                }
                if (tinted < 2) throw new Exception("Selected buffalo hide tints did not reach both meshes.");
            }
            finally { UnityEngine.Object.DestroyImmediate(instance); }
            Debug.Log("RACE_ROSTER_VALIDATION=PASS; cycles=12; duplicate=REPAIRED; stableIdFallback=PASS");
        }
        finally
        {
            if (hadLeft) PlayerPrefs.SetString(left, oldLeft); else PlayerPrefs.DeleteKey(left);
            if (hadRight) PlayerPrefs.SetString(right, oldRight); else PlayerPrefs.DeleteKey(right);
            if (hadJockey) PlayerPrefs.SetString(jockey, oldJockey); else PlayerPrefs.DeleteKey(jockey);
            PlayerPrefs.Save();
        }
    }
}
