# Testing Log: Is Ludo a Game of Luck or Skill?

## 1. Purpose of Testing

The purpose of testing is to verify that the Ludo simulator follows the finalized game rules, generates legal moves, handles game events correctly, and implements each strategy according to its defined priorities.

Testing is performed incrementally before running large Monte Carlo experiments. This helps ensure that observed simulation results are not caused by programming errors.

## 2. Testing Environment

- Programming language: Python
- Testing framework: pytest
- Operating system: Windows
- Development approach: Incremental implementation with automated testing
- Version control: Git and GitHub

Exact Python and pytest versions will be recorded during the simulation validation stage.

## 3. Game Engine Testing

The game engine was tested in several stages.

### 3.1 Initial Game State

Tests verified:
- Correct initialization of both players.
- Four tokens per player, initially in base.
- Correct initial player and game statistics.
- Independent state between separate games.

**Result:** All tests passed.

### 3.2 Board Position Mapping

Tests verified:
- Correct mapping between relative and global positions.
- Different starting positions for both players.
- Correct handling of base and home-stretch positions.
- Rejection of invalid player and position inputs.
- Correct identification of safe squares.

**Result:** All tests passed.

### 3.3 Dice Generation

Tests verified:
- Dice outcomes remain between 1 and 6.
- All six outcomes can occur.
- Reproducibility when using identical random seeds.
- Approximate frequency of outcomes over repeated rolls.

**Result:** All tests passed.

### 3.4 Legal Move Generation

Tests verified:
- Tokens can leave base only on a six.
- Tokens advance according to the dice result.
- Finished tokens cannot move.
- Exact rolls are required to finish.
- Invalid dice inputs are rejected.

**Result:** All tests passed.

### 3.5 Movement, Captures and Finishing

Tests verified:
- Ordinary token movement.
- Capturing one opponent token.
- Capturing multiple opponent tokens on the same square.
- Immunity of tokens on safe squares.
- No captures in the home stretch.
- Correct token finishing and winner detection.
- Illegal moves do not change token positions.

**Result:** All tests passed.

### 3.6 Turn Management

Tests verified:
- Dice-roll statistics are recorded.
- Rolling a six grants an additional roll.
- Capturing grants an additional roll.
- A six and capture together grant only one additional roll.
- Three consecutive sixes forfeit the third roll.
- A non-six resets the consecutive-six counter.
- Turns switch correctly and turn counters update.
- A completed game cannot continue.

**Result:** All tests passed.

## 4. Strategy Testing

Each strategy is tested independently to verify that it selects legal moves and follows its defined priorities.

### 4.1 Random Strategy

Tests verified:
- Returns no move when no legal move exists.
- Selects the only available legal move when there is one.
- Never selects an illegal token.
- Produces reproducible choices with identical random seeds.

**Result:** All tests passed.

### 4.2 Aggressive Strategy

Tests verified:
- Returns no move when no legal move exists.
- Prioritizes capturing an opponent.
- Targets the most advanced opponent when multiple captures are available.
- Recognizes immediate future capture opportunities.
- Ignores opponents protected by safe squares.
- Prioritizes releasing a token when no capture or attacking opportunity exists.

**Result:** All tests passed.

### 4.3 Defensive Strategy

Tests verified:
- Returns no move when no legal move exists.
- Prioritizes finishing a token.
- Recognizes opportunities to escape immediate danger.
- Prioritizes moving onto safe squares.
- Compares capture risk between candidate moves.
- Counts distinct possible opponent dice outcomes.
- Assigns zero capture risk to safe squares and home-stretch positions.

**Result:** All tests passed.

### 4.4 Racing Strategy

Tests verified:
- Returns no move when no legal move exists.
- Prioritizes finishing a token.
- Advances the most progressed token that can legally move.
- Breaks equal-progress ties randomly.
- Releases a token when no existing token can advance.
- Produces reproducible choices with identical random seeds.

**Result:** All tests passed.

### 4.5 Balanced Strategy

Tests verified:
- Returns no move when no legal move exists.
- Prioritizes finishing a token.
- Prioritizes capturing an opponent.
- Targets the most advanced opponent when multiple captures are available.
- Recognizes opportunities to escape immediate danger.
- Prioritizes moving onto safe squares.
- Releases a token when no higher-priority action is available.
- Advances the most progressed eligible token when no higher-priority action applies.
- Produces reproducible choices with identical random seeds.

**Result:** All tests passed.

## 5. Simulation Testing

### 5.1 Full-Game Simulation

Tests verified:
- A complete game produces a valid winner.
- The winner has finished all four tokens.
- Total dice rolls match the sum of both players' roll statistics.
- Capture statistics are consistent between players.
- Identical seeds reproduce identical game results.
- Invalid strategy names are rejected.
- The maximum dice-roll safety limit prevents endless simulations.

**Result:** All tests passed.

### 5.2 Starting Player Control

Tests verified:
- Player 1 can be selected as the starting player.
- Player 2 can be selected as the starting player.
- Player 1 remains the default starting player when no selection is provided.
- Invalid starting-player values raise a ValueError.

**Result:** All tests passed.

## 6. Simulation Performance Benchmark

A performance benchmark was conducted to measure the simulation speed across all ten unique matchups between the five strategies.

**Benchmark configuration:**
- 5 strategies: Random, Aggressive, Defensive, Racing, and Balanced.
- 10 unique strategy matchups.
- 10,000 games per matchup.
- 100,000 total simulated games.

**Results:**

| Matchup | Games per second | Execution time |
|---|---:|---:|
| Random vs Aggressive | 441.87 | 22.63 s |
| Random vs Defensive | 441.19 | 22.67 s |
| Random vs Racing | 797.69 | 12.54 s |
| Random vs Balanced | 533.88 | 18.73 s |
| Aggressive vs Defensive | 298.43 | 33.51 s |
| Aggressive vs Racing | 474.23 | 21.09 s |
| Aggressive vs Balanced | 310.48 | 32.21 s |
| Defensive vs Racing | 473.30 | 21.13 s |
| Defensive vs Balanced | 338.30 | 29.56 s |
| Racing vs Balanced | 570.81 | 17.52 s |

**Key observations:**
- Fastest matchup: Random vs Racing (797.69 games/second).
- Slowest matchup: Aggressive vs Defensive (298.43 games/second).
- Matchups involving more computationally intensive strategies generally required more simulation time.
- The benchmark completed all 100,000 games successfully.

**Total execution time:** Approximately 231.59 seconds (3 minutes and 52 seconds).

**Result:** The simulation performance was considered sufficient for proceeding with larger Monte Carlo experiments using a single process. Multiprocessing was not considered necessary at this stage.

## 7. Experiment Runner Testing

The balanced experiment runner was tested using controlled fake games to verify its execution and data collection.

Tests verified:
- Runs the requested number of games.
- Balances all four combinations of strategy assignment and starting player.
- Correctly attributes winners to their strategies.
- Records game-level statistics.
- Generates unique, reproducible game seeds.
- Rejects unknown strategies.
- Rejects identical strategies.
- Rejects invalid game counts.
- Rejects non-integer and Boolean seeds.

**Result:** All tests passed.

## 8. Experiment Validation

The experiment runner has been implemented, but full experimental validation remains pending.

Planned checks include:
- Correct execution of all ten strategy matchups.
- Consistent sample sizes.
- Balanced strategy assignments and starting-player conditions.
- Independent random seeds.
- Correct aggregation of game outcomes.
- Correct calculation of win rates.
- Verification of 95% Wilson confidence intervals.
- Validation of saved experimental data.

Large Monte Carlo experiments will begin only after these checks are completed.

## 9. Known Limitations

- Aggressive strategy uses a simplified next-roll capture-opportunity calculation.
- Defensive strategy uses a simplified one-roll capture-risk calculation.
- Strategy decisions are heuristic rules and are not guaranteed to be optimal.
- The effect of dice luck will be investigated separately during the experiments.

Additional limitations will be documented as they are identified.

## 10. Current Testing Summary

The game engine, all five strategies, full-game simulation, starting-player control, and balanced experiment runner have been implemented and tested.

All automated tests completed during these development stages passed.

Statistical validation and the full Monte Carlo experiments remain pending.

This log will be updated as development and experimentation progress.