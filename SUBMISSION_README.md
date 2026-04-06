# 🧠 Othello AI Bot (Python)

## 📌 Overview

This project implements an intelligent Othello player in Python.  
The bot connects to a Java-based Othello game server over TCP sockets and competes against another player (a random player).

The main goals of this implementation are:

- Always return **valid moves**
- Successfully complete full games without crashing
- Demonstrate **strategic decision-making**
- Maintain **clean, readable, and explainable code**

---

## ⚙️ Features

### ✔️ Valid Move Generation

- Checks all 8 directions
- Ensures at least one opponent piece is flipped
- Fully compliant with Othello rules

---

### ✔️ Board Simulation

- Uses `deepcopy` to avoid mutating the original board
- Applies flips correctly across all directions

---

### ✔️ Heuristic Evaluation Function

The board is evaluated using a combination of:

- **Position Score** (from JSON config)
- **Mobility** (number of legal moves)
- **Corner Control**
- **Piece Difference** (weighted by game phase)

---

### ✔️ Minimax Algorithm

- Recursively explores possible future moves
- Assumes:
  - AI maximizes score
  - Opponent minimizes score

---

### ✔️ Alpha-Beta Pruning

- Cuts off unnecessary branches
- Improves performance significantly

---

### ✔️ Adaptive Search Depth

| Game Phase | Depth |
| ---------- | ----- |
| Early      | 3     |
| Mid        | 4     |
| Late       | 5     |

---

### ✔️ Corner Priority

- Immediately selects a corner move if available
- Corners are stable and cannot be flipped

---

### ✔️ Terminal Game Scoring

When the game ends:

- Win → `+100000`
- Loss → `-100000`
- Draw → `0`

This ensures the AI prioritizes **winning positions over heuristic estimates**.

---

## 📁 Configuration

### Position Weights (JSON)

File: `jsons/position_scores.json`

```json
{
  "weights": {
    "corner": 100,
    "edge_near_corner": -20,
    "x_square": -50,
    "inner_edge": 10,
    "danger_reduced": -2,
    "inner_good": 5,
    "center_light": 1,
    "neutral": 0
  }
}
```

These weights are mapped into an 8×8 positional scoring matrix.

---

## 🧪 Testing

Run all tests:

```bash
pytest -v
```

### What is covered:

- Valid move detection
- Piece flipping (horizontal, vertical, diagonal)
- Invalid move handling
- Board immutability
- Scoring functions
- Game termination
- Minimax behavior
- Corner prioritization

---

## ▶️ Running the Game

### Step 1: Start the Java Server

```bash
java -jar othello.jar --p1-type remote --p2-type random --p1-port 1337
```

Player 1 → Your bot (remote)  
Player 2 → Random player

---

### Step 2: Start the Python Bot

```bash
python -m bot.run_bot --port 1337
```

## afterwards you can switch and make the bot be player 2 and random be player 1

## 🌐 Optional UI

Open in your browser:

```
http://localhost:8080
```

---

## 🧠 Design Philosophy

This implementation prioritizes:

- Clarity over complexity
- Correctness over premature optimization

The code is written for simplicity, and readability.

---

## ⚠️ Limitations

No advanced optimizations like:

- Transposition tables
- Iterative deepening
- Stability evaluation

Heuristic weights are manually tuned.

---

## 🚀 Future Improvements

- Add caching (transposition tables)
- Improve evaluation function (stability, edges)
- Add time-based search control
- Tune weights via self-play

---
