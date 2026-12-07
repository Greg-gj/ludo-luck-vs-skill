import random

from src.ludo_engine import new_game, PLAYER_1, PLAYER_2
from src.strategies import (
    choose_random_move,
    choose_aggressive_move,
    choose_defensive_move,
    choose_racing_move,
    choose_balanced_move,
)

STRATEGIES = {
    "Random": choose_random_move,
    "Aggressive": choose_aggressive_move,
    "Defensive": choose_defensive_move,
    "Racing": choose_racing_move,
    "Balanced": choose_balanced_move,
}

def create_simulation_setup(seed: int):
    """
    Create a new game and separate random number generators.

    The same seed produces the same initial random setup.
    """

    game = new_game()

    dice_rng = random.Random(seed)
    strategy_rng = random.Random(seed + 1)

    return game, dice_rng, strategy_rng