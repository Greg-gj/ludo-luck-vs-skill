import pytest

from analysis.luck_analysis import summarise_luck_results


def make_game(a_rolls, a_sixes, b_rolls, b_sixes, winner_player, a_player=1):
    base = {
        "strategy_a": "Balanced",
        "strategy_b": "Random",
        "strategy_a_player": a_player,
        "winner_player": winner_player,
        "strategy_a_rolls": a_rolls,
        "strategy_b_rolls": b_rolls,
        "strategy_a_sixes": a_sixes,
        "strategy_b_sixes": b_sixes,
    }
    metrics = (
        "rolls_with_legal_moves", "legal_move_options",
        "capture_opportunities", "finish_opportunities",
        "safe_square_opportunities", "base_release_opportunities",
        "forfeited_third_sixes", "capture_opportunities_taken",
        "finish_opportunities_taken", "safe_square_moves_taken",
        "base_releases_taken",
    )
    for metric in metrics:
        base[f"strategy_a_{metric}"] = 0
        base[f"strategy_b_{metric}"] = 0
    return base


def test_luck_summary_uses_total_rolls_as_denominator():
    first = make_game(10, 2, 20, 2, winner_player=1)
    second = make_game(30, 3, 10, 2, winner_player=2)
    first["strategy_a_capture_opportunities"] = 5
    first["strategy_b_capture_opportunities"] = 4
    second["strategy_a_capture_opportunities"] = 6
    second["strategy_b_capture_opportunities"] = 2

    summary = summarise_luck_results([first, second])

    a = summary["strategy_a_summary"]
    assert a["total_rolls"] == 40
    assert a["total_sixes"] == 5
    assert a["six_frequency"] == pytest.approx(5 / 40)
    assert a["capture_opportunities_per_roll"] == pytest.approx(11 / 40)
    capture_comparison = summary["lower_luck_rate_outcome_comparisons"][
    "capture_opportunities"]
    assert capture_comparison["strategy_b_lower_games"] == 1
    assert capture_comparison["equal_rate_games"] == 1


def test_summary_reports_win_rate_when_strategy_has_lower_six_frequency():
    first = make_game(12, 1, 12, 4, winner_player=1)
    second = make_game(12, 2, 12, 3, winner_player=2)

    summary = summarise_luck_results([first, second])
    comparison = summary["lower_luck_rate_outcome_comparisons"]["six_frequency"]

    assert comparison["strategy_a_lower_games"] == 2
    assert comparison["strategy_a_wins_when_lower"] == 1
    assert comparison["strategy_a_win_rate_when_lower"] == pytest.approx(0.5)


def test_self_play_is_attributed_using_player_identity():
    game = make_game(10, 2, 10, 1, winner_player=2, a_player=2)
    game["strategy_b"] = "Balanced"

    summary = summarise_luck_results([game])

    assert summary["strategy_a_summary"]["wins"] == 1
    assert summary["strategy_b_summary"]["wins"] == 0


def test_rejects_empty_results():
    with pytest.raises(ValueError):
        summarise_luck_results([])


def test_rejects_missing_situational_measurement():
    game = make_game(10, 2, 10, 1, winner_player=1)
    del game["strategy_a_capture_opportunities"]

    with pytest.raises(ValueError):
        summarise_luck_results([game])


def test_combining_batch_summaries_matches_summary_of_combined_games():
    from analysis.luck_analysis import combine_luck_summaries

    first = make_game(10, 2, 10, 1, winner_player=1)
    second = make_game(20, 3, 20, 2, winner_player=2)
    third = make_game(15, 1, 15, 3, winner_player=1)
    first["strategy_a_capture_opportunities"] = 2
    second["strategy_a_capture_opportunities"] = 4
    third["strategy_a_capture_opportunities"] = 3

    combined = combine_luck_summaries([
        summarise_luck_results([first, second]),
        summarise_luck_results([third]),
    ])
    direct = summarise_luck_results([first, second, third])

    assert combined["total_games"] == direct["total_games"]
    assert combined["strategy_a_summary"]["six_frequency"] == pytest.approx(
        direct["strategy_a_summary"]["six_frequency"]
    )
    assert combined["strategy_a_summary"]["capture_opportunities_per_roll"] == pytest.approx(
        direct["strategy_a_summary"]["capture_opportunities_per_roll"]
    )
    assert combined["lower_luck_rate_outcome_comparisons"] == direct[
        "lower_luck_rate_outcome_comparisons"
    ]
