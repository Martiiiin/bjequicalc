# Blackjack EV Calculator

Python simulator for calculating Expected Values (EV) in blackjack. Tests different betting strategies and game conditions.

## Overview

This simulates blackjack hands to measure strategy profitability. Focuses on card counting and bet spreading. Runs basic strategy with the Hi-Lo counting system and evaluates expected values over thousands of hands.

## Features

- **Multi-Deck Simulation**: Configurable deck count (default: 6)
- **Card Counting**: Hi-Lo system with true count calculation
- **Basic Strategy**: Includes hard totals (8-17), soft totals (A-2 through A-9), pair splitting, surrender, and double down
- **Bet Spreading**: Varies bet size based on true count
- **EV Calculation**: Calculates expected value per hand over large samples
- **Deck Penetration Control**: Sets how deep into the shoe before reshuffling

## Project Structure

```
bjequicalc/
├── main.py           # Entry point with simulation runners
├── deck.py           # Card, Deck, and MultiDeck classes
├── hand.py           # Hand evaluation and management
├── play.py           # Game logic, branching, and result tracking
├── basicstrategy.py  # Basic strategy decision tables
├── context.py        # Game state context management
└── error.py          # Custom exceptions
```

## Core Components

### Card & Deck Management (`deck.py`)
- **Card**: Individual cards with rank and suit
- **MultiDeck**: Handles multiple decks—shuffling, dealing, and card counting
- **Hi-Lo Count**: Running count and true count calculation

### Hand Evaluation (`hand.py`)
Evaluates hard and soft hand values. Detects pairs and blackjacks. Handles splits.

### Game Play (`play.py`)
- **Branch**: A single playing decision path
- **Play**: Tracks all branches (splits) of one hand
- **ResultTracker**: Accumulates results, calculates EV

### Strategy (`basicstrategy.py`)
Basic strategy decision tables. Filters actions by context (no surrender after split).

## Usage

### Basic EV Calculation

```python
from main import get_ev

# Calculate EV with:
# - Minimum bet: $5
# - Bet spread: 6x (bet $30 when count is favorable)
# - Deck penetration: 4 decks dealt before reshuffling
ev = get_ev(min_bet=5, spread=6, deckpen=4)
```

### Parameters

- **min_bet**: Base betting unit (e.g., $5)
- **spread**: Multiplier applied when true count > 1.5 (e.g., spread=6 means bet 6x base)
- **deckpen**: Number of decks to deal before reshuffling (e.g., 4 out of 6 decks)

### Running Simulations

The main script runs 500,000 hands by default and prints progress every 1,000 hands:

```bash
python main.py
```

Output includes:
- Cumulative profit
- Number of hands played
- Expected Value (EV)

## Key Concepts

### Expected Value (EV)
Average profit or loss per hand. Positive EV means profitable.

### True Count
Running count divided by remaining decks. Determines bet size:
- True count ≤ 1.5: Bet minimum
- True count > 1.5: Bet minimum × spread

### Bet Spreading
Vary bet size based on count. Bet more when the deck favors you, less when it doesn't.

### Deck Penetration
How deep into the shoe before reshuffling. Deeper penetration helps counters by allowing more extreme counts.

## Example Results

Sample output:

```
cummulated_profit: 1250.5, nplays: 100000, ev: 0.0125
```

Total profit: $1,250.50 over 100,000 hands. EV: $0.0125 per hand (1.25%).

## Implementation Details

### Card Counting (Hi-Lo System)
- Low cards (2-6): +1
- Neutral cards (7-9): 0
- High cards (10, J, Q, K, A): -1

### Basic Strategy Decisions
The simulator follows optimal basic strategy for:
- **Stand**: Stop taking cards
- **Hit**: Take another card
- **Double**: Double bet and take exactly one more card
- **Split**: Split pairs into two separate hands
- **Surrender**: Forfeit half the bet (when allowed)

### Branch Simulation
When splitting pairs, the simulator creates separate branches for each hand. This tracks total profit across all splits.

## Testing Functions

- `test_blackjack_density_with_count()`: Checks that blackjack frequency increases with positive counts
- `test_ev_TT_stand_vs_split()`: Compares EV of standing vs. splitting tens

## Dependencies

- `numpy`: For efficient array operations and deck management
- `matplotlib`: For plotting EV curves (optional, commented out in main.py)

## Future Enhancements

- Different rule variations (dealer hits soft 17, blackjack payout changes)
- Additional counting systems (KO, Omega II)
- Bankroll management and risk of ruin
- Multi-threaded simulations
- Insurance decisions
- Side bet analysis
