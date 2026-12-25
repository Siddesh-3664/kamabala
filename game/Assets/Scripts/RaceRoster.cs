using UnityEngine;

/// <summary>Original, provisional team identities. Stable IDs survive name changes.</summary>
public static class RaceRoster
{
    public readonly struct Animal
    {
        public readonly string id, name, trait;
        public readonly Color hideTint;
        public Animal(string id, string name, string trait, Color hideTint)
        { this.id = id; this.name = name; this.trait = trait; this.hideTint = hideTint; }
    }

    public readonly struct Runner
    {
        public readonly string id, name, trait;
        public Runner(string id, string name, string trait)
        { this.id = id; this.name = name; this.trait = trait; }
    }

    public static readonly Animal[] Buffaloes =
    {
        new Animal("veera", "Veera", "Strong launch", new Color(.43f,.40f,.38f)),
        new Animal("kiran", "Kiran", "Steady pace", new Color(.40f,.36f,.34f)),
        new Animal("megha", "Megha", "Rhythm recovery", new Color(.46f,.43f,.42f)),
        new Animal("giri", "Giri", "Stable balance", new Color(.36f,.35f,.34f))
    };

    public static readonly Runner[] Jockeys =
    {
        new Runner("sagar", "Sagar", "Quick launch timing"),
        new Runner("deva", "Deva", "Forgiving balance")
    };

    public static TeamPace ModifiersFor(int left,int right,int jockey) => TeamPace.For(left,right,jockey);
    public static TeamPace SelectedModifiers => ModifiersFor(Left,Right,Jockey);

    const string LeftKey = "KambalaLegends.Roster.Left.v1";
    const string RightKey = "KambalaLegends.Roster.Right.v1";
    const string JockeyKey = "KambalaLegends.Roster.Jockey.v1";

    public static int Left => AnimalIndex(PlayerPrefs.GetString(LeftKey, "veera"), 0);
    public static int Right
    {
        get
        {
            int left = Left;
            int right = AnimalIndex(PlayerPrefs.GetString(RightKey, "kiran"), 1);
            return right == left ? (left + 1) % Buffaloes.Length : right;
        }
    }
    public static int Jockey => RunnerIndex(PlayerPrefs.GetString(JockeyKey, "sagar"));

    public static int AnimalIndex(string id, int fallback)
    {
        for (int i = 0; i < Buffaloes.Length; i++) if (Buffaloes[i].id == id) return i;
        return fallback;
    }

    public static int RunnerIndex(string id)
    {
        for (int i = 0; i < Jockeys.Length; i++) if (Jockeys[i].id == id) return i;
        return 0;
    }

    public static void CycleLeft()
    {
        int next = (Left + 1) % Buffaloes.Length;
        if (next == Right) next = (next + 1) % Buffaloes.Length;
        PlayerPrefs.SetString(LeftKey, Buffaloes[next].id);
        PlayerPrefs.Save();
    }

    public static void CycleRight()
    {
        int next = (Right + 1) % Buffaloes.Length;
        if (next == Left) next = (next + 1) % Buffaloes.Length;
        PlayerPrefs.SetString(RightKey, Buffaloes[next].id);
        PlayerPrefs.Save();
    }

    public static void CycleJockey()
    {
        PlayerPrefs.SetString(JockeyKey, Jockeys[(Jockey + 1) % Jockeys.Length].id);
        PlayerPrefs.Save();
    }

    public static string TeamLabel => Buffaloes[Left].name + " + " + Buffaloes[Right].name + " / " + Jockeys[Jockey].name;

    public static int Dress(PrototypePairMotion pair,int style)
    {
        if(!pair || !pair.jockeyAnimator) return 0;
        int slots=0;
        var props=new MaterialPropertyBlock();
        foreach(var skin in pair.jockeyAnimator.GetComponentsInChildren<SkinnedMeshRenderer>(true))
        {
            var materials=skin.sharedMaterials;
            for(int i=0;i<materials.Length;i++)
            {
                if(!materials[i]) continue;
                string name=materials[i].name;
                Color dye;
                if(name.Contains("Headband")) dye=style switch {
                    0 => new Color(.96f,.62f,.09f), 2 => new Color(.08f,.59f,.52f),
                    3 => new Color(.97f,.88f,.64f), 4 => new Color(.71f,.07f,.16f),
                    _ => new Color(.76f,.085f,.055f) };
                else if(name.Contains("Woven_Cloth")) dye=style switch {
                    0 => new Color(.76f,.26f,.084f), 2 => new Color(.07f,.21f,.23f),
                    3 => new Color(.14f,.33f,.51f), 4 => new Color(.46f,.07f,.12f),
                    _ => new Color(.095f,.16f,.29f) };
                else continue;
                skin.GetPropertyBlock(props,i);
                props.SetColor("_Color",dye);
                skin.SetPropertyBlock(props,i);
                slots++;
            }
        }
        return slots;
    }

    public static void ApplyVisuals(PrototypePairMotion pair)
    {
        if (!pair || pair.buffaloAnimators == null) return;
        Dress(pair,Jockey);
        TintPair(pair,Buffaloes[Left].hideTint,Buffaloes[Right].hideTint);
    }

    public static void DressRival(PrototypePairMotion pair,int index)
    {
        if (!pair || pair.buffaloAnimators == null) return;
        Dress(pair,index+2);
        if(index==0) TintPair(pair,new Color(.35f,.32f,.30f),new Color(.48f,.38f,.31f));
        else if(index==1) TintPair(pair,new Color(.47f,.46f,.43f),new Color(.36f,.35f,.34f));
        else TintPair(pair,new Color(.32f,.33f,.36f),new Color(.405f,.38f,.36f));
    }

    static void TintPair(PrototypePairMotion pair,Color left,Color right)
    {
        for (int animal = 0; animal < Mathf.Min(2, pair.buffaloAnimators.Length); animal++)
        {
            var animator = pair.buffaloAnimators[animal];
            if (!animator) continue;
            Color tint = animal==0 ? left : right;
            foreach (var renderer in animator.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var materials = renderer.sharedMaterials;
                for (int slot = 0; slot < materials.Length; slot++)
                {
                    if (!materials[slot] || !materials[slot].shader ||
                        materials[slot].shader.name != "Kambala/Buffalo Hide") continue;
                    var block = new MaterialPropertyBlock();
                    renderer.GetPropertyBlock(block, slot);
                    block.SetColor("_Color", tint);
                    renderer.SetPropertyBlock(block, slot);
                }
            }
        }
    }
}
