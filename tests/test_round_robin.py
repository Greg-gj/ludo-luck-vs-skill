
import itertools
import pytest

from analysis.statistics import summarise_round_robin


STRATEGIES = [
    "Random",
    "Aggressive",
    "Defensive",
    "Racing",
    "Balanced",
]


def create_mock_round_robin_results():
    matchups = []

    for strategy_a, strategy_b in itertools.combinations(STRATEGIES, 2):
        results = []

        strategy_a_players = [1, 1, 2, 2]
        winners = [1, 2, 2, 1]

        for i in range(4):
            results.append({
                "strategy_a": strategy_a,
                "strategy_b": strategy_b,
                "strategy_a_player": strategy_a_players[i],
                "winner_player": winners[i],
            })

        matchups.append(results)

    return matchups


def test_round_robin_overall_statistics():
    matchups = create_mock_round_robin_results()

    summary = summarise_round_robin(matchups)

    assert len(summary) == 5

    for strategy in STRATEGIES:
        assert summary[strategy]["games"] == 16
        assert summary[strategy]["wins"] == 8
        assert summary[strategy]["win_rate"] == 0.5


def test_round_robin_opponent_statistics():
    matchups = create_mock_round_robin_results()

    summary = summarise_round_robin(matchups)

    for strategy in STRATEGIES:
        assert len(summary[strategy]["opponents"]) == 4

        for opponent, stats in summary[strategy]["opponents"].items():
            assert opponent != strategy
            assert stats["games"] == 4
            assert stats["wins"] == 2
            assert stats["win_rate"] == 0.5


def test_round_robin_has_confidence_intervals():
    matchups = create_mock_round_robin_results()

    summary = summarise_round_robin(matchups)

    for strategy in STRATEGIES:
        lower, upper = summary[strategy]["wilson_interval"]

        assert lower < 0.5 < upper

        for opponent_stats in summary[strategy]["opponents"].values():
            lower, upper = opponent_stats["wilson_interval"]
            assert lower < 0.5 < upper


def test_round_robin_rejects_missing_matchup():
    matchups = create_mock_round_robin_results()
    matchups.pop()

    with pytest.raises(ValueError):
        summarise_round_robin(matchups)


def test_round_robin_rejects_duplicate_matchup():
    matchups = create_mock_round_robin_results()
    matchups[-1] = matchups[0]

    with pytest.raises(ValueError):
        summarise_round_robin(matchups)
