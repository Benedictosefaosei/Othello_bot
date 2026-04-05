from __future__ import annotations

import argparse

from bot.client import OthelloClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Othello bot client.")
    parser.add_argument("--host", default="localhost", help="Server host")
    parser.add_argument("--port", type=int, default=1337, help="Server port")
    args = parser.parse_args()

    client = OthelloClient(host=args.host, port=args.port)
    client.run()


if __name__ == "__main__":
    main()