import random

from src.ludo_engine import (
    new_game, PLAYER_1, PLAYER_2, BASE_POSITION, FINISHED_POSITION,
    TRACK_LENGTH, SAFE_SQUARES, global_position, roll_dice, legal_moves,
    process_roll, end_turn,
)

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




def _record_roll_opportunities(game, player, moves, forfeited_third_six=False):
    """Record opportunities visible before the strategy chooses a move."""
    stats = game.situational_stats[player]

    if forfeited_third_six:
        stats["forfeited_third_sixes"] += 1
        return {
            "capture": False, "finish": False,
            "safe_square": False, "base_release": False,
        }

    stats["legal_move_options"] += len(moves)
    if moves:
        stats["rolls_with_legal_moves"] += 1

    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
    opponent_global_positions = {
        global_position(opponent, position)
        for position in game.tokens[opponent]
    }

    capture_available = False
    finish_available = False
    safe_square_available = False
    base_release_available = False

    for token_index, destination in moves:
        old_position = game.tokens[player][token_index]

        if old_position == BASE_POSITION and destination == 0:
            base_release_available = True

        if destination == FINISHED_POSITION:
            finish_available = True

        if 0 <= destination < TRACK_LENGTH:
            square = global_position(player, destination)
            if square in SAFE_SQUARES:
                safe_square_available = True
            elif square in opponent_global_positions:
                capture_available = True

    for flag, key in (
        (capture_available, "capture_opportunities"),
        (finish_available, "finish_opportunities"),
        (safe_square_available, "safe_square_opportunities"),
        (base_release_available, "base_release_opportunities"),
    ):
        if flag:
            stats[key] += 1

    return {
        "capture": capture_available,
        "finish": finish_available,
        "safe_square": safe_square_available,
        "base_release": base_release_available,
    }


def _record_selected_opportunity(game, player, moves, selected_token_index):
    """Record which measured opportunity the chosen move actually used."""
    if selected_token_index is None:
        return

    selected = next(
        (move for move in moves if move[0] == selected_token_index),
        None,
    )
    if selected is None:
        return  # process_roll performs the authoritative legality validation.

    _, destination = selected
    old_position = game.tokens[player][selected_token_index]
    stats = game.situational_stats[player]

    if destination == FINISHED_POSITION:
        stats["finish_opportunities_taken"] += 1

    if old_position == BASE_POSITION and destination == 0:
        stats["base_releases_taken"] += 1

    if 0 <= destination < TRACK_LENGTH:
        square = global_position(player, destination)
        if square in SAFE_SQUARES:
            stats["safe_square_moves_taken"] += 1
        else:
            opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
            if any(
                global_position(opponent, position) == square
                for position in game.tokens[opponent]
            ):
                stats["capture_opportunities_taken"] += 1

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
            moves = []
            selected_token_index = None
            _record_roll_opportunities(
                game, current_player, moves, forfeited_third_six=True
            )

        else:
            # Inspect opportunities from the pre-move board state, before
            # asking the strategy to select a token.
            moves = legal_moves(game, current_player, dice_roll)
            _record_roll_opportunities(game, current_player, moves)

            if moves:
                strategy = strategies[current_player]
                selected_token_index = strategy(
                    game, current_player, dice_roll, strategy_rng,
                )
            else:
                selected_token_index = None

            _record_selected_opportunity(
                game, current_player, moves, selected_token_index
            )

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

