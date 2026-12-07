
import random

from src.ludo_engine import new_game
from src.strategies import choose_random_move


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
