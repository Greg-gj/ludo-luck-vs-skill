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

### 5.3 ### Random Number Generator Separation

**Change made:** Updated `create_simulation_setup()` in `src/simulation.py` to use separate deterministic seed inputs for dice and strategy randomness.

- Dice RNG: `random.Random(seed)`
- Strategy RNG: `random.Random(f"strategy:{seed}")`

**Reason:** Previously, the strategy RNG for one game could use the same initial seed as the dice RNG for the next game because consecutive games use consecutive seeds. Separate seed inputs avoid this exact overlap.

**Validation:**
- Full test suite executed using `python -m pytest -v`.
- All tests passed.
- Same-seed reproducibility tests passed.

**Conclusion:** Dice and strategy randomness now use separate deterministic seed inputs while preserving reproducibility.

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

The experiment runner was tested using controlled fake games to verify its execution and data collection.

Tests verified:
- Runs the requested number of games.
- Balances all four combinations of strategy assignment and starting player.
- Correctly attributes winners to their strategies.
- Records game-level statistics.
- Generates unique, reproducible game seeds.
- Rejects unknown strategies.
- Allows identical strategies for self-play experiments.
- Rejects invalid game counts.
- Rejects non-integer and Boolean seeds.
- Correctly attributes self-play results using player identities.

**Result:** All tests passed.

## 8. Statistical Analysis Testing

### 8.1 Win-Rate Calculation

Tests verified:
- Correct calculation of win rates.
- Correct handling of zero wins.
- Correct handling of all wins.
- Rejection of invalid totals.
- Rejection of negative wins.
- Rejection of wins exceeding the total number of games.
- Rejection of non-integer inputs.

**Result:** All tests passed.

### 8.2 Wilson Confidence Intervals

Implemented Wilson score confidence intervals to quantify uncertainty in estimated win probabilities.

Tests verified:
- Correct calculation of the 95% Wilson interval.
- The estimated win rate falls within the calculated interval.
- Correct handling of zero wins.
- Correct handling of all wins.
- Rejection of invalid totals and win counts.
- Rejection of invalid confidence levels.

**Result:** All tests passed.

### 8.3 Matchup Summary Statistics

Implemented `summarise_matchup()` to calculate:
- Total games.
- Wins for each strategy.
- Win rates.
- 95% Wilson confidence intervals.

Tests verified:
- Correct aggregation of matchup results.
- Correct attribution of wins using player identities.
- Correct handling of identical strategies in self-play.
- Rejection of empty results and invalid matchup data.

**Result:** All tests passed.

### 8.4 Integration Testing

An integration test was implemented to pass actual results from `run_matchup()` into `summarise_matchup()`.

The test verified:
- Successful execution of a four-game self-play experiment.
- Correct processing of actual experiment records.
- Correct aggregation of wins.
- Win rates summing to 100%.
- Generation of Wilson confidence intervals.

**Result:** All tests passed.

## 9. Round-Robin Analysis Testing

### 9.1 Round-Robin Summary Function

Implemented `summarise_round_robin()` to aggregate the results of all ten unique matchups between the five strategies.

The function calculates:
- Overall games played by each strategy.
- Overall wins and win rates.
- 95% Wilson confidence intervals.
- Opponent-specific games, wins and win rates.
- Opponent-specific Wilson confidence intervals.

Tests verified:
- Correct aggregation of overall strategy statistics.
- Correct calculation of opponent-specific statistics.
- Correct generation of confidence intervals.
- Rejection of missing matchups.
- Rejection of duplicate matchups.

**Result:** All 5 round-robin tests passed.

### 9.2 End-to-End Round-Robin Pipeline Test

The complete round-robin pipeline was executed using 100 games per matchup.

**Configuration:**
- Strategies: Random, Aggressive, Defensive, Racing, and Balanced.
- Unique matchups: 10.
- Games per matchup: 100.
- Total games: 1,000.
- Games per strategy: 400.
- Starting-player assignments: Balanced.
- Random seed: 42.

**Preliminary results:**

| Strategy | Wins | Win rate |
|---|---:|---:|
| Balanced | 292 | 73.00% |
| Defensive | 229 | 57.25% |
| Aggressive | 206 | 51.50% |
| Racing | 145 | 36.25% |
| Random | 128 | 32.00% |

**Opponent-specific results:**

| Strategy | Opponent | Wins | Win rate |
|---|---|---:|---:|
| Balanced | Aggressive | 67/100 | 67.00% |
| Balanced | Defensive | 68/100 | 68.00% |
| Balanced | Racing | 73/100 | 73.00% |
| Balanced | Random | 84/100 | 84.00% |
| Defensive | Aggressive | 62/100 | 62.00% |
| Defensive | Racing | 63/100 | 63.00% |
| Defensive | Random | 72/100 | 72.00% |
| Aggressive | Racing | 63/100 | 63.00% |
| Aggressive | Random | 72/100 | 72.00% |
| Racing | Random | 44/100 | 44.00% |

**Key observations:**
- Balanced achieved the highest overall win rate in this exploratory run.
- Balanced outperformed all four other strategies in their individual matchups.
- Defensive outperformed Aggressive in their direct matchup.
- Random performed better against Racing than against the other strategies.

**Validation checks:**
- All ten matchups completed.
- Each strategy participated in four matchups.
- Each strategy had 400 games in its overall summary.
- Total wins across all strategies equalled 1,000.

**Result:** The end-to-end round-robin pipeline executed successfully and produced consistent aggregate results.

### 9.3 Interpretation and Limitations

The 1,000-game run was conducted primarily to validate the complete simulation and analysis pipeline.

The sample size is insufficient for making definitive conclusions about strategy superiority.

The observed win rates are preliminary findings and will be investigated further using larger Monte Carlo experiments.

## 10. Experiment Validation

The experiment runner, statistical analysis functions, and round-robin pipeline have been implemented and tested.

The preliminary round-robin experiment was completed successfully using 1,000 games.

Experiment 3 has also been implemented to measure raw dice frequency and situational dice opportunities separately.

The dice-luck measurement system records:
- Total dice rolls and sixes for each player.
- Normalised six frequency.
- Available capture, finishing, safe-square, and base-release opportunities.
- Opportunities actually selected by each strategy.
- Forfeited third consecutive sixes.

A pilot Experiment 3 run completed 1,000 games per matchup for Balanced vs Random and Balanced vs Balanced.

The pilot data was automatically saved in JSON format.

The strategy-ranking methodology has been defined:
- Each strategy participates in 400 games across the four other strategies.
- Strategies are ranked by overall win rate.
- 95% Wilson confidence intervals are reported.
- Opponent-specific win rates are used to investigate strategy dependency.

Remaining experimental tasks include:
- Running larger final Monte Carlo experiments.
- Analysing the relationship between dice luck and winning probability.
- Comparing strategy performance under different dice-luck conditions.
- Producing final statistical conclusions.

## 11. Known Limitations

- Aggressive strategy uses a simplified next-roll capture-opportunity calculation.
- Defensive strategy uses a simplified one-roll capture-risk calculation.
- Strategy decisions are heuristic rules and are not guaranteed to be optimal.
- The effect of dice luck will be investigated separately during the experiments.
- Preliminary round-robin results are based on a relatively small sample size and should not be treated as definitive evidence of strategy superiority.

Additional limitations will be documented as they are identified.

## 12. Current Testing Summary

The game engine, all five strategies, full-game simulation, starting-player control, experiment runner, statistical analysis functions, and round-robin analysis have been implemented and tested.

The end-to-end round-robin pipeline has also been validated using 1,000 simulated games.

All automated tests completed during these development stages passed.

Automatic result persistence and dice-luck measurement implementation have been completed and tested.

Larger Monte Carlo experiments, final dice-luck analysis, and final statistical conclusions remain pending.

The complete automated test suite currently contains 139 passing tests.

This log will be updated as development and experimentation progress.

## 13. Dice-Luck Measurement Testing

Experiment 3 records raw dice frequency and situational opportunities separately.

Situational opportunities are counted from the board state before the strategy selects its move. An opportunity is counted at most once per roll, even when several token moves of that type are available. The number of individual legal token moves is recorded separately.

### 13.1 Raw Dice Luck

The existing per-player roll and six counters are retained.

Raw six frequency is calculated as:

Number of sixes / Total dice rolls.

This allows comparison between players with different numbers of dice rolls.

### 13.2 Situational Dice Luck

The simulator records, per player:
- Rolls with at least one legal move.
- Total individual legal token move options across rolls.
- Rolls with at least one available capture.
- Rolls with at least one move that finishes a token.
- Rolls with at least one move to a safe square.
- Rolls with at least one available base release.
- Forfeited third consecutive sixes.
- Whether an available capture, finish, safe-square move, or base release was selected.

### 13.3 Automated Tests

Tests verify:
- Detection of capture, finish, safe-square, and base-release opportunities.
- Recording of selected opportunities.
- Counting of legal move options.
- Separate handling of forfeited third sixes.
- Reproducibility.
- Aggregation using total dice rolls as the denominator.
- Export of situational fields by the experiment runner.

**Result:** All dice-luck measurement and analysis tests passed.

### 13.4 Smoke Test

The dedicated dice-luck runner was executed with four games per matchup (eight games total).

This verified both matchups, summary generation, and automatic JSON output.

The temporary smoke-test output was removed after confirming that the file was written successfully.

This was a pipeline check, not a research result.

### 13.5 Exploratory Pilot Run

A pilot run completed 1,000 games for each of the two Experiment 3 matchups (2,000 games total).

The generated pilot JSON file is saved automatically in the results/ directory with a timestamped filename.

Preliminary descriptive observations:
- Balanced won 846 of 1,000 games against Random (84.6%).
- In Balanced vs Balanced, the strategy assigned to side A won 505 of 1,000 games (50.5%).
- Raw six frequencies were close to one-sixth for both sides in both matchups.
- In games where Balanced had a lower six frequency against Random, it won 388 of 505 games (76.8%).

These are pilot observations only, not final research conclusions.

## 14. Full Automated Test Suite

After implementing Experiment 3 measurements and analysis helpers, the complete project test suite was executed.

**Result: 139 tests passed.**