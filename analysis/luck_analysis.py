"""Analysis helpers for the raw and situational dice-luck measures."""

from analysis.statistics import calculate_win_rate, calculate_wilson_interval

SITUATIONAL_METRICS = (
    "capture_opportunities",
    "finish_opportunities",
    "safe_square_opportunities",
    "base_release_opportunities",
    "legal_move_options",
)


def _safe_rate(numerator, denominator):
    return numerator / denominator if denominator else None


def _side_summary(results, side):
    wins = 0
    total_rolls = 0
    total_sixes = 0
    totals = {
        "rolls_with_legal_moves": 0,
        "legal_move_options": 0,
        "capture_opportunities": 0,
        "finish_opportunities": 0,
        "safe_square_opportunities": 0,
        "base_release_opportunities": 0,
        "forfeited_third_sixes": 0,
        "capture_opportunities_taken": 0,
        "finish_opportunities_taken": 0,
        "safe_square_moves_taken": 0,
        "base_releases_taken": 0,
    }

    for game in results:
        if game["winner_player"] == game["strategy_a_player"]:
            a_won = True
        else:
            a_won = False
        if (side == "a" and a_won) or (side == "b" and not a_won):
            wins += 1

        total_rolls += game[f"strategy_{side}_rolls"]
        total_sixes += game[f"strategy_{side}_sixes"]
        for key in totals:
            totals[key] += game[f"strategy_{side}_{key}"]

    totals["rolls"] = total_rolls
    totals["sixes"] = total_sixes

    summary = {
        "games": len(results),
        "wins": wins,
        "win_rate": calculate_win_rate(wins, len(results)),
        "total_rolls": total_rolls,
        "total_sixes": total_sixes,
        "six_frequency": _safe_rate(total_sixes, total_rolls),
        "rolls_with_legal_moves": totals["rolls_with_legal_moves"],
        "rolls_with_legal_moves_per_roll": _safe_rate(
            totals["rolls_with_legal_moves"], total_rolls
        ),
        "average_legal_move_options_per_roll": _safe_rate(
            totals["legal_move_options"], total_rolls
        ),
        "forfeited_third_sixes": totals["forfeited_third_sixes"],
        "counts": totals.copy(),
    }

    for metric in SITUATIONAL_METRICS:
        opportunity_count = totals[metric]
        summary[f"{metric}_per_roll"] = _safe_rate(
            opportunity_count, total_rolls
        )

    for opportunity, taken in (
        ("capture_opportunities", "capture_opportunities_taken"),
        ("finish_opportunities", "finish_opportunities_taken"),
        ("safe_square_opportunities", "safe_square_moves_taken"),
        ("base_release_opportunities", "base_releases_taken"),
    ):
        summary[f"{opportunity}_utilization"] = _safe_rate(
            totals[taken], totals[opportunity]
        )

    return summary


def summarise_luck_results(results):
    """Summarise dice-luck indicators and compare them with game outcomes.

    Rates are pooled counts divided by pooled dice rolls, so games with
    different lengths are not treated as though they had equal roll counts.
    Lower-rate comparisons are descriptive associations, not causal effects.
    """
    if not isinstance(results, list) or not results:
        raise ValueError("results must be a non-empty list")

    required = {
        "strategy_a", "strategy_b", "strategy_a_player", "winner_player",
        "strategy_a_rolls", "strategy_b_rolls", "strategy_a_sixes",
        "strategy_b_sixes",
    }
    for game in results:
        if not isinstance(game, dict) or not required.issubset(game):
            raise ValueError("Each game result is missing required fields")
        for side in ("a", "b"):
            for key in (
                "rolls_with_legal_moves", "legal_move_options",
                "capture_opportunities", "finish_opportunities",
                "safe_square_opportunities", "base_release_opportunities",
                "forfeited_third_sixes", "capture_opportunities_taken",
                "finish_opportunities_taken", "safe_square_moves_taken",
                "base_releases_taken",
            ):
                if f"strategy_{side}_{key}" not in game:
                    raise ValueError("Each game result must include situational metrics")

    strategy_a = results[0]["strategy_a"]
    strategy_b = results[0]["strategy_b"]
    if any(
        game["strategy_a"] != strategy_a or game["strategy_b"] != strategy_b
        for game in results
    ):
        raise ValueError("All results must belong to the same matchup")

    summaries = {
        "strategy_a": _side_summary(results, "a"),
        "strategy_b": _side_summary(results, "b"),
    }

    comparison_metrics = {"six_frequency": "six_frequency"}
    comparison_metrics.update({
        metric: f"{metric}_per_roll" for metric in SITUATIONAL_METRICS
    })
    comparisons = {}

    for label, summary_key in comparison_metrics.items():
        a_lower = a_lower_wins = b_lower = b_lower_wins = ties = 0
        for game in results:
            rolls_a = game["strategy_a_rolls"]
            rolls_b = game["strategy_b_rolls"]
            if label == "six_frequency":
                numerator = "sixes"
            else:
                numerator = label
            value_a = _safe_rate(game[f"strategy_a_{numerator}"], rolls_a)
            value_b = _safe_rate(game[f"strategy_b_{numerator}"], rolls_b)

            a_won = game["winner_player"] == game["strategy_a_player"]
            if value_a < value_b:
                a_lower += 1
                a_lower_wins += int(a_won)
            elif value_b < value_a:
                b_lower += 1
                b_lower_wins += int(not a_won)
            else:
                ties += 1

        comparisons[label] = {
            "strategy_a_lower_games": a_lower,
            "strategy_a_wins_when_lower": a_lower_wins,
            "strategy_a_win_rate_when_lower": _safe_rate(a_lower_wins, a_lower),
            "strategy_a_wilson_interval_when_lower": (
                calculate_wilson_interval(a_lower_wins, a_lower) if a_lower else None
            ),
            "strategy_b_lower_games": b_lower,
            "strategy_b_wins_when_lower": b_lower_wins,
            "strategy_b_win_rate_when_lower": _safe_rate(b_lower_wins, b_lower),
            "strategy_b_wilson_interval_when_lower": (
                calculate_wilson_interval(b_lower_wins, b_lower) if b_lower else None
            ),
            "equal_rate_games": ties,
        }

    return {
        "strategy_a": strategy_a,
        "strategy_b": strategy_b,
        "total_games": len(results),
        "strategy_a_summary": summaries["strategy_a"],
        "strategy_b_summary": summaries["strategy_b"],
        "lower_luck_rate_outcome_comparisons": comparisons,
    }


def combine_luck_summaries(batch_summaries):
    """Combine independently summarised batches without retaining all games."""
    if not batch_summaries:
        raise ValueError("batch_summaries must not be empty")

    strategy_a = batch_summaries[0]["strategy_a"]
    strategy_b = batch_summaries[0]["strategy_b"]
    for batch in batch_summaries:
        if batch["strategy_a"] != strategy_a or batch["strategy_b"] != strategy_b:
            raise ValueError("All batches must belong to the same matchup")

    combined_sides = {}
    for side in ("strategy_a", "strategy_b"):
        games = sum(batch[side + "_summary"]["games"] for batch in batch_summaries)
        wins = sum(batch[side + "_summary"]["wins"] for batch in batch_summaries)
        totals = {
            key: sum(
                batch[side + "_summary"]["counts"][key]
                for batch in batch_summaries
            )
            for key in batch_summaries[0][side + "_summary"]["counts"]
        }
        total_rolls = totals["rolls"]
        summary = {
            "games": games,
            "wins": wins,
            "win_rate": calculate_win_rate(wins, games),
            "total_rolls": total_rolls,
            "total_sixes": totals["sixes"],
            "six_frequency": _safe_rate(totals["sixes"], total_rolls),
            "rolls_with_legal_moves": totals["rolls_with_legal_moves"],
            "rolls_with_legal_moves_per_roll": _safe_rate(
                totals["rolls_with_legal_moves"], total_rolls
            ),
            "average_legal_move_options_per_roll": _safe_rate(
                totals["legal_move_options"], total_rolls
            ),
            "forfeited_third_sixes": totals["forfeited_third_sixes"],
            "counts": totals,
        }
        for metric in SITUATIONAL_METRICS:
            summary[f"{metric}_per_roll"] = _safe_rate(totals[metric], total_rolls)
        for opportunity, taken in (
            ("capture_opportunities", "capture_opportunities_taken"),
            ("finish_opportunities", "finish_opportunities_taken"),
            ("safe_square_opportunities", "safe_square_moves_taken"),
            ("base_release_opportunities", "base_releases_taken"),
        ):
            summary[f"{opportunity}_utilization"] = _safe_rate(
                totals[taken], totals[opportunity]
            )
        combined_sides[side] = summary

    metric_names = list(batch_summaries[0]["lower_luck_rate_outcome_comparisons"])
    comparisons = {}
    for metric in metric_names:
        fields = (
            "strategy_a_lower_games", "strategy_a_wins_when_lower",
            "strategy_b_lower_games", "strategy_b_wins_when_lower",
            "equal_rate_games",
        )
        counts = {
            field: sum(
                batch["lower_luck_rate_outcome_comparisons"][metric][field]
                for batch in batch_summaries
            )
            for field in fields
        }
        a_n = counts["strategy_a_lower_games"]
        a_w = counts["strategy_a_wins_when_lower"]
        b_n = counts["strategy_b_lower_games"]
        b_w = counts["strategy_b_wins_when_lower"]
        comparisons[metric] = {
            **counts,
            "strategy_a_win_rate_when_lower": _safe_rate(a_w, a_n),
            "strategy_a_wilson_interval_when_lower": (
                calculate_wilson_interval(a_w, a_n) if a_n else None
            ),
            "strategy_b_win_rate_when_lower": _safe_rate(b_w, b_n),
            "strategy_b_wilson_interval_when_lower": (
                calculate_wilson_interval(b_w, b_n) if b_n else None
            ),
        }

    return {
        "strategy_a": strategy_a,
        "strategy_b": strategy_b,
        "total_games": sum(batch["total_games"] for batch in batch_summaries),
        "strategy_a_summary": combined_sides["strategy_a"],
        "strategy_b_summary": combined_sides["strategy_b"],
        "lower_luck_rate_outcome_comparisons": comparisons,
    }
