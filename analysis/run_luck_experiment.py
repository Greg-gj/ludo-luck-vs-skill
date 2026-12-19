"""Run the dedicated dice-luck experiment and stream results to JSON."""

import json
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.experiments import run_matchup
from analysis.luck_analysis import summarise_luck_results, combine_luck_summaries


MATCHUPS = [
    ("Balanced", "Random"),
    ("Balanced", "Balanced"),
]


def run_luck_experiment(number_of_games=10000, seed=20261219, run_type="exploratory"):
    if (
        not isinstance(number_of_games, int)
        or isinstance(number_of_games, bool)
        or number_of_games <= 0
        or number_of_games % 4 != 0
    ):
        raise ValueError("number_of_games must be a positive integer divisible by 4")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")

    timestamp = datetime.now().astimezone()
    results_dir = PROJECT_ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    filename = (
        f"dice_luck_{run_type}_{number_of_games}_per_matchup_"
        f"{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.json"
    )
    filepath = results_dir / filename
    temporary_path = filepath.with_suffix(filepath.suffix + ".tmp")

    metadata = {
        "experiment": "Dice Luck and Strategy Outcomes",
        "run_type": run_type,
        "timestamp": timestamp.isoformat(),
        "seed": seed,
        "matchups": [list(pair) for pair in MATCHUPS],
        "games_per_matchup": number_of_games,
        "total_games": number_of_games * len(MATCHUPS),
        "starting_player_balanced": True,
        "luck_measures": {
            "raw": "six frequency = total sixes / total dice rolls",
            "situational": [
                "legal move options per roll",
                "capture opportunities per roll",
                "finish opportunities per roll",
                "safe-square opportunities per roll",
                "base-release opportunities per roll",
                "opportunity utilization rates",
            ],
            "third_sixes": "forfeited third consecutive sixes recorded separately",
        },
    }

    summaries = {}
    chunk_size = 1000
    print("Starting dice-luck experiment", flush=True)
    print(f"Games per matchup: {number_of_games:,}", flush=True)
    print(f"Total games: {number_of_games * len(MATCHUPS):,}", flush=True)
    print(f"Processing in batches of {chunk_size:,} games to limit memory use.", flush=True)

    # Stream individual game records in batches. This avoids retaining tens
    # of thousands of Python dictionaries in memory during larger runs.
    with open(temporary_path, "w", encoding="utf-8") as file:
        file.write('{"metadata":')
        json.dump(metadata, file)
        file.write(',"game_results":{')

        for matchup_index, (strategy_a, strategy_b) in enumerate(MATCHUPS):
            matchup_name = f"{strategy_a} vs {strategy_b}"
            print(f"\nRunning {matchup_name} ({matchup_index + 1}/{len(MATCHUPS)})", flush=True)
            if matchup_index:
                file.write(",")
            json.dump(matchup_name, file)
            file.write(": [")

            batch_summaries = []
            first_record = True
            completed = 0
            while completed < number_of_games:
                batch_count = min(chunk_size, number_of_games - completed)
                results = run_matchup(
                    strategy_a=strategy_a,
                    strategy_b=strategy_b,
                    number_of_games=batch_count,
                    seed=seed + matchup_index * number_of_games + completed,
                )
                batch_summaries.append(summarise_luck_results(results))

                for result in results:
                    if not first_record:
                        file.write(",")
                    json.dump(result, file)
                    first_record = False

                completed += len(results)
                file.flush()
                print(f"  saved {completed:,}/{number_of_games:,} games", flush=True)
                del results

            file.write("]")
            summaries[matchup_name] = combine_luck_summaries(batch_summaries)

        file.write('},"summary":')
        json.dump(summaries, file, indent=2)
        file.write("}")

    temporary_path.replace(filepath)
    print(f"\nSaved dice-luck results to: {filepath}", flush=True)
    return summaries, filepath


if __name__ == "__main__":
    run_luck_experiment(number_of_games=10000, seed=20261219)
