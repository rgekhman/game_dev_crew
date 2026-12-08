using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

namespace GameDevCrew
{
    // Option 2: live/runtime — calls the FastAPI server (server.py) during
    // play. A crew kickoff can take several seconds, so always call this
    // from a coroutine and show a loading state; never block a frame on it.
    public class DialogueClient : MonoBehaviour
    {
        [Tooltip("Base URL of the running server.py instance")]
        public string serverUrl = "http://localhost:8000";

        [Serializable]
        private class DialogueRequestPayload
        {
            public string character_a;
            public string character_b;
            public string topic;
        }

        [Serializable]
        private class DialogueResponsePayload
        {
            public string text;
        }

        public IEnumerator RequestDialogue(
            string characterA,
            string characterB,
            string topic,
            Action<string> onSuccess,
            Action<string> onError)
        {
            var payload = new DialogueRequestPayload
            {
                character_a = characterA,
                character_b = characterB,
                topic = topic,
            };
            string json = JsonUtility.ToJson(payload);

            using var req = new UnityWebRequest($"{serverUrl}/generate_dialogue", "POST");
            byte[] bodyRaw = Encoding.UTF8.GetBytes(json);
            req.uploadHandler = new UploadHandlerRaw(bodyRaw);
            req.downloadHandler = new DownloadHandlerBuffer();
            req.SetRequestHeader("Content-Type", "application/json");

            yield return req.SendWebRequest();

            if (req.result != UnityWebRequest.Result.Success)
            {
                onError?.Invoke(req.error);
                yield break;
            }

            var response = JsonUtility.FromJson<DialogueResponsePayload>(req.downloadHandler.text);
            onSuccess?.Invoke(response.text);
        }
    }
}
