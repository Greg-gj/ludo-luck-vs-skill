
import pytest

from src.ludo_engine import (
    BASE_POSITION,
    DICE_SIDES,
    FINISHED_POSITION,
    PLAYER_1,
    PLAYER_2,
    SAFE_SQUARES,
    TOKENS_PER_PLAYER,
    GameState,
    create_dice_rng,
    end_turn,
    execute_move,
    global_position,
    legal_moves,
    new_game,
    process_roll,
    record_dice_roll,
    roll_dice,
)


# ============================================================
# 1. INITIAL GAME STATE
# ============================================================

def test_new_game_initial_state():
    game = new_game()

    assert game.current_player == PLAYER_1
    assert game.winner is None
    assert game.consecutive_sixes == 0
    assert game.total_turns == 0
    assert game.total_dice_rolls == 0

    assert game.tokens == [
        [BASE_POSITION] * TOKENS_PER_PLAYER,
        [BASE_POSITION] * TOKENS_PER_PLAYER,
    ]


def test_new_game_states_are_independent():
    game1 = new_game()
    game2 = new_game()

    game1.tokens[0][0] = 5

    assert game2.tokens[0][0] == BASE_POSITION


def test_initial_player_statistics():
    game = new_game()

    for player in (PLAYER_1, PLAYER_2):
        assert game.player_stats[player]["rolls"] == 0
        assert game.player_stats[player]["sixes"] == 0
        assert game.player_stats[player]["captures"] == 0
        assert game.player_stats[player]["times_captured"] == 0
        assert game.player_stats[player]["tokens_finished"] == 0


# ============================================================
# 2. BOARD POSITION MAPPING
# ============================================================

def test_player_start_positions():
    assert global_position(PLAYER_1, 0) == 0
    assert global_position(PLAYER_2, 0) == 26


def test_global_position_mapping():
    assert global_position(PLAYER_1, 10) == 10
    assert global_position(PLAYER_2, 10) == 36
    assert global_position(PLAYER_2, 30) == 4


def test_base_and_home_stretch_have_no_global_position():
    assert global_position(PLAYER_1, -1) is None
    assert global_position(PLAYER_1, 52) is None
    assert global_position(PLAYER_1, 57) is None


def test_invalid_global_position_inputs():
    with pytest.raises(ValueError):
        global_position(5, 0)

    with pytest.raises(ValueError):
        global_position(PLAYER_1, 58)


def test_safe_squares():
    assert SAFE_SQUARES == {0, 8, 13, 21, 26, 34, 39, 47}


# ============================================================
# 3. DICE GENERATION
# ============================================================

def test_dice_rng_reproducibility():
    rng1 = create_dice_rng(123)
    rng2 = create_dice_rng(123)

    results1 = [roll_dice(rng1) for _ in range(100)]
    results2 = [roll_dice(rng2) for _ in range(100)]

    assert results1 == results2


def test_dice_results_are_valid():
    rng = create_dice_rng(42)

    results = [roll_dice(rng) for _ in range(10000)]

    assert all(1 <= result <= DICE_SIDES for result in results)
    assert set(results) == {1, 2, 3, 4, 5, 6}


# ============================================================
# 4. LEGAL MOVE GENERATION
# ============================================================

def test_tokens_in_base_need_six_to_enter():
    game = new_game()

    assert legal_moves(game, PLAYER_1, 5) == []

    assert legal_moves(game, PLAYER_1, 6) == [
        (0, 0),
        (1, 0),
        (2, 0),
        (3, 0),
    ]


def test_ordinary_legal_moves():
    game = new_game()
    game.tokens[PLAYER_1] = [0, 10, 20, 30]

    moves = legal_moves(game, PLAYER_1, 2)

    assert set(moves) == {
        (0, 2),
        (1, 12),
        (2, 22),
        (3, 32),
    }


def test_finished_tokens_cannot_move():
    game = new_game()
    game.tokens[PLAYER_1] = [57, 57, 57, 57]

    assert legal_moves(game, PLAYER_1, 6) == []


def test_exact_roll_required_to_finish():
    game = new_game()
    game.tokens[PLAYER_1] = [56, 55, 51, -1]

    moves = legal_moves(game, PLAYER_1, 6)

    assert set(moves) == {
        (2, 57),
        (3, 0),
    }


def test_invalid_dice_roll_rejected():
    game = new_game()

    with pytest.raises(ValueError):
        legal_moves(game, PLAYER_1, 7)

    with pytest.raises(ValueError):
        legal_moves(game, PLAYER_1, 0)


# ============================================================
# 5. TOKEN MOVEMENT AND CAPTURES
# ============================================================

def test_ordinary_token_movement():
    game = new_game()
    game.tokens[PLAYER_1] = [0, -1, -1, -1]

    captured = execute_move(game, PLAYER_1, 0, 3)

    assert game.tokens[PLAYER_1][0] == 3
    assert captured == 0


def test_single_opponent_capture():
    game = new_game()

    game.tokens[PLAYER_1] = [0, -1, -1, -1]
    game.tokens[PLAYER_2] = [29, -1, -1, -1]

    captured = execute_move(game, PLAYER_1, 0, 3)

    assert game.tokens[PLAYER_1][0] == 3
    assert game.tokens[PLAYER_2][0] == BASE_POSITION
    assert captured == 1

    assert game.player_stats[PLAYER_1]["captures"] == 1
    assert game.player_stats[PLAYER_2]["times_captured"] == 1


def test_multiple_opponents_captured():
    game = new_game()

    game.tokens[PLAYER_1] = [0, -1, -1, -1]
    game.tokens[PLAYER_2] = [29, 29, -1, -1]

    captured = execute_move(game, PLAYER_1, 0, 3)

    assert captured == 2
    assert game.tokens[PLAYER_2] == [-1, -1, -1, -1]
    assert game.player_stats[PLAYER_1]["captures"] == 2
    assert game.player_stats[PLAYER_2]["times_captured"] == 2


def test_safe_square_prevents_capture():
    game = new_game()

    game.tokens[PLAYER_1] = [5, -1, -1, -1]

    # Player 2's relative position 34 maps to global square 8.
    game.tokens[PLAYER_2] = [34, -1, -1, -1]

    captured = execute_move(game, PLAYER_1, 0, 3)

    assert game.tokens[PLAYER_1][0] == 8
    assert game.tokens[PLAYER_2][0] == 34
    assert captured == 0


def test_home_stretch_positions_are_not_capture_targets():
    game = new_game()

    game.tokens[PLAYER_1] = [52, -1, -1, -1]
    game.tokens[PLAYER_2] = [52, -1, -1, -1]

    assert global_position(PLAYER_1, 52) is None
    assert global_position(PLAYER_2, 52) is None


def test_token_finishing():
    game = new_game()
    game.tokens[PLAYER_1] = [56, -1, -1, -1]

    captured = execute_move(game, PLAYER_1, 0, 1)

    assert game.tokens[PLAYER_1][0] == FINISHED_POSITION
    assert game.player_stats[PLAYER_1]["tokens_finished"] == 1
    assert captured == 0


def test_player_wins_when_all_tokens_finish():
    game = new_game()

    game.tokens[PLAYER_1] = [57, 57, 57, 56]

    execute_move(game, PLAYER_1, 3, 1)

    assert game.winner == PLAYER_1
    assert game.tokens[PLAYER_1] == [57, 57, 57, 57]


def test_illegal_move_does_not_change_token_positions():
    game = new_game()
    game.tokens[PLAYER_1] = [0, -1, -1, -1]

    original_positions = game.tokens[PLAYER_1].copy()

    with pytest.raises(ValueError):
        execute_move(game, PLAYER_1, 1, 3)

    assert game.tokens[PLAYER_1] == original_positions


# ============================================================
# 6. DICE ROLL RECORDING AND CONSECUTIVE SIXES
# ============================================================

def test_normal_roll_recording():
    game = new_game()

    result = record_dice_roll(game, PLAYER_1, 4)

    assert result is False
    assert game.total_dice_rolls == 1
    assert game.player_stats[PLAYER_1]["rolls"] == 1
    assert game.consecutive_sixes == 0


def test_first_and_second_sixes_are_valid():
    game = new_game()

    assert record_dice_roll(game, PLAYER_1, 6) is False
    assert game.consecutive_sixes == 1

    assert record_dice_roll(game, PLAYER_1, 6) is False
    assert game.consecutive_sixes == 2


def test_third_consecutive_six_is_forfeited():
    game = new_game()

    record_dice_roll(game, PLAYER_1, 6)
    record_dice_roll(game, PLAYER_1, 6)

    result = record_dice_roll(game, PLAYER_1, 6)

    assert result is True
    assert game.consecutive_sixes == 3
    assert game.player_stats[PLAYER_1]["sixes"] == 3


def test_non_six_resets_consecutive_sixes():
    game = new_game()

    record_dice_roll(game, PLAYER_1, 6)
    record_dice_roll(game, PLAYER_1, 6)
    record_dice_roll(game, PLAYER_1, 3)

    assert game.consecutive_sixes == 0


def test_invalid_recorded_roll_rejected():
    game = new_game()

    with pytest.raises(ValueError):
        record_dice_roll(game, PLAYER_1, 7)


# ============================================================
# 7. COMPLETE ROLL PROCESSING
# ============================================================

def test_normal_non_six_ends_turn():
    game = new_game()
    game.tokens[PLAYER_1] = [0, -1, -1, -1]

    result = process_roll(game, PLAYER_1, 3, 0)

    assert result is False
    assert game.tokens[PLAYER_1][0] == 3


def test_six_grants_extra_roll():
    game = new_game()

    result = process_roll(game, PLAYER_1, 6, 0)

    assert result is True
    assert game.tokens[PLAYER_1][0] == 0


def test_six_grants_extra_roll_without_legal_moves():
    game = new_game()
    game.tokens[PLAYER_1] = [56, 56, 56, 56]

    result = process_roll(game, PLAYER_1, 6, None)

    assert result is True
    assert game.tokens[PLAYER_1] == [56, 56, 56, 56]


def test_capture_grants_extra_roll():
    game = new_game()

    game.tokens[PLAYER_1] = [0, -1, -1, -1]
    game.tokens[PLAYER_2] = [29, -1, -1, -1]

    result = process_roll(game, PLAYER_1, 3, 0)

    assert result is True
    assert game.tokens[PLAYER_2][0] == BASE_POSITION


def test_six_and_capture_grant_one_extra_roll():
    game = new_game()

    game.tokens[PLAYER_1] = [0, -1, -1, -1]
    game.tokens[PLAYER_2] = [32, -1, -1, -1]

    result = process_roll(game, PLAYER_1, 6, 0)

    assert result is True
    assert game.tokens[PLAYER_1][0] == 6
    assert game.tokens[PLAYER_2][0] == BASE_POSITION


def test_third_six_does_not_move_token():
    game = new_game()

    process_roll(game, PLAYER_1, 6, 0)
    process_roll(game, PLAYER_1, 6, 0)

    position_before = game.tokens[PLAYER_1][0]

    result = process_roll(game, PLAYER_1, 6, None)

    assert result is False
    assert game.tokens[PLAYER_1][0] == position_before
    assert game.consecutive_sixes == 3


def test_process_roll_rejects_wrong_player():
    game = new_game()

    with pytest.raises(ValueError):
        process_roll(game, PLAYER_2, 3, None)


def test_game_rejects_roll_after_winner():
    game = new_game()
    game.winner = PLAYER_1

    with pytest.raises(ValueError):
        process_roll(game, PLAYER_1, 6, None)


# ============================================================
# 8. TURN MANAGEMENT
# ============================================================

def test_end_turn_switches_player():
    game = new_game()

    end_turn(game)

    assert game.current_player == PLAYER_2
    assert game.total_turns == 1


def test_end_turn_switches_back_to_player_one():
    game = new_game()

    end_turn(game)
    end_turn(game)

    assert game.current_player == PLAYER_1
    assert game.total_turns == 2


def test_end_turn_resets_consecutive_sixes():
    game = new_game()
    game.consecutive_sixes = 2

    end_turn(game)

    assert game.consecutive_sixes == 0


def test_end_turn_increments_turn_count_once():
    game = new_game()

    end_turn(game)
    end_turn(game)
    end_turn(game)

    assert game.total_turns == 3


def test_end_turn_does_not_switch_after_winner():
    game = new_game()
    game.winner = PLAYER_1

    end_turn(game)

    assert game.current_player == PLAYER_1
    assert game.total_turns == 0
