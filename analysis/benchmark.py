
import sys
import time

from src.simulation import play_game


def benchmark_simulations(number_of_games: int, seed: int = 42):
    start_time = time.perf_counter()
    last_update = start_time

    for i in range(number_of_games):
        play_game(
            "Random",
            "Random",
            seed=seed + i,
        )

        current_time = time.perf_counter()

        # Update the progress bar every half second.
        if current_time - last_update >= 0.5 or i == number_of_games - 1:
            completed = i + 1
            elapsed_time = current_time - start_time

            progress = completed / number_of_games
            bar_width = 30
            filled = int(bar_width * progress)

            bar = "#" * filled + "-" * (bar_width - filled)

            games_per_second = completed / elapsed_time
            remaining_games = number_of_games - completed

            if games_per_second > 0:
                eta = remaining_games / games_per_second
            else:
                eta = 0

            sys.stdout.write(
                f"\rProgress: [{bar}] "
                f"{progress * 100:6.2f}% | "
                f"{completed:,}/{number_of_games:,} games | "
                f"Elapsed: {elapsed_time:.1f}s | "
                f"ETA: {eta:.1f}s"
            )

            sys.stdout.flush()
            last_update = current_time

    end_time = time.perf_counter()
    elapsed_time = end_time - start_time

    games_per_second = number_of_games / elapsed_time

    print("\n\nBenchmark complete!")
    print(f"Games simulated: {number_of_games:,}")
    print(f"Time taken: {elapsed_time:.2f} seconds")
    print(f"Games per second: {games_per_second:.2f}")


if __name__ == "__main__":
    benchmark_simulations(10000)
