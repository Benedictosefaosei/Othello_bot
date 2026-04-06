
import copy
import os
import json

with open("jsons/position_scores.json", "r") as file:
    env_vars = json.load(file)


class OthelloAI:

    def __init__(self):

        self.PLAYER_ONE = 1
        self.PLAYER_TWO = 2
        
        self.MAX_BOARD_SIZE = 8
        self.board_upper_bound = self.MAX_BOARD_SIZE -1

        self.EMPTY = 0
        
        self.directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        position_weight = env_vars.get('weights')
        if not position_weight:
            raise ValueError("Missing required environment variable: 'weights'") 

        self.position_scores =  [
            [position_weight['corner'], position_weight['edge_near_corner'], position_weight['inner_edge'], position_weight['inner_good'], position_weight['inner_good'], position_weight['inner_edge'], position_weight['edge_near_corner'], position_weight['corner']],
            [position_weight['edge_near_corner'], position_weight['x_square'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['x_square'], position_weight['edge_near_corner']],
            [position_weight['inner_edge'], position_weight['danger_reduced'], position_weight['inner_good'], position_weight['center_light'], position_weight['center_light'], position_weight['inner_good'], position_weight['danger_reduced'], position_weight['inner_edge']],
            [position_weight['inner_good'], position_weight['danger_reduced'], position_weight['center_light'], position_weight['neutral'], position_weight['neutral'], position_weight['center_light'], position_weight['danger_reduced'], position_weight['inner_good']],
            [position_weight['inner_good'], position_weight['danger_reduced'], position_weight['center_light'], position_weight['neutral'], position_weight['neutral'], position_weight['center_light'], position_weight['danger_reduced'], position_weight['inner_good']],
            [position_weight['inner_edge'], position_weight['danger_reduced'], position_weight['inner_good'], position_weight['center_light'], position_weight['center_light'], position_weight['inner_good'], position_weight['danger_reduced'], position_weight['inner_edge']],
            [position_weight['edge_near_corner'], position_weight['x_square'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['danger_reduced'], position_weight['x_square'], position_weight['edge_near_corner']],
            [position_weight['corner'], position_weight['edge_near_corner'], position_weight['inner_edge'], position_weight['inner_good'], position_weight['inner_good'], position_weight['inner_edge'], position_weight['edge_near_corner'], position_weight['corner']]
        ]


    def get_opponent(self, player : int) -> int:
        return self.PLAYER_TWO if player == self.PLAYER_ONE else self.PLAYER_ONE
        

    def is_on_board(self, row: int, col: int) -> bool:
        if 0 <= row < self.MAX_BOARD_SIZE and 0 <= col < self.MAX_BOARD_SIZE:
            return True
        return False

    """
        Check one direction from a proposed move and return the opponent
        pieces that would be flipped if the move is valid in that direction.

        Parameters:
            board (list): Current board.
            row (int): Row index of the proposed move.
            col (int): Column index of the proposed move.
            player (int): Current player (1 or 2).
            row_change (int): Row step for the direction being checked.
            col_change (int): Column step for the direction being checked.

        Returns:
            list: List of (row, col) positions that would be flipped in this
            direction, or an empty list if no valid capture exists.
    """
    def get_flips_in_one_direction(self, board, row: int, col: int, player: int, row_change: int, col_change: int) -> list:
        
        flips = []

        # If the square is not empty, the move is illegal.
        if board[row][col] != self.EMPTY:
            return flips

        opponent = self.get_opponent(player)

        # Start by moving one step in the chosen direction.
        current_row = row + row_change
        current_col = col + col_change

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

        #valid Othello capture must end on one of our own pieces.
        if not self.is_on_board(current_row, current_col):
            return []

        # Flip all opponent pieces if the line ends on our own piece
        if board[current_row][current_col] == player:
            return flips

        return []

    def get_all_flips(self, board: list[list], row: int, col: int, player) -> list:
        all_flips = []

        # If the square is already occupied, it cannot be a move.
        if board[row][col] != self.EMPTY:
            return all_flips

        # Go through all directions and collect flips from each one.
        for direction in self.directions:
            row_change = direction[0]
            col_change = direction[1]

            flips_in_this_direction = self.get_flips_in_one_direction(
                board, row, col, player, row_change, col_change
            )

            for flip in flips_in_this_direction:
                all_flips.append(flip)

        return all_flips

    # A move is valid only if it flips at least one opponent piece.
    def is_valid_move(self, board, row: int, col: int, player: int) -> bool:
        flips = self.get_all_flips(board, row, col, player)
        return True if len(flips) else False
        

    def get_valid_moves(self, board, player):
        valid_moves = []

        for row in range(self.MAX_BOARD_SIZE):
            for col in range(self.MAX_BOARD_SIZE):
                if self.is_valid_move(board, row, col, player):
                    valid_moves.append((row, col))

        return valid_moves

    def apply_move(self, board: list[list], move: list, player: int) -> list[list]:
        
        row = move[0]
        col = move[1]

        flips = self.get_all_flips(board, row, col, player)

        if len(flips) == 0:
            raise ValueError("Tried to apply an invalid move.")

        # Make a deep copy so we do not change the original board
        new_board = copy.deepcopy(board)

        # Put the new piece down
        new_board[row][col] = player

        # Flip the captured pieces
        for flip in flips:
            flip_row = flip[0]
            flip_col = flip[1]
            new_board[flip_row][flip_col] = player

        return new_board


    def count_pieces(self, board, player):
        total = 0

        for row in board:
            for value in row:
                if value == player:
                    total += 1

        return total

    def count_corners(self, board, player):
        
        corners = [(0, 0), (0, self.board_upper_bound), (self.board_upper_bound, 0), (self.board_upper_bound, 7)]
        total = 0

        for corner in corners:
            row = corner[0]
            col = corner[1]
            if board[row][col] == player:
                total += 1

        return total

    """
        This scores the board based on where pieces are located.
        
        This matters because not every square is equally valuable.
    """
    def score_board_position(self, board, player):
        opponent = self.get_opponent(player)
        score = 0

        for row in range(8):
            for col in range(8):
                if board[row][col] == player:
                    score += self.position_scores[row][col]
                elif board[row][col] == opponent:
                    score -= self.position_scores[row][col]

        return score


    """
        Mobility means how many legal moves a player has.
        
        Usually, having more possible moves is a good thing because
        it gives you more control and more choices.
    """
    def score_mobility(self, board, player):
        self.MOBILITY_WEIGHT = 8
        opponent = self.get_opponent(player)

        my_moves = len(self.get_valid_moves(board, player))
        opponent_moves = len(self.get_valid_moves(board, opponent))

        return (my_moves - opponent_moves) * self.MOBILITY_WEIGHT

    """
        # This gives extra reward for owning corners.
        # I already reward corners in position_scores, but I add
        # extra weight here because corners are especially important.
    """
    def score_corners(self, board, player):
        self.CORNER_WEIGHT = 50
        opponent = self.get_opponent(player)

        my_corners = self.count_corners(board, player)
        opponent_corners = self.count_corners(board, opponent)

        return (my_corners - opponent_corners) * self.CORNER_WEIGHT
    

    """
        This checks the weight of the current board
    """
    def score_piece_difference(self, board, player):
        opponent = self.get_opponent(player)
        my_pieces = self.count_pieces(board, player)
        opponent_pieces = self.count_pieces(board, opponent)
        total_pieces_on_board = my_pieces + opponent_pieces

        if total_pieces_on_board < 20:
            weight = 1
        elif total_pieces_on_board < 45:
            weight = 2
        else:
            weight = 4

        return (my_pieces - opponent_pieces) * weight
    
    """
        This combines different scoring ideas into one final score.
        Higher score = better position for the player.
        This is important because minimax needs a way to judge
        board states when it cannot search all the way to the end of the game.
    """

    def evaluate_board(self, board, player):

        score = 0
        score += self.score_board_position(board, player)
        score += self.score_mobility(board, player)
        score += self.score_corners(board, player)
        score += self.score_piece_difference(board, player)

        return score

    def game_is_over(self, board):
        player_1_moves = self.get_valid_moves(board, self.PLAYER_ONE)
        player_2_moves = self.get_valid_moves(board, self.PLAYER_TWO)

        if not len(player_1_moves)  and not len(player_2_moves):
            return True
        return False

    def choose_search_depth(self, board: list[list]) -> int:
        # This decides how many turns ahead the bot should look.
        #
        # Early in the game there are many possible moves,
        # so deep search can be slow.
        #
        # Later in the game there are fewer possible moves,
        # so the bot can afford to search deeper.
        empty_count = 0

        for row in board:
            for value in row:
                if value == self.EMPTY:
                    empty_count += 1

        if empty_count > 45:
            return 3
        elif empty_count > 15:
            return 4
        else:
            return 5

    def minimax(self, board, depth, current_player, main_player, alpha, beta):
        # This is the main minimax function.
        #
        # What minimax is doing:
        # - It imagines possible future moves.
        # - It assumes we try to make the score as high as possible.
        # - It assumes the opponent tries to make the score as low as possible.
        #
        # So:
        # - our turns = maximize score
        # - opponent turns = minimize score



        # Stop searching if depth is 0 or game is over.
        # Then just score the board as it is.

        if depth == 0 or self.game_is_over(board):
            return self.evaluate_board(board, main_player)

        valid_moves = self.get_valid_moves(board, current_player)

        # Sometimes a player has no valid move and must pass.
        # In that case, minimax should continue, but switch turns.
        if len(valid_moves) == 0:
            return self.minimax(
                board,
                depth - 1,
                self.get_opponent(current_player),
                main_player,
                alpha,
                beta
            )

        # If the current player is the same as the original player,
        # this is a maximizing turn.
        if current_player == main_player:
            best_score = float("-inf")

            for move in valid_moves:
                new_board = self.apply_move(board, move, current_player)

                score = self.minimax(
                    new_board,
                    depth - 1,
                    self.get_opponent(current_player),
                    main_player,
                    alpha,
                    beta
                )

                # Keep the highest score because we are maximizing
                if score > best_score:
                    best_score = score

                # Update alpha
                if best_score > alpha:
                    alpha = best_score

                # Alpha-beta pruning:
                # If alpha is already greater than or equal to beta,
                # there is no need to keep checking this branch.
                if alpha >= beta:
                    break

            return best_score

        # Otherwise it is the opponent's turn, so this is a minimizing turn.
        else:
            best_score = float("inf")

            for move in valid_moves:
                new_board = self.apply_move(board, move, current_player)

                score = self.minimax(
                    new_board,
                    depth - 1,
                    self.get_opponent(current_player),
                    main_player,
                    alpha,
                    beta
                )

                # Keep the lowest score because opponent is minimizing
                if score < best_score:
                    best_score = score

                # Update beta
                if best_score < beta:
                    beta = best_score

                # Alpha-beta pruning:
                # If alpha >= beta, stop checking this branch.
                if alpha >= beta:
                    break

            return best_score

    def choose_move(self, board: list[list], player: int):
        # This is the main function the client calls.
        # find legal moves, try each one, use minimax to look ahead, 
        # choose the move with the best future result

        valid_moves = self.get_valid_moves(board, player)

        if len(valid_moves) == 0:
            return None

        # Take Available Corners immediately. They are extremely strong in Othello 
        # because they cannot be flipped later
        corners = [(0, 0), (0, self.board_upper_bound), (self.board_upper_bound, 0), (self.board_upper_bound, self.board_upper_bound)]

        for move in valid_moves:
            if move in corners:
                return move

        search_depth = self.choose_search_depth(board)

        best_move = None
        best_score = float("-inf")

        # Before running minimax, I sort the moves by their immediate board score.
        # This is not required, but it helps alpha-beta pruning work better.
        scored_moves = []

        for move in valid_moves:
            new_board = self.apply_move(board, move, player)
            score = self.evaluate_board(new_board, player)
            scored_moves.append((score, move))

        scored_moves.sort(reverse=True)

        for item in scored_moves:
            move = item[1]

            new_board = self.apply_move(board, move, player)

            score = self.minimax(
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