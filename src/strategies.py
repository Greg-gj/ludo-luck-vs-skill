
import random

from src.ludo_engine import GameState, legal_moves
from src.ludo_engine import global_position, SAFE_SQUARES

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

def _captured_opponent_positions(game, player, destination):
    """Return opponent token positions captured by this candidate move."""
    if destination < 0 or destination >= 52:
        return []

    landing_square = global_position(player, destination)

    if landing_square in SAFE_SQUARES:
        return []

    opponent = 1 - player
    captured_positions = []

    for opponent_position in game.tokens[opponent]:
        if 0 <= opponent_position <= 51:
            opponent_square = global_position(opponent, opponent_position)

            if opponent_square == landing_square:
                captured_positions.append(opponent_position)

    return captured_positions


def _count_attack_rolls(game, player, destination):
    """Count distinct next die outcomes that could capture an opponent."""
    if destination < 0 or destination >= 52:
        return 0

    opponent = 1 - player

    opponent_squares = {
        global_position(opponent, position)
        for position in game.tokens[opponent]
        if 0 <= position <= 51
    }

    current_square = global_position(player, destination)
    possible_attack_rolls = 0

    for next_roll in range(1, 7):
        landing_square = (current_square + next_roll) % 52

        if landing_square in SAFE_SQUARES:
            continue

        if landing_square in opponent_squares:
            possible_attack_rolls += 1

    return possible_attack_rolls


def choose_aggressive_move(game, player, dice_roll, rng):
    """Choose a legal move using the Aggressive strategy."""
    moves = legal_moves(game, player, dice_roll)

    if not moves:
        return None

    # First priority: capture an opponent token.
    capture_options = []

    for token_index, destination in moves:
        captured_positions = _captured_opponent_positions(
            game, player, destination
        )

        if captured_positions:
            most_advanced_target = max(captured_positions)
            capture_options.append((token_index, most_advanced_target))

    if capture_options:
        best_target_position = max(
            target_position for _, target_position in capture_options
        )

        best_moves = [
            token_index
            for token_index, target_position in capture_options
            if target_position == best_target_position
        ]

        return rng.choice(best_moves)

    # Second priority: create future capture opportunities.
    attack_options = []

    for token_index, destination in moves:
        attack_rolls = _count_attack_rolls(
            game, player, destination
        )
        attack_options.append((token_index, destination, attack_rolls))

    best_attack_score = max(score for _, _, score in attack_options)

    if best_attack_score > 0:
        best_moves = [
            token_index
            for token_index, _, score in attack_options
            if score == best_attack_score
        ]

        return rng.choice(best_moves)

    # Third priority: release a token from base.
    release_options = [
        token_index
        for token_index, destination in moves
        if game.tokens[player][token_index] == -1
    ]

    if release_options:
        return rng.choice(release_options)

    # Final priority: advance an existing token.
    return rng.choice([token_index for token_index, _ in moves])


def _token_capture_risk(game, player, token_position):
    """Count distinct opponent die outcomes that could capture this token."""
    if not 0 <= token_position <= 51:
        return 0

    target_square = global_position(player, token_position)

    if target_square in SAFE_SQUARES:
        return 0

    opponent = 1 - player
    dangerous_rolls = set()

    for opponent_position in game.tokens[opponent]:
        if 0 <= opponent_position <= 51:
            opponent_square = global_position(
                opponent, opponent_position
            )

            distance = (target_square - opponent_square) % 52

            if 1 <= distance <= 6:
                dangerous_rolls.add(distance)

    return len(dangerous_rolls)


def _total_capture_risk(game, player, positions):
    """Add the immediate capture risks across all of a player's tokens."""
    return sum(
        _token_capture_risk(game, player, position)
        for position in positions
    )


def choose_defensive_move(game, player, dice_roll, rng):
    """Choose a legal move using the Defensive strategy."""
    moves = legal_moves(game, player, dice_roll)

    if not moves:
        return None

    # Priority 1: Finish a token.
    finishing_moves = [
        token_index
        for token_index, destination in moves
        if destination == 57
    ]

    if finishing_moves:
        return rng.choice(finishing_moves)

    # Priority 2: Escape immediate danger.
    escape_options = []

    for token_index, destination in moves:
        current_position = game.tokens[player][token_index]

        old_risk = _token_capture_risk(
            game, player, current_position
        )

        new_risk = _token_capture_risk(
            game, player, destination
        )

        risk_reduction = old_risk - new_risk

        if risk_reduction > 0:
            escape_options.append((token_index, risk_reduction))

    if escape_options:
        greatest_reduction = max(
            reduction for _, reduction in escape_options
        )

        best_moves = [
            token_index
            for token_index, reduction in escape_options
            if reduction == greatest_reduction
        ]

        return rng.choice(best_moves)

    # Priority 3: Move to a safe square.
    safe_moves = [
        token_index
        for token_index, destination in moves
        if (
            0 <= destination <= 51
            and global_position(player, destination) in SAFE_SQUARES
        )
    ]

    if safe_moves:
        return rng.choice(safe_moves)

    # Priority 4: Minimize total capture risk.
    risk_options = []

    for token_index, destination in moves:
        new_positions = list(game.tokens[player])
        new_positions[token_index] = destination

        total_risk = _total_capture_risk(
            game, player, new_positions
        )

        risk_options.append((token_index, total_risk))

    lowest_risk = min(risk for _, risk in risk_options)

    best_moves = [
        token_index
        for token_index, risk in risk_options
        if risk == lowest_risk
    ]

    # Priority 5: Prefer releasing a token if risk is tied.
    release_moves = [
        token_index
        for token_index in best_moves
        if game.tokens[player][token_index] == -1
    ]

    if release_moves:
        return rng.choice(release_moves)

    # Priority 6: Advance an existing token.
    return rng.choice(best_moves)


def choose_racing_move(game, player, dice_roll, rng):
    """Choose a legal move using the Racing strategy."""
    moves = legal_moves(game, player, dice_roll)

    if not moves:
        return None

    # Priority 1: Finish a token whenever possible.
    finishing_moves = [
        token_index
        for token_index, destination in moves
        if destination == 57
    ]

    if finishing_moves:
        return rng.choice(finishing_moves)

    # Priority 2: Advance the existing token closest to finishing.
    existing_token_moves = [
        (token_index, game.tokens[player][token_index])
        for token_index, destination in moves
        if game.tokens[player][token_index] >= 0
    ]

    if existing_token_moves:
        furthest_progress = max(
            position for _, position in existing_token_moves
        )

        best_moves = [
            token_index
            for token_index, position in existing_token_moves
            if position == furthest_progress
        ]

        return rng.choice(best_moves)

    # Priority 3: Release a token from base if no existing
    # token can advance.
    release_moves = [
        token_index
        for token_index, destination in moves
        if game.tokens[player][token_index] == -1
    ]

    if release_moves:
        return rng.choice(release_moves)

    return None

def choose_balanced_move(game, player, dice_roll, rng):
    """Choose a legal move using the Balanced strategy."""
    moves = legal_moves(game, player, dice_roll)

    if not moves:
        return None

    # Priority 1: Finish a token.
    finishing_moves = [
        token_index
        for token_index, destination in moves
        if destination == 57
    ]

    if finishing_moves:
        return rng.choice(finishing_moves)

    # Priority 2: Capture an opponent.
    capture_moves = []

    for token_index, destination in moves:
        captured_positions = _captured_opponent_positions(
            game, player, destination
        )

        if captured_positions:
            most_advanced_target = max(captured_positions)
            capture_moves.append(
                (token_index, most_advanced_target)
            )

    if capture_moves:
        best_target = max(
            target for _, target in capture_moves
        )

        best_moves = [
            token_index
            for token_index, target in capture_moves
            if target == best_target
        ]

        return rng.choice(best_moves)

    # Priority 3: Escape immediate danger.
    escape_options = []

    for token_index, destination in moves:
        old_position = game.tokens[player][token_index]

        old_risk = _token_capture_risk(
            game, player, old_position
        )

        new_risk = _token_capture_risk(
            game, player, destination
        )

        reduction = old_risk - new_risk

        if reduction > 0:
            escape_options.append((token_index, reduction))

    if escape_options:
        greatest_reduction = max(
            reduction for _, reduction in escape_options
        )

        best_moves = [
            token_index
            for token_index, reduction in escape_options
            if reduction == greatest_reduction
        ]

        return rng.choice(best_moves)

    # Priority 4: Move to a safe square.
    safe_moves = [
        token_index
        for token_index, destination in moves
        if (
            0 <= destination <= 51
            and global_position(player, destination) in SAFE_SQUARES
        )
    ]

    if safe_moves:
        return rng.choice(safe_moves)

    # Priority 5: Release a token from base.
    release_moves = [
        token_index
        for token_index, destination in moves
        if game.tokens[player][token_index] == -1
    ]

    if release_moves:
        return rng.choice(release_moves)

    # Priority 6: Advance the token closest to finishing.
    furthest_progress = max(
        game.tokens[player][token_index]
        for token_index, _ in moves
    )

    best_moves = [
        token_index
        for token_index, destination in moves
        if game.tokens[player][token_index] == furthest_progress
    ]

    return rng.choice(best_moves)

