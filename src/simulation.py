import random

from src.ludo_engine import new_game, PLAYER_1, PLAYER_2, roll_dice, legal_moves, process_roll, end_turn

from src.strategies import (
    choose_random_move,
    choose_aggressive_move,
    choose_defensive_move,
    choose_racing_move,
    choose_balanced_move,
)

from src.ludo_engine import (
    new_game,
    PLAYER_1,
    PLAYER_2,
    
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

def assign_strategies(player1_strategy: str, player2_strategy: str):
    """
    Assign strategies to both players.

    Returns a dictionary mapping each player to its strategy function.
    """

    if player1_strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {player1_strategy}")

    if player2_strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {player2_strategy}")

    return {
        PLAYER_1: STRATEGIES[player1_strategy],
        PLAYER_2: STRATEGIES[player2_strategy],
    }



def play_game(
    player1_strategy: str,
    player2_strategy: str,
    seed: int,
    max_dice_rolls: int = 100000,
    starting_player: int = PLAYER_1,
):
    """
    Simulate one complete Ludo game.

    Returns the final GameState.
    """

    if not isinstance(max_dice_rolls, int) or max_dice_rolls <= 0:
        raise ValueError("max_dice_rolls must be a positive integer")

    if starting_player not in (PLAYER_1, PLAYER_2):
        raise ValueError("starting_player must be PLAYER_1 or PLAYER_2")

    game, dice_rng, strategy_rng = create_simulation_setup(seed)

    # Set which player starts the game.
    game.current_player = starting_player

    strategies = assign_strategies(
        player1_strategy,
        player2_strategy,
    )

    while game.winner is None:

        # Safety check to prevent an endless simulation.
        if game.total_dice_rolls >= max_dice_rolls:
            raise RuntimeError(
                f"Game exceeded the maximum of {max_dice_rolls} dice rolls"
            )

        current_player = game.current_player

        # Roll the die.
        dice_roll = roll_dice(dice_rng)

        # The third consecutive six is forfeited.
        is_third_six = (
            dice_roll == 6 and game.consecutive_sixes == 2
        )

        if is_third_six:
            selected_token_index = None

        else:
            # Find the legal moves available to the current player.
            moves = legal_moves(game, current_player, dice_roll)

            if moves:
                # Ask the player's assigned strategy to choose a token.
                strategy = strategies[current_player]

                selected_token_index = strategy(
                    game,
                    current_player,
                    dice_roll,
                    strategy_rng,
                )
            else:
                selected_token_index = None

        # Process the roll and determine whether the player gets another roll.
        extra_roll = process_roll(
            game,
            current_player,
            dice_roll,
            selected_token_index,
        )

        # Switch players only when no extra roll is earned.
        if not extra_roll:
            end_turn(game)

    return game

