
from src.simulation import play_game, STRATEGIES
from src.ludo_engine import PLAYER_1, PLAYER_2


def run_matchup(strategy_a, strategy_b, number_of_games, seed):
    if strategy_a not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy_a}")

    if strategy_b not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy_b}")

    if (
        not isinstance(number_of_games, int)
        or isinstance(number_of_games, bool)
        or number_of_games <= 0
        or number_of_games % 4 != 0
    ):
        raise ValueError("number_of_games must be a positive integer divisible by 4")

    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")

    conditions = [
        (strategy_a, strategy_b, PLAYER_1),
        (strategy_a, strategy_b, PLAYER_2),
        (strategy_b, strategy_a, PLAYER_1),
        (strategy_b, strategy_a, PLAYER_2),
    ]

    results = []

    for game_index in range(number_of_games):
        condition_index = game_index % 4

        player1_strategy, player2_strategy, starting_player = (
            conditions[condition_index]
        )

        game_seed = seed + game_index

        game = play_game(
            player1_strategy=player1_strategy,
            player2_strategy=player2_strategy,
            seed=game_seed,
            starting_player=starting_player,
        )

        # Strategy A is Player 1 in conditions 1 and 2,
        # and Player 2 in conditions 3 and 4.
        if condition_index < 2:
            strategy_a_player = PLAYER_1
            strategy_b_player = PLAYER_2
        else:
            strategy_a_player = PLAYER_2
            strategy_b_player = PLAYER_1

        if game.winner == strategy_a_player:
            winner_strategy = strategy_a
        else:
            winner_strategy = strategy_b

        winner_player = 1 if game.winner == PLAYER_1 else 2

        stats_a = game.player_stats[strategy_a_player]
        stats_b = game.player_stats[strategy_b_player]
        situational = getattr(game, "situational_stats", {PLAYER_1: {}, PLAYER_2: {}})
        luck_a = situational.get(strategy_a_player, {})
        luck_b = situational.get(strategy_b_player, {})

        result = {
            "game_id": game_index + 1,
            "seed": game_seed,
            "strategy_a": strategy_a,
            "strategy_b": strategy_b,
            "strategy_a_player": (
                1 if strategy_a_player == PLAYER_1 else 2
            ),
            "starting_player": (
                1 if starting_player == PLAYER_1 else 2
            ),
            "winner": winner_strategy,
            "winner_player": winner_player,
            "total_turns": game.total_turns,
            "total_dice_rolls": game.total_dice_rolls,
            "strategy_a_rolls": stats_a["rolls"],
            "strategy_b_rolls": stats_b["rolls"],
            "strategy_a_sixes": stats_a["sixes"],
            "strategy_b_sixes": stats_b["sixes"],
            "strategy_a_captures": stats_a["captures"],
            "strategy_b_captures": stats_b["captures"],
            "strategy_a_times_captured": stats_a["times_captured"],
            "strategy_b_times_captured": stats_b["times_captured"],
            "strategy_a_tokens_finished": stats_a["tokens_finished"],
            "strategy_b_tokens_finished": stats_b["tokens_finished"],
            # Raw dice luck: six counts and roll denominators are recorded above.
            # Situational measures count rolls with at least one such opportunity.
            **{
                f"strategy_a_{key}": luck_a.get(key, 0)
                for key in (
                    "rolls_with_legal_moves", "legal_move_options",
                    "capture_opportunities", "finish_opportunities",
                    "safe_square_opportunities", "base_release_opportunities",
                    "forfeited_third_sixes", "capture_opportunities_taken",
                    "finish_opportunities_taken", "safe_square_moves_taken",
                    "base_releases_taken",
                )
            },
            **{
                f"strategy_b_{key}": luck_b.get(key, 0)
                for key in (
                    "rolls_with_legal_moves", "legal_move_options",
                    "capture_opportunities", "finish_opportunities",
                    "safe_square_opportunities", "base_release_opportunities",
                    "forfeited_third_sixes", "capture_opportunities_taken",
                    "finish_opportunities_taken", "safe_square_moves_taken",
                    "base_releases_taken",
                )
            },
        }

        results.append(result)

    return results
