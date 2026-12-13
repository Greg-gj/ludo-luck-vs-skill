import pytest
from analysis.statistics import calculate_win_rate
from analysis.statistics import calculate_wilson_interval
from analysis.statistics import summarise_matchup
from src.experiments import run_matchup

def test_calculate_win_rate():
    assert calculate_win_rate(5800, 10000) == 0.58

def test_calculate_win_rate_zero_wins():
    assert calculate_win_rate(0, 100) == 0.0

def test_calculate_win_rate_all_wins():
    assert calculate_win_rate(100, 100) == 1.0

def test_calculate_win_rate_invalid_total():
    with pytest.raises(ValueError):
        calculate_win_rate(10, 0)

def test_calculate_win_rate_negative_wins():
    with pytest.raises(ValueError):
        calculate_win_rate(-1, 100)

def test_calculate_win_rate_wins_exceed_total():
    with pytest.raises(ValueError):
        calculate_win_rate(101, 100)

def test_calculate_win_rate_rejects_non_integer_inputs():
    with pytest.raises(ValueError):
        calculate_win_rate(10.5, 100)

    with pytest.raises(ValueError):
        calculate_win_rate(10, 100.5)

def test_wilson_interval():
    lower, upper = calculate_wilson_interval(5800, 10000)

    assert lower == pytest.approx(0.5703, abs=0.0001)
    assert upper == pytest.approx(0.5897, abs=0.0001)

def test_wilson_interval_contains_estimated_win_rate():
    win_rate = 5800 / 10000
    lower, upper = calculate_wilson_interval(5800, 10000)

    assert lower < win_rate < upper

def test_wilson_interval_zero_wins():
    lower, upper = calculate_wilson_interval(0, 10)

    assert lower == pytest.approx(0.0)
    assert upper > 0.0
    assert upper < 1.0

def test_wilson_interval_all_wins():
    lower, upper = calculate_wilson_interval(10, 10)

    assert lower > 0.0
    assert lower < 1.0
    assert upper == pytest.approx(1.0)

def test_wilson_interval_invalid_total():
    with pytest.raises(ValueError):
        calculate_wilson_interval(5, 0)

def test_wilson_interval_invalid_wins():
    with pytest.raises(ValueError):
        calculate_wilson_interval(11, 10)

    with pytest.raises(ValueError):
        calculate_wilson_interval(-1, 10)

def test_wilson_interval_invalid_confidence():
    with pytest.raises(ValueError):
        calculate_wilson_interval(5, 10, confidence=1)

    with pytest.raises(ValueError):
        calculate_wilson_interval(5, 10, confidence=0)

    with pytest.raises(ValueError):
        calculate_wilson_interval(5, 10, confidence=1.5)

def test_summarise_matchup_self_play():
    results = [
        {
            "strategy_a": "Random",
            "strategy_b": "Random",
            "strategy_a_player": 1,
            "winner_player": 1,
        },
        {
            "strategy_a": "Random",
            "strategy_b": "Random",
            "strategy_a_player": 1,
            "winner_player": 2,
        },
        {
            "strategy_a": "Random",
            "strategy_b": "Random",
            "strategy_a_player": 2,
            "winner_player": 2,
        },
        {
            "strategy_a": "Random",
            "strategy_b": "Random",
            "strategy_a_player": 2,
            "winner_player": 1,
        },
    ]

    summary = summarise_matchup(results)

    assert summary["strategy_a_wins"] == 2
    assert summary["strategy_b_wins"] == 2
    assert summary["strategy_a_win_rate"] == 0.5
    assert summary["strategy_b_win_rate"] == 0.5

def test_summarise_matchup_rejects_empty_results():
    with pytest.raises(ValueError):
        summarise_matchup([])

def test_summarise_matchup_rejects_invalid_winner():
    results = [
        {"strategy_a": "Balanced", "strategy_b": "Random", "winner": "Unknown"}
    ]

    with pytest.raises(ValueError):
        summarise_matchup(results)

def test_summarise_matchup_rejects_mixed_matchups():
    results = [
        {"strategy_a": "Balanced", "strategy_b": "Random", "winner": "Balanced"},
        {"strategy_a": "Aggressive", "strategy_b": "Random", "winner": "Random"},
    ]

    with pytest.raises(ValueError):
        summarise_matchup(results)

def test_summarise_matchup_with_actual_experiment_results():
    results = run_matchup(
        strategy_a="Random",
        strategy_b="Random",
        number_of_games=4,
        seed=123
    )

    summary = summarise_matchup(results)

    assert len(results) == 4
    assert summary["total_games"] == 4

    assert (
        summary["strategy_a_wins"] + summary["strategy_b_wins"]
        == 4
    )

    assert (
        summary["strategy_a_win_rate"]
        + summary["strategy_b_win_rate"]
        == 1.0
    )

    assert summary["strategy_a_wilson_interval"] is not None
    assert summary["strategy_b_wilson_interval"] is not None