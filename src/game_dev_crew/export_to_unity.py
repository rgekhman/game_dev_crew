"""
Option 1 — offline/batch generation.

Runs the crew and writes engine-ready JSON into output/, which you then
copy (or symlink) into your Unity project's Assets/StreamingAssets folder.
No server, no runtime dependency on Python — Unity just reads the JSON file.

    python -m game_dev_crew.export_to_unity --a Elenya --b Garrick --topic "the fall of the old capital"
"""
import argparse
import json
import os
import re

from dotenv import load_dotenv

from game_dev_crew.crew import GameDevCrew

load_dotenv()

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "output")


def parse_dialogue(raw_text: str, character_a: str, character_b: str) -> list[dict]:
    """Very simple line parser: expects 'Name: line' per row.
    Swap this for structured output (Pydantic output_json on the Task)
    once you've locked down the format you want from the writer agent.
    """
    lines = []
    for row in raw_text.splitlines():
        row = row.strip()
        match = re.match(r"^(.+?):\s*(.+)$", row)
        if match and match.group(1).strip() in (character_a, character_b):
            lines.append({"speaker": match.group(1).strip(), "text": match.group(2).strip()})
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--a", dest="character_a", default="Elenya")
    parser.add_argument("--b", dest="character_b", default="Garrick")
    parser.add_argument("--topic", default="the fall of the old capital")
    parser.add_argument(
        "--out",
        default=None,
        help="Output JSON path (defaults to output/<a>_<b>.json)",
    )
    args = parser.parse_args()

    result = GameDevCrew().crew().kickoff(
        inputs={
            "character_a": args.character_a,
            "character_b": args.character_b,
            "topic": args.topic,
        }
    )

    raw_text = str(result)
    data = {
        "character_a": args.character_a,
        "character_b": args.character_b,
        "topic": args.topic,
        "lines": parse_dialogue(raw_text, args.character_a, args.character_b),
        "raw_output": raw_text,  # keep the raw text too, for debugging/QA
    }

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = args.out or os.path.join(
        OUTPUT_DIR, f"{args.character_a}_{args.character_b}.json".lower()
    )
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
