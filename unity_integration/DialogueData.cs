using System;
using System.Collections.Generic;

namespace GameDevCrew
{
    // Matches the JSON shape written by export_to_unity.py / server.py
    [Serializable]
    public class DialogueLine
    {
        public string speaker;
        public string text;
    }

    [Serializable]
    public class DialogueData
    {
        public string character_a;
        public string character_b;
        public string topic;
        public List<DialogueLine> lines;
        public string raw_output;
    }
}
