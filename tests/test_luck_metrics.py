import random

from src.ludo_engine import (
    new_game,
    PLAYER_1,
    PLAYER_2,
    legal_moves,
)
from src.simulation import (
    play_game,
    _record_roll_opportunities,
    _record_selected_opportunity,
)


def test_capture_opportunity_is_detected_and_recorded_as_taken():
    game = new_game()
    game.tokens[PLAYER_1] = [4, -1, -1, -1]
    game.tokens[PLAYER_2] = [31, -1, -1, -1]  # Both map to global square 5.
    moves = legal_moves(game, PLAYER_1, 1)

    opportunities = _record_roll_opportunities(game, PLAYER_1, moves)
    _record_selected_opportunity(game, PLAYER_1, moves, 0)

    stats = game.situational_stats[PLAYER_1]
    assert opportunities["capture"] is True
    assert stats["capture_opportunities"] == 1
    assert stats["capture_opportunities_taken"] == 1
    assert stats["legal_move_options"] == 1


def test_finish_opportunity_is_detected_and_taken():
    game = new_game()
    game.tokens[PLAYER_1] = [56, -1, -1, -1]
    moves = legal_moves(game, PLAYER_1, 1)

    opportunities = _record_roll_opportunities(game, PLAYER_1, moves)
    _record_selected_opportunity(game, PLAYER_1, moves, 0)

    stats = game.situational_stats[PLAYER_1]
    assert opportunities["finish"] is True
    assert stats["finish_opportunities"] == 1
    assert stats["finish_opportunities_taken"] == 1


def test_safe_square_opportunity_is_detected_and_taken():
    game = new_game()
    game.tokens[PLAYER_1] = [7, -1, -1, -1]  # One step reaches global safe square 8.
    moves = legal_moves(game, PLAYER_1, 1)

    opportunities = _record_roll_opportunities(game, PLAYER_1, moves)
    _record_selected_opportunity(game, PLAYER_1, moves, 0)

    stats = game.situational_stats[PLAYER_1]
    assert opportunities["safe_square"] is True
    assert stats["safe_square_opportunities"] == 1
    assert stats["safe_square_moves_taken"] == 1


def test_base_release_opportunity_is_detected_and_taken():
    game = new_game()
    moves = legal_moves(game, PLAYER_1, 6)

    opportunities = _record_roll_opportunities(game, PLAYER_1, moves)
    _record_selected_opportunity(game, PLAYER_1, moves, 0)

    stats = game.situational_stats[PLAYER_1]
    assert opportunities["base_release"] is True
    assert stats["base_release_opportunities"] == 1
    assert stats["base_releases_taken"] == 1


def test_opportunity_counters_count_rolls_not_number_of_candidate_moves():
    game = new_game()
    game.tokens[PLAYER_1] = [-1, -1, 10, 20]
    moves = legal_moves(game, PLAYER_1, 6)

    _record_roll_opportunities(game, PLAYER_1, moves)

    stats = game.situational_stats[PLAYER_1]
    assert stats["legal_move_options"] == 4
    assert stats["rolls_with_legal_moves"] == 1
    assert stats["base_release_opportunities"] == 1


def test_forfeited_third_six_is_recorded_separately():
    game = new_game()

    opportunities = _record_roll_opportunities(
        game, PLAYER_1, [], forfeited_third_six=True
    )

    stats = game.situational_stats[PLAYER_1]
    assert opportunities == {
        "capture": False,
        "finish": False,
        "safe_square": False,
        "base_release": False,
    }
    assert stats["forfeited_third_sixes"] == 1
    assert stats["rolls_with_legal_moves"] == 0
    assert stats["legal_move_options"] == 0


def test_full_game_records_situational_metrics_and_is_reproducible():
    game1 = play_game("Random", "Balanced", seed=2026)
    game2 = play_game("Random", "Balanced", seed=2026)

    assert game1.situational_stats == game2.situational_stats

    for player in (PLAYER_1, PLAYER_2):
        stats = game1.situational_stats[player]
        assert stats["rolls_with_legal_moves"] <= game1.player_stats[player]["rolls"]
        assert stats["legal_move_options"] >= stats["rolls_with_legal_moves"]
        assert stats["forfeited_third_sixes"] <= game1.player_stats[player]["sixes"]
        assert stats["capture_opportunities_taken"] <= stats["capture_opportunities"]
        assert stats["finish_opportunities_taken"] <= stats["finish_opportunities"]
        assert stats["safe_square_moves_taken"] <= stats["safe_square_opportunities"]
        assert stats["base_releases_taken"] <= stats["base_release_opportunities"]

def test_multiple_capture_moves_count_as_one_opportunity():
    game = new_game()
    game.tokens[PLAYER_1] = [4, 10, -1, -1]
    game.tokens[PLAYER_2] = [31, 37, -1, -1]

    moves = legal_moves(game, PLAYER_1, 1)

    opportunities = _record_roll_opportunities(
        game, PLAYER_1, moves
    )

    stats = game.situational_stats[PLAYER_1]

    assert opportunities["capture"] is True
    assert stats["capture_opportunities"] == 1
    assert stats["legal_move_options"] == 2

def test_base_release_onto_safe_square_counts_as_both():
    game = new_game()
    moves = legal_moves(game, PLAYER_1, 6)

    opportunities = _record_roll_opportunities(
        game, PLAYER_1, moves
    )
    _record_selected_opportunity(game, PLAYER_1, moves, 0)

    stats = game.situational_stats[PLAYER_1]

    assert opportunities["base_release"] is True
    assert opportunities["safe_square"] is True
    assert stats["base_release_opportunities"] == 1
    assert stats["safe_square_opportunities"] == 1
    assert stats["base_releases_taken"] == 1
    assert stats["safe_square_moves_taken"] == 1