import math
from statistics import NormalDist

def calculate_win_rate(wins, total_games):
    """
    Calculate the proportion of games won.

    Args:
        wins: Number of games won.
        total_games: Total number of games played.

    Returns:
        Win rate as a proportion between 0 and 1.
    """
    if not isinstance(wins, int) or isinstance(wins, bool):
        raise ValueError("wins must be an integer")

    if not isinstance(total_games, int) or isinstance(total_games, bool):
        raise ValueError("total_games must be an integer")

    if total_games <= 0:
        raise ValueError("total_games must be positive")

    if wins < 0 or wins > total_games:
        raise ValueError("wins must be between 0 and total_games")

    return wins / total_games


def calculate_wilson_interval(wins, total_games, confidence=0.95):
    """
    Calculate the Wilson confidence interval for a win proportion.

    Args:
        wins: Number of games won.
        total_games: Total number of games played.
        confidence: Confidence level (default 0.95 for 95%).

    Returns:
        A tuple containing (lower_bound, upper_bound).
    """
    if not isinstance(wins, int) or isinstance(wins, bool):
        raise ValueError("wins must be an integer")

    if not isinstance(total_games, int) or isinstance(total_games, bool):
        raise ValueError("total_games must be an integer")

    if total_games <= 0:
        raise ValueError("total_games must be positive")

    if wins < 0 or wins > total_games:
        raise ValueError("wins must be between 0 and total_games")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not math.isfinite(confidence)
        or not 0 < confidence < 1
    ):
        raise ValueError("confidence must be between 0 and 1")

    p_hat = wins / total_games
    n = total_games

    # Critical z-value for the requested two-sided confidence level.
    alpha = 1 - confidence
    z = NormalDist().inv_cdf(1 - alpha / 2)

    denominator = 1 + (z**2 / n)

    center = (
        p_hat + (z**2 / (2 * n))
    ) / denominator

    margin = (
        z * math.sqrt(
            (p_hat * (1 - p_hat) / n)
            + (z**2 / (4 * n**2))
        )
    ) / denominator

    lower_bound = center - margin
    upper_bound = center + margin

    return lower_bound, upper_bound


def summarise_matchup(results):
    """
    Summarise the results of a matchup between two strategies.

    Uses player identities to correctly handle self-play.
    """
    if not isinstance(results, list) or not results:
        raise ValueError("results must be a non-empty list")

    if not all(isinstance(result, dict) for result in results):
        raise ValueError("Each result must be a dictionary")

    strategy_a = results[0].get("strategy_a")
    strategy_b = results[0].get("strategy_b")

    if not strategy_a or not strategy_b:
        raise ValueError("Each result must identify both strategies")

    wins_a = 0
    wins_b = 0

    for result in results:
        if (
            result.get("strategy_a") != strategy_a
            or result.get("strategy_b") != strategy_b
        ):
            raise ValueError("All results must belong to the same matchup")

        strategy_a_player = result.get("strategy_a_player")
        winner_player = result.get("winner_player")

        if strategy_a_player not in (1, 2):
            raise ValueError("strategy_a_player must be 1 or 2")

        if winner_player not in (1, 2):
            raise ValueError("winner_player must be 1 or 2")

        if winner_player == strategy_a_player:
            wins_a += 1
        else:
            wins_b += 1

    total_games = len(results)

    rate_a = calculate_win_rate(wins_a, total_games)
    rate_b = calculate_win_rate(wins_b, total_games)

    interval_a = calculate_wilson_interval(wins_a, total_games)
    interval_b = calculate_wilson_interval(wins_b, total_games)

    return {
        "strategy_a": strategy_a,
        "strategy_b": strategy_b,
        "total_games": total_games,
        "strategy_a_wins": wins_a,
        "strategy_b_wins": wins_b,
        "strategy_a_win_rate": rate_a,
        "strategy_b_win_rate": rate_b,
        "strategy_a_wilson_interval": interval_a,
        "strategy_b_wilson_interval": interval_b,
    }

def summarise_round_robin(matchups):
    if not isinstance(matchups, list) or len(matchups) != 10:
        raise ValueError("Expected results for all 10 matchups.")

    strategy_names = {
        "Random",
        "Aggressive",
        "Defensive",
        "Racing",
        "Balanced",
    }

    strategy_stats = {
        name: {
            "games": 0,
            "wins": 0,
            "opponents": {}
        }
        for name in strategy_names
    }

    seen_matchups = set()

    for results in matchups:
        if not isinstance(results, list) or not results:
            raise ValueError("Each matchup must contain game results.")

        first = results[0]
        strategy_a = first.get("strategy_a")
        strategy_b = first.get("strategy_b")

        if strategy_a not in strategy_names or strategy_b not in strategy_names:
            raise ValueError("Unknown strategy.")

        if strategy_a == strategy_b:
            raise ValueError("Self-play is not part of the round robin.")

        matchup_key = frozenset({strategy_a, strategy_b})

        if matchup_key in seen_matchups:
            raise ValueError("Duplicate matchup.")

        seen_matchups.add(matchup_key)

        for result in results:
            if (
                result.get("strategy_a") != strategy_a
                or result.get("strategy_b") != strategy_b
            ):
                raise ValueError("Mixed strategies within a matchup.")

            strategy_a_player = result.get("strategy_a_player")
            winner_player = result.get("winner_player")

            if strategy_a_player not in (1, 2):
                raise ValueError("Invalid strategy_a_player.")

            if winner_player not in (1, 2):
                raise ValueError("Invalid winner_player.")

            if winner_player == strategy_a_player:
                winner = strategy_a
            else:
                winner = strategy_b

            for strategy, opponent in (
                (strategy_a, strategy_b),
                (strategy_b, strategy_a),
            ):
                stats = strategy_stats[strategy]
                stats["games"] += 1

                if opponent not in stats["opponents"]:
                    stats["opponents"][opponent] = {
                        "games": 0,
                        "wins": 0,
                    }

                stats["opponents"][opponent]["games"] += 1

                if winner == strategy:
                    stats["wins"] += 1
                    stats["opponents"][opponent]["wins"] += 1

    if len(seen_matchups) != 10:
        raise ValueError("Not all ten unique matchups were provided.")

    for strategy, stats in strategy_stats.items():
        stats["win_rate"] = calculate_win_rate(
            stats["wins"], stats["games"]
        )

        stats["wilson_interval"] = calculate_wilson_interval(
            stats["wins"], stats["games"]
        )

        for opponent, opponent_stats in stats["opponents"].items():
            opponent_stats["win_rate"] = calculate_win_rate(
                opponent_stats["wins"],
                opponent_stats["games"]
            )

            opponent_stats["wilson_interval"] = calculate_wilson_interval(
                opponent_stats["wins"],
                opponent_stats["games"]
            )

    return strategy_stats

