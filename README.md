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

Investigate how dice outcomes influence game results and whether Balanced decision-making can compensate for unfavourable dice luck.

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
- Ludo game engine and rule implementation.
- Five strategy implementations.
- Full-game simulation.
- Starting-player balancing.
- Simulation performance benchmarking.
- Experiment runner and automated tests.

**In progress:**
- Statistical analysis functions.
- Experiment validation and final experimental design.

**Upcoming:**
- Run the Monte Carlo experiments.
- Analyse and interpret results.
- Prepare the final project presentation and submission.

## Results

Experiment results and conclusions will be added after the simulations have been completed.
