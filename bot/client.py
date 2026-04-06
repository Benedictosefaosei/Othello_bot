from bot.othello_ai import OthelloAI
import json
import socket


class OthelloClient:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.ai = OthelloAI()

    def run(self) -> None:
        print(f"Connecting to {self.host}:{self.port}...")

        last_board = None
        last_player = None

        with socket.create_connection((self.host, self.port)) as sock:
            file = sock.makefile(mode="rw", encoding="utf-8", newline="\n")

            print("Connected. Waiting for game states...")

            while True:
                line = file.readline()

                if not line:
                    print("Server closed the connection.")

                    if last_board is not None and last_player is not None:
                        my_count = self.ai.count_pieces(last_board, last_player)
                        opp_count = self.ai.count_pieces(last_board, self.ai.get_opponent(last_player))

                        print(f"My final piece count: {my_count}")
                        print(f"Opponent final piece count: {opp_count}")

                        if my_count > opp_count:
                            print("Result: I won.")
                        elif my_count < opp_count:
                            print("Result: I lost.")
                        else:
                            print("Result: Draw.")

                    break

                line = line.strip()
                if not line:
                    continue

                state = json.loads(line)

                board = state["board"]
                player = state["player"]

                # Save the latest board and player
                last_board = board
                last_player = player

                move = self.ai.choose_move(board, player)

                if move is None:
                    raise RuntimeError("Server requested a move, but no valid moves were found.")

                response = json.dumps([move[0], move[1]]) + "\n"
                print(f"Sending move: {response.strip()}")

                file.write(response)
                file.flush()



                