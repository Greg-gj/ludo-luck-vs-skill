
import pytest
from types import SimpleNamespace

import src.experiments as experiments

from src.ludo_engine import PLAYER_1, PLAYER_2


def make_fake_game(winner):
    """Create a minimal completed game for testing."""

    stats = {
        PLAYER_1: {
            "rolls": 10,
            "sixes": 2,
            "captures": 1,
            "times_captured": 0,
            "tokens_finished": 4,
        },
        PLAYER_2: {
            "rolls": 12,
            "sixes": 3,
            "captures": 0,
            "times_captured": 1,
            "tokens_finished": 2,
        },
    }

    return SimpleNamespace(
        winner=winner,
        total_turns=20,
        total_dice_rolls=22,
        player_stats=stats,
    )


def test_matchup_runs_requested_number_of_games(monkeypatch):
    def fake_play_game(**kwargs):
        return make_fake_game(PLAYER_1)

    monkeypatch.setattr(
        experiments,
        "play_game",
        fake_play_game,
    )

    results = experiments.run_matchup(
        "Random",
        "Racing",
        number_of_games=8,
        seed=100,
    )

    assert len(results) == 8


def test_matchup_balances_all_four_conditions(monkeypatch):
    calls = []

    def fake_play_game(**kwargs):
        calls.append(kwargs)
        return make_fake_game(PLAYER_1)

    monkeypatch.setattr(
        experiments,
        "play_game",
        fake_play_game,
    )

    experiments.run_matchup(
        "Random",
        "Racing",
        number_of_games=8,
        seed=100,
    )

    conditions = [
        (
            call["player1_strategy"],
            call["player2_strategy"],
            call["starting_player"],
        )
        for call in calls
    ]

    expected_conditions = [
        ("Random", "Racing", PLAYER_1),
        ("Random", "Racing", PLAYER_2),
        ("Racing", "Random", PLAYER_1),
        ("Racing", "Random", PLAYER_2),
    ]

    for condition in expected_conditions:
        assert conditions.count(condition) == 2


def test_matchup_assigns_winner_to_correct_strategy(monkeypatch):
    def fake_play_game(**kwargs):
        return make_fake_game(PLAYER_2)

    monkeypatch.setattr(
        experiments,
        "play_game",
        fake_play_game,
    )

    results = experiments.run_matchup(
        "Random",
        "Racing",
        number_of_games=4,
        seed=100,
    )

    winners = [result["winner"] for result in results]

    assert winners == [
        "Racing",
        "Racing",
        "Random",
        "Random",
    ]


def test_matchup_records_game_statistics(monkeypatch):
    def fake_play_game(**kwargs):
        return make_fake_game(PLAYER_1)

    monkeypatch.setattr(
        experiments,
        "play_game",
        fake_play_game,
    )

    results = experiments.run_matchup(
        "Random",
        "Racing",
        number_of_games=4,
        seed=100,
    )

    first_game = results[0]

    assert first_game["game_id"] == 1
    assert first_game["seed"] == 100
    assert first_game["winner"] == "Random"
    assert first_game["total_turns"] == 20
    assert first_game["total_dice_rolls"] == 22
    assert first_game["strategy_a_rolls"] == 10
    assert first_game["strategy_b_rolls"] == 12
    assert first_game["strategy_a_sixes"] == 2
    assert first_game["strategy_b_sixes"] == 3
    assert first_game["strategy_a_captures"] == 1
    assert first_game["strategy_b_captures"] == 0
    assert first_game["strategy_a_tokens_finished"] == 4


def test_matchup_uses_unique_reproducible_seeds(monkeypatch):
    calls = []

    def fake_play_game(**kwargs):
        calls.append(kwargs["seed"])
        return make_fake_game(PLAYER_1)

    monkeypatch.setattr(
        experiments,
        "play_game",
        fake_play_game,
    )

    experiments.run_matchup(
        "Random",
        "Racing",
        number_of_games=8,
        seed=100,
    )

    assert calls == list(range(100, 108))


def test_matchup_rejects_unknown_strategy():
    with pytest.raises(ValueError):
        experiments.run_matchup(
            "Unknown",
            "Racing",
            number_of_games=4,
            seed=100,
        )

@pytest.mark.parametrize("number_of_games", [0, -4, 3, 5, True, 4.0])
def test_matchup_rejects_invalid_game_counts(number_of_games):
    with pytest.raises(ValueError):
        experiments.run_matchup(
            "Random",
            "Racing",
            number_of_games=number_of_games,
            seed=100,
        )


def test_matchup_rejects_non_integer_seed():
    with pytest.raises(ValueError):
        experiments.run_matchup(
            "Random",
            "Racing",
            number_of_games=4,
            seed=1.5,
        )


def test_matchup_rejects_boolean_seed():
    with pytest.raises(ValueError):
        experiments.run_matchup(
            "Random",
            "Racing",
            number_of_games=4,
            seed=True,
        )


def test_run_matchup_allows_identical_strategies(monkeypatch):
    def fake_play_game(
        player1_strategy,
        player2_strategy,
        seed,
        starting_player,
    ):
        return SimpleNamespace(
            winner=PLAYER_1,
            total_turns=20,
            total_dice_rolls=30,
            player_stats={
                PLAYER_1: {
                    "rolls": 15,
                    "sixes": 2,
                    "captures": 1,
                    "times_captured": 0,
                    "tokens_finished": 1,
                },
                PLAYER_2: {
                    "rolls": 15,
                    "sixes": 3,
                    "captures": 0,
                    "times_captured": 1,
                    "tokens_finished": 0,
                },
            },
        )

    monkeypatch.setattr(experiments, "play_game", fake_play_game)

    results = experiments.run_matchup(
        "Random", "Random", 8, seed=100
    )

    assert len(results) == 8
    assert all(result["strategy_a"] == "Random" for result in results)
    assert all(result["strategy_b"] == "Random" for result in results)


def test_run_matchup_balances_player_assignments(monkeypatch):
    def fake_play_game(
        player1_strategy,
        player2_strategy,
        seed,
        starting_player,
    ):
        return SimpleNamespace(
            winner=PLAYER_1,
            total_turns=20,
            total_dice_rolls=30,
            player_stats={
                PLAYER_1: {
                    "rolls": 15,
                    "sixes": 2,
                    "captures": 1,
                    "times_captured": 0,
                    "tokens_finished": 1,
                },
                PLAYER_2: {
                    "rolls": 15,
                    "sixes": 3,
                    "captures": 0,
                    "times_captured": 1,
                    "tokens_finished": 0,
                },
            },
        )

    monkeypatch.setattr(experiments, "play_game", fake_play_game)

    results = experiments.run_matchup(
        "Random", "Balanced", 8, seed=100
    )

    assert [r["strategy_a_player"] for r in results] == [
        1, 1, 2, 2, 1, 1, 2, 2
    ]

    assert [r["starting_player"] for r in results] == [
        1, 2, 1, 2, 1, 2, 1, 2
    ]


def test_run_matchup_attributes_self_play_stats_by_player(monkeypatch):
    def fake_play_game(
        player1_strategy,
        player2_strategy,
        seed,
        starting_player,
    ):
        return SimpleNamespace(
            winner=PLAYER_1,
            total_turns=20,
            total_dice_rolls=30,
            player_stats={
                PLAYER_1: {
                    "rolls": 11,
                    "sixes": 2,
                    "captures": 3,
                    "times_captured": 4,
                    "tokens_finished": 1,
                },
                PLAYER_2: {
                    "rolls": 19,
                    "sixes": 5,
                    "captures": 6,
                    "times_captured": 7,
                    "tokens_finished": 2,
                },
            },
        )

    monkeypatch.setattr(experiments, "play_game", fake_play_game)

    results = experiments.run_matchup(
        "Balanced", "Balanced", 8, seed=100
    )

    # First condition: Strategy A is Player 1.
    assert results[0]["strategy_a_rolls"] == 11
    assert results[0]["strategy_b_rolls"] == 19

    # Third condition: Strategy A is Player 2.
    assert results[2]["strategy_a_rolls"] == 19
    assert results[2]["strategy_b_rolls"] == 11


def test_matchup_records_situational_luck_fields(monkeypatch):
    def fake_play_game(**kwargs):
        game = make_fake_game(PLAYER_1)
        game.situational_stats = {
            PLAYER_1: {
                "rolls_with_legal_moves": 8,
                "legal_move_options": 12,
                "capture_opportunities": 2,
                "finish_opportunities": 1,
                "safe_square_opportunities": 3,
                "base_release_opportunities": 1,
                "forfeited_third_sixes": 0,
                "capture_opportunities_taken": 1,
                "finish_opportunities_taken": 1,
                "safe_square_moves_taken": 2,
                "base_releases_taken": 1,
            },
            PLAYER_2: {
                "rolls_with_legal_moves": 9,
                "legal_move_options": 14,
                "capture_opportunities": 3,
                "finish_opportunities": 0,
                "safe_square_opportunities": 2,
                "base_release_opportunities": 2,
                "forfeited_third_sixes": 1,
                "capture_opportunities_taken": 2,
                "finish_opportunities_taken": 0,
                "safe_square_moves_taken": 1,
                "base_releases_taken": 1,
            },
        }
        return game

    monkeypatch.setattr(experiments, "play_game", fake_play_game)
    result = experiments.run_matchup("Random", "Balanced", 4, 42)[0]

    assert result["strategy_a_capture_opportunities"] == 2
    assert result["strategy_a_capture_opportunities_taken"] == 1
    assert result["strategy_b_forfeited_third_sixes"] == 1
    assert result["strategy_b_legal_move_options"] == 14
