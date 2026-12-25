using System.IO;
using System.Reflection;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class CourseEdgeReview
{
    public static void Render()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var host = new GameObject("Course review").AddComponent<PrototypeRace>();
        var flags = BindingFlags.Instance | BindingFlags.NonPublic;
        typeof(PrototypeRace).GetMethod("BuildTrack", flags).Invoke(host, null);
        var pair = (Transform)typeof(PrototypeRace).GetMethod("BuildPair", flags).Invoke(host, new object[] { "Review pair", -2.1f });
        pair.position = new Vector3(-2.1f, 0f, 30f);
        var camera = new GameObject("Review camera").AddComponent<Camera>();
        camera.fieldOfView = 48f;
        camera.transform.position = pair.position + new Vector3(-3.5f, 3.6f, -6.2f);
        camera.transform.LookAt(pair.position + new Vector3(0f, 1.1f, 3.8f));
        var target = new RenderTexture(1280, 720, 24);
        camera.targetTexture = target;
        camera.Render();
        RenderTexture.active = target;
        var image = new Texture2D(1280, 720, TextureFormat.RGB24, false);
        image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
        image.Apply();
        string output = Path.GetFullPath(Path.Combine(Application.dataPath, "../../evidence/S06/course-spectator-review.png"));
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        File.WriteAllBytes(output, image.EncodeToPNG());
        RenderTexture.active = null;
        camera.targetTexture = null;
        Object.DestroyImmediate(image);
        Object.DestroyImmediate(target);
        EditorSceneManager.CloseScene(scene, true);
        Debug.Log("COURSE_EDGE_REVIEW=PASS; output=" + output);
    }
}
