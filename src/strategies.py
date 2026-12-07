
import random

from src.ludo_engine import GameState, legal_moves


def choose_random_move(
    game: GameState,
    player: int,
    dice_roll: int,
    rng: random.Random
) -> int | None:
    """Choose one legal token uniformly at random.

    Returns the selected token index.
    Returns None if no legal move exists.
    """

    moves = legal_moves(game, player, dice_roll)

    if not moves:
        return None

    selected_move = rng.choice(moves)

    return selected_move[0]
