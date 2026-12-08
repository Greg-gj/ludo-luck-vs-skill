import pytest

import src.simulation as simulation
from src.simulation import play_game
from src.ludo_engine import PLAYER_1, PLAYER_2, FINISHED_POSITION

def test_game_finishes_with_a_valid_winner():
    game = play_game("Random", "Random", seed=42)

    assert game.winner in (PLAYER_1, PLAYER_2)


def test_winner_has_all_four_tokens_finished():
    game = play_game("Random", "Random", seed=42)

    winner_tokens = game.tokens[game.winner]

    assert winner_tokens == [FINISHED_POSITION] * 4


def test_total_rolls_match_player_roll_statistics():
    game = play_game("Random", "Random", seed=42)

    player_rolls = (
        game.player_stats[PLAYER_1]["rolls"]
        + game.player_stats[PLAYER_2]["rolls"]
    )

    assert game.total_dice_rolls == player_rolls


def test_capture_statistics_are_consistent():
    game = play_game("Random", "Random", seed=42)

    total_captures = (
        game.player_stats[PLAYER_1]["captures"]
        + game.player_stats[PLAYER_2]["captures"]
    )

    total_times_captured = (
        game.player_stats[PLAYER_1]["times_captured"]
        + game.player_stats[PLAYER_2]["times_captured"]
    )

    assert total_captures == total_times_captured

def test_same_seed_produces_same_game():
    game1 = play_game("Random", "Random", seed=42)
    game2 = play_game("Random", "Random", seed=42)

    assert game1.winner == game2.winner
    assert game1.tokens == game2.tokens
    assert game1.total_turns == game2.total_turns
    assert game1.total_dice_rolls == game2.total_dice_rolls
    assert game1.player_stats == game2.player_stats

def test_invalid_strategy_raises_error():
    with pytest.raises(ValueError):
        play_game("Unknown", "Random", seed=42)

def test_maximum_roll_limit_stops_game():
    with pytest.raises(RuntimeError):
        play_game(
            "Random",
            "Random",
            seed=42,
            max_dice_rolls=1,
        )


def test_player1_can_be_selected_as_starting_player(monkeypatch):
    def fake_process_roll(game, current_player, dice_roll, selected_token_index):
        game.winner = current_player
        return False

    monkeypatch.setattr(
        simulation,
        "process_roll",
        fake_process_roll,
    )

    game = simulation.play_game(
        "Random",
        "Random",
        seed=42,
        starting_player=PLAYER_1,
    )

    assert game.winner == PLAYER_1


def test_player2_can_be_selected_as_starting_player(monkeypatch):
    def fake_process_roll(game, current_player, dice_roll, selected_token_index):
        game.winner = current_player
        return False

    monkeypatch.setattr(
        simulation,
        "process_roll",
        fake_process_roll,
    )

    game = simulation.play_game(
        "Random",
        "Random",
        seed=42,
        starting_player=PLAYER_2,
    )

    assert game.winner == PLAYER_2


def test_default_starting_player_is_player1(monkeypatch):
    def fake_process_roll(game, current_player, dice_roll, selected_token_index):
        game.winner = current_player
        return False

    monkeypatch.setattr(
        simulation,
        "process_roll",
        fake_process_roll,
    )

    game = simulation.play_game(
        "Random",
        "Random",
        seed=42,
    )

    assert game.winner == PLAYER_1


def test_invalid_starting_player_raises_error():
    with pytest.raises(ValueError):
        simulation.play_game(
            "Random",
            "Random",
            seed=42,
            starting_player=2,
        )
