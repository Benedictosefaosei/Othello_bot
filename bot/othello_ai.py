import copy
import os
import json


def load_position_config() -> dict:
    """
    Load the position score configuration from the JSON file.

    Returns:
        dict: Parsed JSON configuration for board position weights.
    """
    current_dir = os.path.dirname(__file__)
    json_path = os.path.join(current_dir, "jsons", "position_scores.json")

    with open(json_path, "r") as file:
        return json.load(file)


class OthelloAI:
    def __init__(self) -> None:
        self.PLAYER_ONE: int = 1
        self.PLAYER_TWO: int = 2

        self.MAX_BOARD_SIZE: int = 8
        self.board_upper_bound: int = self.MAX_BOARD_SIZE - 1

        self.MOBILITY_WEIGHT: int = 8
        self.CORNER_WEIGHT: int = 50

        self.EMPTY: int = 0

        self.early_game_depth: int = 3
        self.mid_game_depth: int = 4
        self.late_game_depth: int = 5

        self.directions: list[tuple[int, int]] = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        self.required_keys: list[str] = [
            "corner",
            "edge_near_corner",
            "inner_edge",
            "inner_good",
            "x_square",
            "danger_reduced",
            "center_light",
            "neutral"
        ]

        position_config: dict = load_position_config()
        position_weights: dict[str, int] | None = position_config.get("weights")
        if not position_weights:
            raise ValueError("Missing required 'weights' section in position_scores.json")

        # Validate that all expected keys exist
        for key in self.required_keys:
            if key not in position_weights:
                raise ValueError(f"Missing required weight: {key}")

        self.position_scores: list[list[int]] = [
            [position_weights["corner"], position_weights["edge_near_corner"], position_weights["inner_edge"], position_weights["inner_good"], position_weights["inner_good"], position_weights["inner_edge"], position_weights["edge_near_corner"], position_weights["corner"]],
            [position_weights["edge_near_corner"], position_weights["x_square"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["x_square"], position_weights["edge_near_corner"]],
            [position_weights["inner_edge"], position_weights["danger_reduced"], position_weights["inner_good"], position_weights["center_light"], position_weights["center_light"], position_weights["inner_good"], position_weights["danger_reduced"], position_weights["inner_edge"]],
            [position_weights["inner_good"], position_weights["danger_reduced"], position_weights["center_light"], position_weights["neutral"], position_weights["neutral"], position_weights["center_light"], position_weights["danger_reduced"], position_weights["inner_good"]],
            [position_weights["inner_good"], position_weights["danger_reduced"], position_weights["center_light"], position_weights["neutral"], position_weights["neutral"], position_weights["center_light"], position_weights["danger_reduced"], position_weights["inner_good"]],
            [position_weights["inner_edge"], position_weights["danger_reduced"], position_weights["inner_good"], position_weights["center_light"], position_weights["center_light"], position_weights["inner_good"], position_weights["danger_reduced"], position_weights["inner_edge"]],
            [position_weights["edge_near_corner"], position_weights["x_square"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["danger_reduced"], position_weights["x_square"], position_weights["edge_near_corner"]],
            [position_weights["corner"], position_weights["edge_near_corner"], position_weights["inner_edge"], position_weights["inner_good"], position_weights["inner_good"], position_weights["inner_edge"], position_weights["edge_near_corner"], position_weights["corner"]]
        ]
        

    def get_opponent(self, player: int) -> int:
        if player == self.PLAYER_ONE:
            return self.PLAYER_TWO
        if player == self.PLAYER_TWO:
            return self.PLAYER_ONE
        raise ValueError(f"Invalid player value: {player}")

    def is_on_board(self, row: int, col: int) -> bool:
        return 0 <= row < self.MAX_BOARD_SIZE and 0 <= col < self.MAX_BOARD_SIZE

    def get_flips_in_one_direction(
        self,
        board: list[list[int]],
        row: int,
        col: int,
        player: int,
        row_change: int,
        col_change: int
    ) -> list[tuple[int, int]]:
        """
        Check one direction from a proposed move and return the opponent
        pieces that would be flipped if the move is valid in that direction.

        Returns:
            list[tuple[int, int]]: Positions that would be flipped in this
            direction, or an empty list if no valid capture exists.
        """
        flips: list[tuple[int, int]] = []

        # If the square is not empty, the move is illegal.
        if board[row][col] != self.EMPTY:
            return flips

        opponent: int = self.get_opponent(player)

        # Start by moving one step in the chosen direction.
        current_row: int = row + row_change
        current_col: int = col + col_change

        # The very first square in that direction must contain an opponent piece
        if not self.is_on_board(current_row, current_col):
            return []

        if board[current_row][current_col] != opponent:
            return []

        # Keep moving while we keep seeing opponent pieces.
        while self.is_on_board(current_row, current_col) and board[current_row][current_col] == opponent:
            flips.append((current_row, current_col))
            current_row += row_change
            current_col += col_change

        # Valid Othello capture must end on one of our own pieces.
        if not self.is_on_board(current_row, current_col):
            return []

        # Flip all opponent pieces if the line ends on our own piece
        if board[current_row][current_col] == player:
            return flips

        return []

    def get_all_flips(
        self,
        board: list[list[int]],
        row: int,
        col: int,
        player: int
    ) -> list[tuple[int, int]]:
        all_flips: list[tuple[int, int]] = []

        # If the square is already occupied, it cannot be a move.
        if board[row][col] != self.EMPTY:
            return all_flips

        # Go through all directions and collect flips from each one.
        for direction in self.directions:
            row_change: int = direction[0]
            col_change: int = direction[1]

            flips_in_this_direction = self.get_flips_in_one_direction(
                board, row, col, player, row_change, col_change
            )

            for flip in flips_in_this_direction:
                all_flips.append(flip)

        return all_flips

    def is_valid_move(self, board: list[list[int]], row: int, col: int, player: int) -> bool:
        # A move is valid only if it flips at least one opponent piece.
        flips: list[tuple[int, int]] = self.get_all_flips(board, row, col, player)
        return len(flips) > 0

    def get_valid_moves(self, board: list[list[int]], player: int) -> list[tuple[int, int]]:
        valid_moves: list[tuple[int, int]] = []

        for row in range(self.MAX_BOARD_SIZE):
            for col in range(self.MAX_BOARD_SIZE):
                if self.is_valid_move(board, row, col, player):
                    valid_moves.append((row, col))

        return valid_moves

    def apply_move(
        self,
        board: list[list[int]],
        move: tuple[int, int],
        player: int
    ) -> list[list[int]]:
        row: int = move[0]
        col: int = move[1]

        flips: list[tuple[int, int]] = self.get_all_flips(board, row, col, player)

        if len(flips) == 0:
            raise ValueError("Tried to apply an invalid move.")

        # Make a deep copy so we do not change the original board
        new_board: list[list[int]] = copy.deepcopy(board)

        # Put the new piece down
        new_board[row][col] = player

        # Flip the captured pieces
        for flip in flips:
            flip_row: int = flip[0]
            flip_col: int = flip[1]
            new_board[flip_row][flip_col] = player

        return new_board

    def count_pieces(self, board: list[list[int]], player: int) -> int:
        total: int = 0

        for row in board:
            for value in row:
                if value == player:
                    total += 1

        return total

    def count_corners(self, board: list[list[int]], player: int) -> int:
        corners: list[tuple[int, int]] = [
            (0, 0),
            (0, self.board_upper_bound),
            (self.board_upper_bound, 0),
            (self.board_upper_bound, self.board_upper_bound)
        ]
        total: int = 0

        for corner in corners:
            row: int = corner[0]
            col: int = corner[1]
            if board[row][col] == player:
                total += 1

        return total

    def score_board_position(self, board: list[list[int]], player: int) -> int:
        """
        Score the board based on where pieces are located.

        This matters because not every square is equally valuable.
        """
        opponent: int = self.get_opponent(player)
        score: int = 0

        for row in range(self.MAX_BOARD_SIZE):
            for col in range(self.MAX_BOARD_SIZE):
                if board[row][col] == player:
                    score += self.position_scores[row][col]
                elif board[row][col] == opponent:
                    score -= self.position_scores[row][col]

        return score

    def score_mobility(self, board: list[list[int]], player: int) -> int:
        """
        Mobility means how many legal moves a player has.

        Usually, having more possible moves is a good thing because
        it gives you more control and more choices.
        """
        opponent: int = self.get_opponent(player)

        my_moves: int = len(self.get_valid_moves(board, player))
        opponent_moves: int = len(self.get_valid_moves(board, opponent))

        return (my_moves - opponent_moves) * self.MOBILITY_WEIGHT

    def score_corners(self, board: list[list[int]], player: int) -> int:
        """
        Give extra reward for owning corners.
        Corners are especially important because they cannot be flipped.
        """
        opponent: int = self.get_opponent(player)

        my_corners: int = self.count_corners(board, player)
        opponent_corners: int = self.count_corners(board, opponent)

        return (my_corners - opponent_corners) * self.CORNER_WEIGHT

    def score_piece_difference(self, board: list[list[int]], player: int) -> int:
        """
        Score the board based on piece difference between the player
        and the opponent. This becomes more important later in the game.
        """
        opponent: int = self.get_opponent(player)
        my_pieces: int = self.count_pieces(board, player)
        opponent_pieces: int = self.count_pieces(board, opponent)
        total_pieces_on_board: int = my_pieces + opponent_pieces

        if total_pieces_on_board < 20:
            weight: int = 1
        elif total_pieces_on_board < 45:
            weight = 2
        else:
            weight = 4

        return (my_pieces - opponent_pieces) * weight

    def evaluate_board(self, board: list[list[int]], player: int) -> int:
        """
        Combine different scoring ideas into one final score.

        Higher score means a better position for the player.
        """
        score: int = 0
        score += self.score_board_position(board, player)
        score += self.score_mobility(board, player)
        score += self.score_corners(board, player)
        score += self.score_piece_difference(board, player)

        return score

    def game_is_over(self, board: list[list[int]]) -> bool:
        player_1_moves: list[tuple[int, int]] = self.get_valid_moves(board, self.PLAYER_ONE)
        player_2_moves: list[tuple[int, int]] = self.get_valid_moves(board, self.PLAYER_TWO)

        return len(player_1_moves) == 0 and len(player_2_moves) == 0

    def choose_search_depth(self, board: list[list[int]]) -> int:
        """
        Decide how many turns ahead the bot should search.
        """
        empty_count: int = 0

        for row in board:
            for value in row:
                if value == self.EMPTY:
                    empty_count += 1

        if empty_count > 45:
            return self.early_game_depth
        elif empty_count > 15:
            return self.mid_game_depth
        else:
            return self.late_game_depth

    def minimax(
        self,
        board: list[list[int]],
        depth: int,
        current_player: int,
        main_player: int,
        alpha: float,
        beta: float
    ) -> int:
        """
        Run minimax search with alpha-beta pruning.
        """
        # If the game is over, return a very large final score
        # based on who actually won the game.
        if self.game_is_over(board):
            my_count: int = self.count_pieces(board, main_player)
            opp_count: int = self.count_pieces(board, self.get_opponent(main_player))

            if my_count > opp_count:
                return 100000
            elif my_count < opp_count:
                return -100000
            else:
                return 0

        # If we have reached the search depth limit, estimate board quality.
        if depth == 0:
            return self.evaluate_board(board, main_player)

        valid_moves: list[tuple[int, int]] = self.get_valid_moves(board, current_player)

        # Sometimes a player has no valid move and must pass.
        if len(valid_moves) == 0:
            return self.minimax(
                board,
                depth - 1,
                self.get_opponent(current_player),
                main_player,
                alpha,
                beta
            )

        # Maximizing turn
        if current_player == main_player:
            best_score: float = float("-inf")

            for move in valid_moves:
                new_board: list[list[int]] = self.apply_move(board, move, current_player)

                score: int = self.minimax(
                    new_board,
                    depth - 1,
                    self.get_opponent(current_player),
                    main_player,
                    alpha,
                    beta
                )

                if score > best_score:
                    best_score = score

                if best_score > alpha:
                    alpha = best_score

                if alpha >= beta:
                    break

            return int(best_score)

        # Minimizing turn
        else:
            best_score: float = float("inf")

            for move in valid_moves:
                new_board: list[list[int]] = self.apply_move(board, move, current_player)

                score: int = self.minimax(
                    new_board,
                    depth - 1,
                    self.get_opponent(current_player),
                    main_player,
                    alpha,
                    beta
                )

                if score < best_score:
                    best_score = score

                if best_score < beta:
                    beta = best_score

                if alpha >= beta:
                    break

            return int(best_score)

    def choose_move(self, board: list[list[int]], player: int) -> tuple[int, int] | None:
        """
        Choose the best legal move for the player.
        """
        valid_moves: list[tuple[int, int]] = self.get_valid_moves(board, player)

        if len(valid_moves) == 0:
            return None

        # Take available corners immediately. They are extremely strong.
        corners: list[tuple[int, int]] = [
            (0, 0),
            (0, self.board_upper_bound),
            (self.board_upper_bound, 0),
            (self.board_upper_bound, self.board_upper_bound)
        ]

        for move in valid_moves:
            if move in corners:
                return move

        search_depth: int = self.choose_search_depth(board)

        best_move: tuple[int, int] | None = None
        best_score: float = float("-inf")

        # Sort moves by immediate board score to help alpha-beta pruning.
        scored_moves: list[tuple[int, tuple[int, int]]] = []

        for move in valid_moves:
            new_board: list[list[int]] = self.apply_move(board, move, player)
            score: int = self.evaluate_board(new_board, player)
            scored_moves.append((score, move))

        scored_moves.sort(reverse=True)

        for item in scored_moves:
            move: tuple[int, int] = item[1]
            new_board: list[list[int]] = self.apply_move(board, move, player)

            score: int = self.minimax(
                new_board,
                search_depth - 1,
                self.get_opponent(player),
                player,
                float("-inf"),
                float("inf")
            )

            if score > best_score:
                best_score = score
                best_move = move

        return best_move