from __future__ import annotations

import json
import socket
from typing import Optional

from bot.othello_ai import OthelloAI


class OthelloClient:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.ai = OthelloAI()

    def run(self) -> None:
        print(f"Connecting to {self.host}:{self.port}...")

        with socket.create_connection((self.host, self.port)) as sock:
            file = sock.makefile(mode="rw", encoding="utf-8", newline="\n")

            print("Connected. Waiting for game states...")

            while True:
                line = file.readline()

                if not line:
                    print("Server closed the connection.")
                    break

                line = line.strip()
                if not line:
                    continue

                try:
                    state = json.loads(line)
                except json.JSONDecodeError as exc:
                    print(f"Could not parse server message: {line}")
                    print(exc)
                    continue

                board = state["board"]
                player = state["player"]
                max_turn_time = state.get("maxTurnTime")

                print(f"Received turn for player {player} (maxTurnTime={max_turn_time} ms)")

                move = self.ai.choose_move(board, player)

                if move is None:
                    # The README says the server won't ask if no valid move exists.
                    # Still, fail loudly if this happens.
                    raise RuntimeError("Server requested a move, but no valid moves were found.")

                response = json.dumps([move[0], move[1]]) + "\n"
                print(f"Sending move: {response.strip()}")

                file.write(response)
                file.flush()