# Is Ludo a Game of Luck or Skill?

A Monte Carlo simulation project investigating how player strategy influences the probability of winning a two-player game of Ludo.

## Main Research Question

**Is Ludo a game of luck or skill? How much can player strategy influence the probability of winning?**

## Research Questions

This project aims to answer nine questions through computational experiments.

1. What is the probability of winning when both players use a Random strategy?
2. Does using a Balanced strategy improve a player's chance of winning against a Random player?
3. What happens when both players use the Balanced strategy? Does either player have an advantage?
4. Which of the five strategies has the highest overall win rate?
5. Does an Aggressive strategy outperform a Defensive strategy?
6. Is there one strategy that consistently outperforms the others, regardless of its opponent?
7. Does a strategy's performance depend on which strategy it faces?
8. How much does dice luck influence the outcome of a Ludo game?
9. Can a player using a Balanced strategy overcome an unfavourable sequence of dice rolls through better decisions?

## Planned Strategies

Five strategies are implemented for comparison:

1. **Random:** Selects a legal token move uniformly at random.
2. **Aggressive:** Prioritises capturing opponents and creating attacking opportunities.
3. **Defensive / Safe:** Prioritises protecting tokens and reducing capture risk.
4. **Racing:** Prioritises advancing tokens towards the finish.
5. **Balanced:** Combines finishing, capturing, defensive decisions, and token advancement.

## Experimental Design

The project uses three main experiments.

### Experiment 1: Establishing the Baseline

- Random vs Random
- Balanced vs Random
- Balanced vs Balanced

The objective is to investigate whether strategic decision-making provides an advantage over random play.

### Experiment 2: Comparing Strategies

A round-robin comparison of all five strategies, covering all ten unique cross-strategy matchups.

The objective is to compare win rates, examine Aggressive vs Defensive play, and investigate whether strategy effectiveness depends on the opponent.

### Experiment 3: Measuring the Influence of Luck

The dice-luck experiment records two families of measures separately:

- **Raw dice luck:** each player's number of sixes divided by their total dice rolls.
- **Situational dice luck:** the frequency of rolls offering at least one legal move, capture, finish, safe-square move, or base release, plus the average number of legal token moves available per roll.

The simulator also records which available opportunities were selected and how many third consecutive sixes were forfeited. Opportunity availability is measured from the board state before the strategy selects a move. These indicators are not combined into a weighted luck score.

The dedicated runner compares Balanced vs Random and Balanced vs Balanced, with balanced player-seat and starting-player assignments. It examines win rates in games where one side had a lower value for each luck indicator. These comparisons are descriptive associations, not proof that a particular dice outcome caused a win or loss.

## Methodology

- Simulate complete two-player Ludo games.
- Use a fair six-sided die with equal probability for each outcome.
- Use Monte Carlo simulation to estimate winning probabilities.
- Balance starting-player assignments to reduce positional bias.
- Use fixed random seeds for reproducibility.
- Calculate win rates and 95% Wilson confidence intervals.
- Analyse results using probability and statistical methods.

## Technologies

- Python
- Monte Carlo simulation
- Probability and statistical analysis
- pytest for testing
- Git and GitHub for version control

## Project Structure

- `src/` — Ludo engine, strategies, simulation, and experiment runner.
- `tests/` — Automated tests for game rules, strategies, simulation, and experiments.
- `analysis/` — Performance benchmarks and statistical analysis.
- `docs/` — Development and testing records.
- `results/` — Experiment outputs.

## Project Status

**Completed:**
- Ludo game engine and finalized rule implementation.
- Five strategy implementations.
- Full-game simulation and starting-player balancing.
- Simulation performance benchmarking.
- Round-robin experiment runner and statistical analysis.
- Raw and situational dice-luck data collection.
- Automated tests for the engine, strategies, experiments, and luck measurements.

**In progress:**
- Larger Monte Carlo experiment runs.
- Analysis and interpretation of final results.

**Upcoming:**
- Finalize the results and conclusions.
- Prepare the final project presentation and submission materials.

## Results

An exploratory dice-luck pilot has been completed with 1,000 games per matchup for Balanced vs Random and Balanced vs Balanced. The pilot output is saved in `results/`. These preliminary observations are not final conclusions; larger runs and the remaining experiments are still required.
