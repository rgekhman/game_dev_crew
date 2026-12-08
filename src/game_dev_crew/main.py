"""
Run the crew once from the command line:
    python -m game_dev_crew.main
"""
from dotenv import load_dotenv

from game_dev_crew.crew import GameDevCrew

load_dotenv()


def run() -> None:
    inputs = {
        "character_a": "Elenya",
        "character_b": "Garrick",
        "topic": "the fall of the old capital",
    }
    result = GameDevCrew().crew().kickoff(inputs=inputs)
    print("\n=== CREW OUTPUT ===\n")
    print(result)


if __name__ == "__main__":
    run()
