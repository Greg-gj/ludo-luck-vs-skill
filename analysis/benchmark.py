
import sys
import time
from src.simulation import play_game
from itertools import combinations

STRATEGY_NAMES = [
    "Random",
    "Aggressive",
    "Defensive",
    "Racing",
    "Balanced",
]

MATCHUPS = list(combinations(STRATEGY_NAMES, 2))

# print(MATCHUPS)
# print("Total matchups:", len(MATCHUPS))

def benchmark_matchup(
    player1_strategy: str,
    player2_strategy: str,
    number_of_games: int,
    seed: int,
):
    start_time = time.perf_counter()
    last_update = start_time

    for i in range(number_of_games):
        play_game(
            player1_strategy,
            player2_strategy,
            seed=seed + i,
        )

        current_time = time.perf_counter()

        if current_time - last_update >= 0.5 or i == number_of_games - 1:
            completed = i + 1
            elapsed = current_time - start_time
            progress = completed / number_of_games

            bar_width = 30
            filled = int(bar_width * progress)
            bar = "#" * filled + "-" * (bar_width - filled)

            speed = completed / elapsed
            eta = (number_of_games - completed) / speed

            sys.stdout.write(
                f"\r[{bar}] {progress * 100:6.2f}% "
                f"| {completed:,}/{number_of_games:,} "
                f"| {speed:.1f} games/s "
                f"| ETA: {eta:.1f}s"
            )
            sys.stdout.flush()
            last_update = current_time

    elapsed = time.perf_counter() - start_time
    speed = number_of_games / elapsed

    print()
    return elapsed, speed


def run_all_benchmarks(number_of_games: int = 10000):
    results = []

    for index, (strategy1, strategy2) in enumerate(MATCHUPS):
        print(f"\nBenchmarking: {strategy1} vs {strategy2}")

        elapsed, speed = benchmark_matchup(
            strategy1,
            strategy2,
            number_of_games,
            seed=42 + index * number_of_games,
        )

        results.append({
            "matchup": f"{strategy1} vs {strategy2}",
            "games": number_of_games,
            "seconds": elapsed,
            "games_per_second": speed,
        })

    print("\n========== BENCHMARK SUMMARY ==========")

    for result in results:
        print(
            f"{result['matchup']:<25} "
            f"{result['games_per_second']:>8.2f} games/s "
            f"({result['seconds']:.2f}s)"
        )

if __name__ == "__main__":
    run_all_benchmarks(10000)
