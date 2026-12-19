
import itertools
import sys
from pathlib import Path
import json
from datetime import datetime


# Allow running this script from the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.experiments import run_matchup
from analysis.statistics import summarise_round_robin

def save_experiment_results(
    all_results,
    summary,
    number_of_games,
    seed,
    run_type="exploratory",
):
    results_dir = PROJECT_ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().astimezone()

    filename = (
        f"round_robin_{run_type}_"
        f"{number_of_games}_per_matchup_"
        f"{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.json"
    )

    filepath = results_dir / filename

    experiment_data = {
        "metadata": {
            "experiment": "Round Robin Strategy Comparison",
            "run_type": run_type,
            "timestamp": timestamp.isoformat(),
            "seed": seed,
            "strategies": STRATEGIES,
            "number_of_matchups": len(all_results),
            "games_per_matchup": number_of_games,
            "total_games": sum(len(results) for results in all_results),
            "starting_player_balanced": True,
        },
        "game_results": all_results,
        "summary": summary,
    }

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(experiment_data, file, indent=4)

    print(f"\nExperiment results saved to: {filepath}")

    return filepath

STRATEGIES = [
    "Random",
    "Aggressive",
    "Defensive",
    "Racing",
    "Balanced",
]


def run_round_robin(number_of_games=100, seed=42, run_type="exploratory"):
    all_results = []

    matchups = list(itertools.combinations(STRATEGIES, 2))

    print("Starting round-robin experiment...")
    print(f"Strategies: {len(STRATEGIES)}")
    print(f"Matchups: {len(matchups)}")
    print(f"Games per matchup: {number_of_games}")

    for index, (strategy_a, strategy_b) in enumerate(matchups):
        print(
            f"\nRunning {strategy_a} vs {strategy_b} "
            f"({index + 1}/{len(matchups)})..."
        )

        results = run_matchup(
            strategy_a=strategy_a,
            strategy_b=strategy_b,
            number_of_games=number_of_games,
            seed=seed + index * number_of_games,
        )

        all_results.append(results)

        print(f"Completed {len(results)} games.")

    summary = summarise_round_robin(all_results)

    save_experiment_results(
    all_results=all_results,
    summary=summary,
    number_of_games=number_of_games,
    seed=seed,
    run_type=run_type,
    )

    print("\nROUND-ROBIN RESULTS")
    print("-" * 65)
    print(
        f"{'Strategy':<15}"
        f"{'Games':>10}"
        f"{'Wins':>10}"
        f"{'Win rate':>12}"
    )
    print("-" * 65)

    for strategy, stats in sorted(
        summary.items(),
        key=lambda item: item[1]["win_rate"],
        reverse=True,
    ):
        print(
            f"{strategy:<15}"
            f"{stats['games']:>10}"
            f"{stats['wins']:>10}"
            f"{stats['win_rate'] * 100:>11.2f}%"
        )

    print("\nOPPONENT-SPECIFIC WIN RATES")
    print("-" * 65)

    for strategy, stats in summary.items():
        print(f"\n{strategy}")

        for opponent, opponent_stats in sorted(
            stats["opponents"].items()
        ):
            print(
                f"  vs {opponent:<12}"
                f"{opponent_stats['wins']:>4}/"
                f"{opponent_stats['games']:<4}"
                f"{opponent_stats['win_rate'] * 100:>8.2f}%"
            )

    return all_results, summary


if __name__ == "__main__":
    run_round_robin(number_of_games=100, seed=42)
