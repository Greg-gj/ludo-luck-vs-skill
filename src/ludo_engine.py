 
from dataclasses import dataclass, field
import random


# ============================================================
# 1A. BOARD CONSTANTS
# ============================================================

TRACK_LENGTH = 52
HOME_STRETCH_LENGTH = 6
TOKENS_PER_PLAYER = 4

BASE_POSITION = -1
FINISHED_POSITION = 57

PLAYER_1 = 0
PLAYER_2 = 1

PLAYERS = (PLAYER_1, PLAYER_2)

START_POSITIONS = {
    PLAYER_1: 0,
    PLAYER_2: 26,
}

SAFE_SQUARES = {0, 8, 13, 21, 26, 34, 39, 47}


# ============================================================
# 1B. DICE CONFIGURATION
# ============================================================

DICE_SIDES = 6


def create_dice_rng(seed: int) -> random.Random:
    """
    Creates an independent random number generator
    for dice outcomes.
    """
    return random.Random(seed)


def roll_dice(rng: random.Random) -> int:
    """
    Rolls one fair six-sided die.

    Each outcome from 1 to 6 has probability 1/6.
    """
    return rng.randint(1, DICE_SIDES)

# ============================================================
# 2. GAME STATE
# ============================================================

@dataclass
class GameState:
    """
    Stores the current state of a two-player Ludo game.

    Token positions are relative to each player's starting square.

    Position meanings:
        -1     : Token in base
         0-51  : Outer track
         52-56 : Home stretch
         57    : Token finished
    """

    # Four token positions for each player.
    # Initially, all tokens are in base.
    tokens: list[list[int]] = field(
        default_factory=lambda: [
            [BASE_POSITION] * TOKENS_PER_PLAYER
            for _ in PLAYERS
        ]
    )

    # Player whose turn it currently is.
    current_player: int = PLAYER_1

    # Number of consecutive sixes rolled by the current player.
    consecutive_sixes: int = 0

    # Winning player, or None if the game is ongoing.
    winner: int | None = None

    # Overall game statistics.
    total_turns: int = 0
    total_dice_rolls: int = 0

    # Player-specific statistics.
    player_stats: dict = field(
        default_factory=lambda: {
            player: {
                "rolls": 0,
                "sixes": 0,
                "captures": 0,
                "times_captured": 0,
                "tokens_finished": 0,
            }
            for player in PLAYERS
        }
    )

    # Situational dice-luck measurements. Opportunity counters count rolls
    # on which at least one move of that type was available.
    situational_stats: dict = field(
        default_factory=lambda: {
            player: {
                "rolls_with_legal_moves": 0,
                "legal_move_options": 0,
                "capture_opportunities": 0,
                "finish_opportunities": 0,
                "safe_square_opportunities": 0,
                "base_release_opportunities": 0,
                "forfeited_third_sixes": 0,
                "capture_opportunities_taken": 0,
                "finish_opportunities_taken": 0,
                "safe_square_moves_taken": 0,
                "base_releases_taken": 0,
            }
            for player in PLAYERS
        }
    )

def record_dice_roll(game: GameState, player: int, dice_roll: int) -> bool:
    """Record a dice roll.

    Returns True if the roll is a forfeited third consecutive six.
    """
    if player not in PLAYERS:
        raise ValueError("Invalid player.")

    if not isinstance(dice_roll, int) or not 1 <= dice_roll <= DICE_SIDES:
        raise ValueError("Dice roll must be an integer between 1 and 6.")

    game.total_dice_rolls += 1
    game.player_stats[player]["rolls"] += 1

    if dice_roll == 6:
        game.player_stats[player]["sixes"] += 1
        game.consecutive_sixes += 1

        if game.consecutive_sixes == 3:
            return True

    else:
        game.consecutive_sixes = 0

    return False

# ============================================================
# 3. GLOBAL POSITION CONVERSION
# ============================================================

def global_position(player: int, position: int) -> int | None:
    """
    Converts a player's relative token position into
    its global position on the shared 52-square track.

    Returns None for:
        - Tokens in base.
        - Tokens in the home stretch.
        - Finished tokens.

    Raises ValueError for invalid player IDs or positions.
    """

    if player not in PLAYERS:
        raise ValueError(f"Invalid player: {player}")

    if not BASE_POSITION <= position <= FINISHED_POSITION:
        raise ValueError(f"Invalid token position: {position}")

    # Base, home stretch, and finished positions
    # do not occupy the shared outer track.
    if position == BASE_POSITION or position >= TRACK_LENGTH:
        return None

    starting_square = START_POSITIONS[player]

    return (starting_square + position) % TRACK_LENGTH



# ============================================================
# 4. NEW GAME INITIALIZATION
# ============================================================

def new_game() -> GameState:
    """
    Creates and returns a fresh Ludo game state.

    Initial conditions:
        - All eight tokens are in base.
        - Player 1 starts.
        - No consecutive sixes.
        - No winner.
        - All statistics are zero.
    """

    return GameState()


# ============================================================
# 5. LEGAL-MOVE GENERATION
# ============================================================

def legal_moves(
    game: GameState,
    player: int,
    dice_roll: int
) -> list[tuple[int, int]]:
    """
    Returns every individually legal token move.

    Each move is represented as:
        (token_index, destination_position)

    Rules:
        - Tokens in base require a six to enter.
        - A six can also advance an existing token.
        - Tokens cannot move beyond position 57.
        - Exact rolls are required to finish.
        - Finished tokens cannot move.
        - A completed game has no legal moves.

    This function only identifies legal moves.
    It does not execute moves or select a strategy.
    """

    if player not in PLAYERS:
        raise ValueError(f"Invalid player: {player}")

    if not isinstance(dice_roll, int) or not 1 <= dice_roll <= DICE_SIDES:
        raise ValueError(f"Invalid dice roll: {dice_roll}")

    if game.winner is not None:
        return []

    moves = []

    player_tokens = game.tokens[player]

    for token_index, position in enumerate(player_tokens):

        # Case 1: Token is in base.
        if position == BASE_POSITION:

            if dice_roll == 6:
                moves.append((token_index, 0))

            continue

        # Case 2: Token has already finished.
        if position == FINISHED_POSITION:
            continue

        # Case 3: Token is on the track or in home stretch.
        destination = position + dice_roll

        # Only allow moves that do not exceed position 57.
        if destination <= FINISHED_POSITION:
            moves.append((token_index, destination))

    return moves


# ============================================================
# 6. MOVE EXECUTION, CAPTURES AND FINISHING
# ============================================================

def execute_move(
    game: GameState,
    player: int,
    token_index: int,
    dice_roll: int
) -> int:
    """
    Executes a selected legal token move.

    Returns:
        Number of opponent tokens captured (0 or more).

    Handles:
        - Token movement.
        - Safe-square immunity.
        - Capturing one or multiple opponent tokens.
        - Returning captured tokens to base.
        - Updating capture statistics.
        - Token finishing.
        - Winner detection.

    Raises ValueError if the selected move is illegal.

    Does not handle turn transitions or additional rolls.
    """

    if player not in PLAYERS:
        raise ValueError(f"Invalid player: {player}")

    if not isinstance(token_index, int) or not 0 <= token_index < TOKENS_PER_PLAYER:
        raise ValueError(f"Invalid token index: {token_index}")

    # Ask the engine to verify that the selected token
    # has a legal move for this dice outcome.
    available_moves = legal_moves(game, player, dice_roll)

    selected_move = next(
        (move for move in available_moves if move[0] == token_index),
        None
    )

    if selected_move is None:
        raise ValueError(
            f"Token {token_index} cannot legally move "
            f"for player {player} with dice roll {dice_roll}"
        )

    destination = selected_move[1]

    # Execute the movement.
    game.tokens[player][token_index] = destination

    # Update finishing statistics.
    if destination == FINISHED_POSITION:

        game.player_stats[player]["tokens_finished"] += 1

        # Check whether all four tokens have finished.
        if all(
            position == FINISHED_POSITION
            for position in game.tokens[player]
        ):
            game.winner = player

    # Home-stretch and finished positions cannot be captured.
    if destination >= TRACK_LENGTH:
        return 0

    # Convert the destination to its global board coordinate.
    destination_global = global_position(player, destination)

    # Safe squares provide immunity from capture.
    if destination_global in SAFE_SQUARES:
        return 0

    # Check the opponent's tokens for captures.
    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1

    captured_count = 0

    for opponent_token_index, opponent_position in enumerate(
        game.tokens[opponent]
    ):

        # Only tokens on the shared outer track can be captured.
        if 0 <= opponent_position < TRACK_LENGTH:

            opponent_global = global_position(
                opponent,
                opponent_position
            )

            if opponent_global == destination_global:

                # Return the captured token to base.
                game.tokens[opponent][opponent_token_index] = BASE_POSITION

                captured_count += 1

    # Update capture statistics.
    if captured_count > 0:

        game.player_stats[player]["captures"] += captured_count

        game.player_stats[opponent]["times_captured"] += captured_count

    return captured_count


def process_roll(
    game: GameState,
    player: int,
    dice_roll: int,
    selected_token_index: int | None = None
) -> bool:
    """Process one dice roll and any resulting token movement.

    Returns True if the player gets another roll.
    Returns False if the player's turn should end.

    The strategy selects the token; this function only enforces rules.
    """

    if player != game.current_player:
        raise ValueError("It is not this player's turn.")

    if game.winner is not None:
        raise ValueError("The game has already ended.")

    # Record the roll and check whether this is the third consecutive six.
    forfeited = record_dice_roll(game, player, dice_roll)

    # A third consecutive six is forfeited.
    if forfeited:
        if selected_token_index is not None:
            raise ValueError("A forfeited roll cannot move a token.")
        return False

    # Find all legal token moves.
    moves = legal_moves(game, player, dice_roll)

    captured_count = 0

    if moves:
        # A strategy must select a token when legal moves exist.
        if selected_token_index is None:
            raise ValueError("A legal move exists, but no token was selected.")

        # Make sure the selected token has a legal move.
        if not any(move[0] == selected_token_index for move in moves):
            raise ValueError("The selected token does not have a legal move.")

        captured_count = execute_move(
            game,
            player,
            selected_token_index,
            dice_roll
        )

    else:
        # No legal moves means no token should be selected.
        if selected_token_index is not None:
            raise ValueError("No legal move exists.")

    # The game ends immediately if a player finishes all four tokens.
    if game.winner is not None:
        return False

    # A six OR a capture grants one additional roll.
    if dice_roll == 6 or captured_count > 0:
        return True

    return False


def end_turn(game: GameState) -> None:
    """End the current player's turn and switch to the other player."""

    if game.winner is not None:
        return

    game.total_turns += 1

    if game.current_player == PLAYER_1:
        game.current_player = PLAYER_2
    else:
        game.current_player = PLAYER_1

    game.consecutive_sixes = 0
