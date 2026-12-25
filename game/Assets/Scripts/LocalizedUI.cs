using System.Collections.Generic;
using UnityEngine;

/// <summary>Draws shaped Kannada labels prepared from Noto Sans Kannada.</summary>
public static class LocalizedUI
{
    const string Key = "KambalaLegends.Language.v1";
    static readonly Dictionary<int, Texture2D> textures = new Dictionary<int, Texture2D>();
    public static bool Kannada => PlayerPrefs.GetInt(Key, 0) == 1;
    public static void ToggleLanguage()
    {
        PlayerPrefs.SetInt(Key, Kannada ? 0 : 1);
        PlayerPrefs.Save();
    }

    static Texture2D LabelTexture(string text)
    {
        if (!Kannada) return null;
        int index = KannadaLabels.Index(text);
        if (index < 0) return null;
        if (!textures.TryGetValue(index, out var texture))
        {
            texture = Resources.Load<Texture2D>("Localization/kn/" + index);
            textures[index] = texture;
        }
        return texture;
    }

    public static bool Button(Rect rect, string text, GUIStyle style = null)
    {
        var texture = LabelTexture(text);
        if (!texture) return style == null ? GUI.Button(rect, text) : GUI.Button(rect, text, style);
        bool pressed = GUI.Button(rect, GUIContent.none, style ?? GUI.skin.button);
        DrawLabel(rect, texture);
        return pressed;
    }

    public static void Label(Rect rect, string text, GUIStyle style)
    {
        var texture = LabelTexture(text);
        if (texture) DrawLabel(rect, texture); else GUI.Label(rect, text, style);
    }

    public static void Box(Rect rect, string text, GUIStyle style)
    {
        var texture = LabelTexture(text);
        if (!texture) { GUI.Box(rect, text, style); return; }
        GUI.Box(rect, GUIContent.none, style);
        DrawLabel(rect, texture);
    }

    public static bool Toggle(Rect rect, bool value, string text, GUIStyle style)
    {
        var texture = LabelTexture(text);
        if (!texture) return GUI.Toggle(rect, value, text, style);
        bool result = GUI.Toggle(rect, value, GUIContent.none, style);
        rect.x += 24f; rect.width -= 24f;
        DrawLabel(rect, texture);
        return result;
    }

    static void DrawLabel(Rect rect, Texture2D texture)
    {
        rect.x += 5f; rect.width = Mathf.Max(1f, rect.width - 10f);
        rect.y += 3f; rect.height = Mathf.Max(1f, rect.height - 6f);
        GUI.DrawTexture(rect, texture, ScaleMode.ScaleToFit, true);
    }
}
