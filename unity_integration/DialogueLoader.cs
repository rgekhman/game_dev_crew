using System.IO;
using UnityEngine;

namespace GameDevCrew
{
    // Option 1: offline/batch — reads a JSON file baked in ahead of time
    // by export_to_unity.py. Drop this on any GameObject and call Load().
    public class DialogueLoader : MonoBehaviour
    {
        [Tooltip("Relative to StreamingAssets, e.g. Dialogue/elenya_garrick.json")]
        public string relativePath = "Dialogue/elenya_garrick.json";

        public DialogueData Load()
        {
            string fullPath = Path.Combine(Application.streamingAssetsPath, relativePath);

            if (!File.Exists(fullPath))
            {
                Debug.LogError($"Dialogue file not found: {fullPath}");
                return null;
            }

            string json = File.ReadAllText(fullPath);
            return JsonUtility.FromJson<DialogueData>(json);
        }
    }
}
