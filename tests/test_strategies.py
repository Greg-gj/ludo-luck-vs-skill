
import random

from src.ludo_engine import new_game
from src.strategies import choose_random_move, choose_aggressive_move, _count_attack_rolls, choose_defensive_move, _token_capture_risk, choose_racing_move, choose_balanced_move


def test_random_strategy_returns_none_when_no_moves():
    game = new_game()
    game.tokens[0] = [56, 56, 56, 56]

    rng = random.Random(42)

    result = choose_random_move(game, 0, 2, rng)

    assert result is None


def test_random_strategy_selects_only_legal_token():
    game = new_game()

    # Only token 3 can move with a roll of 2.
    game.tokens[0] = [56, 56, 56, 0]

    rng = random.Random(42)

    result = choose_random_move(game, 0, 2, rng)

    assert result == 3


def test_random_strategy_never_selects_illegal_token():
    game = new_game()
    game.tokens[0] = [0, 10, 20, 56]

    rng = random.Random(42)

    legal_token_indices = {0, 1, 2}

    for _ in range(100):
        result = choose_random_move(game, 0, 2, rng)

        assert result in legal_token_indices


def test_random_strategy_is_reproducible():
    game = new_game()
    game.tokens[0] = [0, 10, 20, 30]

    rng1 = random.Random(123)
    rng2 = random.Random(123)

    results1 = [
        choose_random_move(game, 0, 2, rng1)
        for _ in range(100)
    ]

    results2 = [
        choose_random_move(game, 0, 2, rng2)
        for _ in range(100)
    ]

    assert results1 == results2

def test_aggressive_strategy_returns_none_when_no_moves():
    game = new_game()
    game.tokens[0] = [56, 56, 56, 56]

    result = choose_aggressive_move(
        game, 0, 2, random.Random(42)
    )

    assert result is None


def test_aggressive_strategy_prefers_capture():
    game = new_game()
    game.tokens[0] = [0, 56, 56, 56]
    game.tokens[1] = [29, -1, -1, -1]

    result = choose_aggressive_move(
        game, 0, 3, random.Random(42)
    )

    assert result == 0

def test_aggressive_strategy_targets_most_advanced_opponent():
    game = new_game()
    game.tokens[0] = [0, 11, 56, 56]
    game.tokens[1] = [29, 40, -1, -1]

    result = choose_aggressive_move(
        game, 0, 3, random.Random(42)
    )

    # Token 0 captures the opponent at relative position 29.
    # Token 1 captures the opponent at relative position 40.
    # The strategy should target the more advanced opponent.
    assert result == 1

def test_aggressive_strategy_prefers_attacking_opportunity():
    game = new_game()
    game.tokens[0] = [8, 56, 56, 56]
    game.tokens[1] = [39, -1, -1, -1]

    result = choose_aggressive_move(
        game, 0, 2, random.Random(42)
    )

    assert result == 0


def test_attack_range_ignores_opponent_on_safe_square():
    game = new_game()
    game.tokens[0] = [8, 56, 56, 56]
    game.tokens[1] = [39, -1, -1, -1]

    # P1 would land on global square 10.
    # The opponent is on global square 13, which is safe.
    result = _count_attack_rolls(game, 0, 10)

    assert result == 0


def test_aggressive_strategy_prefers_releasing_token_when_no_attack():
    game = new_game()
    game.tokens[0] = [0, -1, 56, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    result = choose_aggressive_move(
        game, 0, 6, random.Random(42)
    )

    assert result == 1


def test_defensive_strategy_returns_none_when_no_moves():
    game = new_game()
    game.tokens[0] = [56, 56, 56, 56]

    result = choose_defensive_move(
        game, 0, 2, random.Random(42)
    )

    assert result is None


def test_defensive_strategy_prioritizes_finishing():
    game = new_game()
    game.tokens[0] = [56, 0, 10, 20]

    result = choose_defensive_move(
        game, 0, 1, random.Random(42)
    )

    assert result == 0


def test_defensive_strategy_escapes_immediate_danger():
    game = new_game()
    game.tokens[0] = [1, 20, 56, 56]
    game.tokens[1] = [24, -1, -1, -1]

    result = choose_defensive_move(
        game, 0, 6, random.Random(42)
    )

    assert result == 0


def test_defensive_strategy_prefers_safe_square():
    game = new_game()
    game.tokens[0] = [6, 20, 56, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    result = choose_defensive_move(
        game, 0, 2, random.Random(42)
    )

    # Token 0 lands on global safe square 8.
    assert result == 0

def test_defensive_strategy_avoids_dangerous_move():
    game = new_game()
    game.tokens[0] = [2, 10, 56, 56]
    game.tokens[1] = [29, -1, -1, -1]

    result = choose_defensive_move(
        game, 0, 2, random.Random(42)
    )

    # Opponent is on global square 3.
    # Token 0 moves to global square 4, which is threatened.
    # Token 1 moves to global square 12, which is not threatened.
    # Moving token 1 produces lower total capture risk.
    assert result == 1

def test_capture_risk_counts_distinct_dice_outcomes():
    game = new_game()
    game.tokens[1] = [24, 25, -1, -1]

    # P1 token at relative position 1 is threatened by:
    # - opponent roll 3 from global square 50
    # - opponent roll 2 from global square 51
    risk = _token_capture_risk(game, 0, 1)

    assert risk == 2


def test_capture_risk_is_zero_on_safe_square():
    game = new_game()
    game.tokens[1] = [24, 25, -1, -1]

    risk = _token_capture_risk(game, 0, 8)

    assert risk == 0


def test_capture_risk_is_zero_in_home_stretch():
    game = new_game()
    game.tokens[1] = [24, 25, -1, -1]

    risk = _token_capture_risk(game, 0, 54)

    assert risk == 0


def test_racing_strategy_returns_none_when_no_moves():
    game = new_game()
    game.tokens[0] = [56, 56, 56, 56]

    result = choose_racing_move(
        game, 0, 2, random.Random(42)
    )

    assert result is None


def test_racing_strategy_prioritizes_finishing():
    game = new_game()
    game.tokens[0] = [56, 30, 20, 10]

    result = choose_racing_move(
        game, 0, 1, random.Random(42)
    )

    assert result == 0


def test_racing_strategy_advances_most_progressed_token():
    game = new_game()
    game.tokens[0] = [10, 30, 20, 56]

    result = choose_racing_move(
        game, 0, 2, random.Random(42)
    )

    # Token 1 is furthest along among tokens that can move.
    assert result == 1

def test_racing_strategy_breaks_progress_ties_randomly():
    game = new_game()
    game.tokens[0] = [20, 20, 10, 57]

    result = choose_racing_move(
        game, 0, 1, random.Random(42)
    )

    # Tokens 0 and 1 are tied for greatest progress.
    # Token 2 is behind, and token 3 is already finished.
    assert result in {0, 1}


def test_racing_strategy_releases_token_when_no_existing_token_can_move():
    game = new_game()
    game.tokens[0] = [56, -1, 56, 56]

    result = choose_racing_move(
        game, 0, 6, random.Random(42)
    )

    assert result == 1


def test_racing_strategy_is_reproducible():
    game = new_game()
    game.tokens[0] = [20, 20, 10, 56]

    rng1 = random.Random(123)
    rng2 = random.Random(123)

    results1 = [
        choose_racing_move(game, 0, 1, rng1)
        for _ in range(100)
    ]

    results2 = [
        choose_racing_move(game, 0, 1, rng2)
        for _ in range(100)
    ]

    assert results1 == results2


def test_balanced_strategy_returns_none_when_no_moves():
    game = new_game()
    game.tokens[0] = [56, 56, 56, 56]

    result = choose_balanced_move(
        game, 0, 2, random.Random(42)
    )

    assert result is None


def test_balanced_strategy_prioritizes_finishing():
    game = new_game()
    game.tokens[0] = [56, 0, 10, 20]
    game.tokens[1] = [29, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 1, random.Random(42)
    )

    assert result == 0


def test_balanced_strategy_prioritizes_capture():
    game = new_game()
    game.tokens[0] = [0, 10, 56, 56]
    game.tokens[1] = [29, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 3, random.Random(42)
    )

    assert result == 0



def test_balanced_strategy_escapes_danger():
    game = new_game()
    game.tokens[0] = [4, 10, 56, 56]
    game.tokens[1] = [29, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 6, random.Random(42)
    )

    # Opponent is at global square 3.
    #
    # Token 0:
    # Current square 4: opponent can capture with roll 1.
    # Destination square 10: opponent is now 7 squares behind.
    #
    # Token 1:
    # Moves from square 10 to square 16.
    # It has no immediate capture risk before or after.
    #
    # Token 0 genuinely reduces its capture risk.
    assert result == 0


def test_balanced_strategy_prefers_safe_square():
    game = new_game()
    game.tokens[0] = [6, 20, 56, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 2, random.Random(42)
    )

    assert result == 0


def test_balanced_strategy_releases_token_when_no_higher_priority_applies():
    game = new_game()
    game.tokens[0] = [-1, 10, 20, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 6, random.Random(42)
    )

    assert result == 0


def test_balanced_strategy_advances_most_progressed_token():
    game = new_game()
    game.tokens[0] = [10, 30, 20, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    result = choose_balanced_move(
        game, 0, 2, random.Random(42)
    )

    assert result == 1


def test_balanced_strategy_is_reproducible():
    game = new_game()
    game.tokens[0] = [10, 10, 20, 56]
    game.tokens[1] = [-1, -1, -1, -1]

    rng1 = random.Random(123)
    rng2 = random.Random(123)

    results1 = [
        choose_balanced_move(game, 0, 2, rng1)
        for _ in range(100)
    ]

    results2 = [
        choose_balanced_move(game, 0, 2, rng2)
        for _ in range(100)
    ]

    assert results1 == results2
