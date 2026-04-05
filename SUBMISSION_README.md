# Othello Bot Submission

## Overview

This project implements a remote Othello player in Python that connects to the provided Java game server over TCP sockets.

The bot:

- reads game state JSON from the server
- computes legal moves
- uses minimax with alpha-beta pruning plus a heuristic evaluation function
- returns moves in `[row, col]` JSON format followed by a newline

## Strategy

The bot evaluates positions using:

- corner control
- board positional weights
- mobility
- disc differential, weighted more heavily in the late game

It searches ahead using minimax with alpha-beta pruning and adaptive depth.

## Requirements

- Java 17+
- Python 3.11+
- pytest (for tests)

## How to Run

### 1. Start the Java game server

Example, bot as Player 1 and random as Player 2:

```bash
java -jar othello.jar --p1-type remote --p2-type random --p1-port 1337
```
