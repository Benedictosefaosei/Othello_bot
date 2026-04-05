# from __future__ import annotations

# from copy import deepcopy
# from typing import List, Optional, Tuple

# Board = List[List[int]]
# Move = Tuple[int, int]


# class OthelloAI:
#     EMPTY = 0
#     DIRECTIONS = [
#         (-1, -1), (-1, 0), (-1, 1),
#         (0, -1),           (0, 1),
#         (1, -1),  (1, 0),  (1, 1),
#     ]

#     POSITION_WEIGHTS = [
#         [120, -20, 20, 5, 5, 20, -20, 120],
#         [-20, -40, -5, -5, -5, -5, -40, -20],
#         [20,  -5, 15, 3, 3, 15,  -5, 20],
#         [5,   -5, 3,  3, 3,  3,  -5, 5],
#         [5,   -5, 3,  3, 3,  3,  -5, 5],
#         [20,  -5, 15, 3, 3, 15,  -5, 20],
#         [-20, -40, -5, -5, -5, -5, -40, -20],
#         [120, -20, 20, 5, 5, 20, -20, 120],
#     ]

#     def opponent(self, player: int) -> int:
#         return 2 if player == 1 else 1

#     def in_bounds(self, row: int, col: int) -> bool:
#         return 0 <= row < 8 and 0 <= col < 8

#     def captures_in_direction(
#         self,
#         board: Board,
#         row: int,
#         col: int,
#         player: int,
#         d_row: int,     #if a player places a disc in a square, which opponent disc will be captured 
#         d_col: int      #in this one direction 
#     ) -> List[Move]:
#         if board[row][col] != self.EMPTY:  # if the square is not empty meaning we cannot put a disc there
#             return []                       # so return empty

#         opp = self.opponent(player)         #find the other player
#         captured: List[Move] = []           #this list will store the opponent disc that will be flipped if the move is valid in that direction
#         r = row + d_row
#         c = col + d_col

#         if not self.in_bounds(r, c) or board[r][c] != opp:
#             return []   #For a move to capture in a direction, the very first adjacent square in that direction must be an opponent piece.

#         while self.in_bounds(r, c) and board[r][c] == opp: #Sandwich buildup, capture all opponent disc in 
#             captured.append((r, c))                         # that direction
#             r += d_row
#             c += d_col

#         if not self.in_bounds(r, c): #If we reached the edge of the board without ever finding one of our own pieces at the end, then the sandwich is incomplete. return no capture
#             return []

#         if board[r][c] == player: #If after the opponent line we find one of our own pieces, then the move is valid in this direction. return the captured piece
#             return captured

#         return [] #If we didn’t end on our own piece, then the chain doesn’t count.

#     def get_captured_pieces(
#         self,
#         board: Board,
#         row: int,   #If the player plays at a square, which total opponent pieces across all directions would be flipped?
#         col: int,
#         player: int
#     ) -> List[Move]:
#         if board[row][col] != self.EMPTY:
#             return []

#         captured_all: List[Move] = []
#         for d_row, d_col in self.DIRECTIONS:
#             captured_all.extend(
#                 self.captures_in_direction(board, row, col, player, d_row, d_col)
#             )
#         return captured_all

#     def is_valid_move(self, board: Board, row: int, col: int, player: int) -> bool:
#         return len(self.get_captured_pieces(board, row, col, player)) > 0

#     def get_valid_moves(self, board: Board, player: int) -> List[Move]:
#         moves: List[Move] = []
#         for row in range(8):
#             for col in range(8):
#                 if self.is_valid_move(board, row, col, player):
#                     moves.append((row, col))
#         return moves

#     def apply_move(self, board: Board, move: Move, player: int) -> Board:
#         row, col = move
#         captured = self.get_captured_pieces(board, row, col, player)

#         if not captured:
#             raise ValueError(f"Invalid move {move} for player {player}")

#         new_board = deepcopy(board)
#         new_board[row][col] = player

#         for r, c in captured:
#             new_board[r][c] = player

#         return new_board

#     def count_pieces(self, board: Board, player: int) -> int:
#         return sum(cell == player for row in board for cell in row)

#     def count_corners(self, board: Board, player: int) -> int:
#         corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
#         return sum(1 for r, c in corners if board[r][c] == player)

#     def positional_score(self, board: Board, player: int) -> int:
#         opp = self.opponent(player)
#         score = 0
#         for r in range(8):
#             for c in range(8):
#                 if board[r][c] == player:
#                     score += self.POSITION_WEIGHTS[r][c]
#                 elif board[r][c] == opp:
#                     score -= self.POSITION_WEIGHTS[r][c]
#         return score

#     def mobility_score(self, board: Board, player: int) -> int: #number of legal options you have
#         opp = self.opponent(player)
#         my_moves = len(self.get_valid_moves(board, player))
#         opp_moves = len(self.get_valid_moves(board, opp))
#         return 12 * (my_moves - opp_moves)

#     def corner_score(self, board: Board, player: int) -> int:
#         opp = self.opponent(player)
#         return 60 * (self.count_corners(board, player) - self.count_corners(board, opp))

#     def disc_score(self, board: Board, player: int) -> int:
#         opp = self.opponent(player)
#         my_discs = self.count_pieces(board, player)
#         opp_discs = self.count_pieces(board, opp)
#         total_discs = my_discs + opp_discs

#         if total_discs < 20:
#             weight = 1
#         elif total_discs < 50:
#             weight = 2
#         else:
#             weight = 6

#         return weight * (my_discs - opp_discs)

#     def evaluate_board(self, board: Board, player: int) -> int:
#         return (
#             self.positional_score(board, player)
#             + self.mobility_score(board, player)
#             + self.corner_score(board, player)
#             + self.disc_score(board, player)
#         )

#     def game_over(self, board: Board) -> bool:
#         return (
#             len(self.get_valid_moves(board, 1)) == 0
#             and len(self.get_valid_moves(board, 2)) == 0
#         )

#     def minimax(
#         self,
#         board: Board,
#         depth: int,
#         current_player: int,
#         maximizing_player: int,
#         alpha: float,
#         beta: float
#     ) -> int:
#         if depth == 0 or self.game_over(board):
#             return self.evaluate_board(board, maximizing_player)

#         moves = self.get_valid_moves(board, current_player)

#         if not moves:
#             # Pass turn to opponent
#             return self.minimax(
#                 board,
#                 depth - 1,
#                 self.opponent(current_player),
#                 maximizing_player,
#                 alpha,
#                 beta,
#             )

#         if current_player == maximizing_player:
#             value = float("-inf")
#             for move in moves:
#                 next_board = self.apply_move(board, move, current_player)
#                 value = max(
#                     value,
#                     self.minimax(
#                         next_board,
#                         depth - 1,
#                         self.opponent(current_player),
#                         maximizing_player,
#                         alpha,
#                         beta,
#                     ),
#                 )
#                 alpha = max(alpha, value)
#                 if alpha >= beta:
#                     break
#             return int(value)
#         else:
#             value = float("inf")
#             for move in moves:
#                 next_board = self.apply_move(board, move, current_player)
#                 value = min(
#                     value,
#                     self.minimax(
#                         next_board,
#                         depth - 1,
#                         self.opponent(current_player),
#                         maximizing_player,
#                         alpha,
#                         beta,
#                     ),
#                 )
#                 beta = min(beta, value)
#                 if alpha >= beta:
#                     break
#             return int(value)

#     def choose_search_depth(self, board: Board) -> int:
#         empty_squares = sum(cell == 0 for row in board for cell in row)

#         if empty_squares > 45:
#             return 3
#         elif empty_squares > 15:
#             return 4
#         else:
#             return 5

#     def choose_move(self, board: Board, player: int) -> Optional[Move]:
#         valid_moves = self.get_valid_moves(board, player)
#         if not valid_moves:
#             return None

#         depth = self.choose_search_depth(board)

#         best_move = None
#         best_score = float("-inf")

#         # Move ordering: try better-looking moves first for better alpha-beta pruning
#         ordered_moves = sorted(
#             valid_moves,
#             key=lambda move: self.evaluate_board(self.apply_move(board, move, player), player),
#             reverse=True,
#         )

#         for move in ordered_moves:
#             next_board = self.apply_move(board, move, player)
#             score = self.minimax(
#                 next_board,
#                 depth - 1,
#                 self.opponent(player),
#                 player,
#                 float("-inf"),
#                 float("inf"),
#             )

#             if score > best_score:
#                 best_score = score
#                 best_move = move

#         return best_move





























# # bot/othello_ai.py

# # I am importing copy so I can make a full copy of the board
# # before trying a move on it.
# # This is important because I do not want to accidentally change
# # the original board while the bot is still thinking.
# import copy


# class OthelloAI:
#     def __init__(self):
#         # 0 means empty square
#         self.EMPTY = 0

#         # These are the 8 directions we need to check in Othello.
#         # A move can capture pieces horizontally, vertically, or diagonally,
#         # so we must check all 8 directions every time.
#         self.directions = [
#             (-1, -1), (-1, 0), (-1, 1),   # up-left, up, up-right
#             (0, -1),            (0, 1),   # left, right
#             (1, -1),  (1, 0),   (1, 1)    # down-left, down, down-right
#         ]

#         # This table gives some board positions higher value than others.
#         # Corners are very strong in Othello because once you get a corner,
#         # the opponent can never flip it.
#         # Squares near corners can be dangerous, so some of them have
#         # negative values.
#         #
#         # I am using this so the bot does not only think "how many pieces
#         # do I flip right now?" but also "is this a good place to be on
#         # the board?"
#         self.position_scores = [
#             [100, -20, 10, 5, 5, 10, -20, 100],
#             [-20, -50, -2, -2, -2, -2, -50, -20],
#             [10,   -2,  5, 1, 1,  5,  -2,  10],
#             [5,    -2,  1, 0, 0,  1,  -2,   5],
#             [5,    -2,  1, 0, 0,  1,  -2,   5],
#             [10,   -2,  5, 1, 1,  5,  -2,  10],
#             [-20, -50, -2, -2, -2, -2, -50, -20],
#             [100, -20, 10, 5, 5, 10, -20, 100]
#         ]

#     def get_opponent(self, player):
#         # If current player is 1, opponent is 2.
#         # If current player is 2, opponent is 1.
#         #
#         # We need this constantly while checking captures and scoring boards.
#         if player == 1:
#             return 2
#         else:
#             return 1

#     def is_on_board(self, row, col):
#         # This checks whether a square is inside the 8x8 board.
#         #
#         # We need this because while scanning in a direction,
#         # we may move off the board. If we do not check this,
#         # Python would crash with an index error.
#         if 0 <= row < 8 and 0 <= col < 8:
#             return True
#         return False

#     def get_flips_in_one_direction(self, board, row, col, player, row_change, col_change):
#         # This function checks just ONE direction from a move.
#         #
#         # Example:
#         # If I place a piece at (row, col), what opponent pieces would flip
#         # in the direction (row_change, col_change)?
#         #
#         # It returns a list of positions that would be flipped in that
#         # one direction only.
#         flips = []

#         # You cannot place a piece on a square that is already occupied.
#         if board[row][col] != self.EMPTY:
#             return flips

#         opponent = self.get_opponent(player)

#         # Move one step in the chosen direction.
#         current_row = row + row_change
#         current_col = col + col_change

#         # The first square in that direction must be an opponent piece.
#         # If it is not, then there is nothing to capture in that direction.
#         if not self.is_on_board(current_row, current_col):
#             return []

#         if board[current_row][current_col] != opponent:
#             return []

#         # Keep moving in that direction while we keep seeing opponent pieces.
#         while self.is_on_board(current_row, current_col) and board[current_row][current_col] == opponent:
#             flips.append((current_row, current_col))
#             current_row += row_change
#             current_col += col_change

#         # If we ran off the board, that means the line did not end with
#         # one of our own pieces, so the move is not valid in this direction.
#         if not self.is_on_board(current_row, current_col):
#             return []

#         # If the chain ends on one of our own pieces, then the pieces in
#         # between are valid flips.
#         if board[current_row][current_col] == player:
#             return flips

#         # Otherwise it ended on an empty square, so no flips count.
#         return []

#     def get_all_flips(self, board, row, col, player):
#         # This function checks ALL 8 directions for a move.
#         #
#         # If the player places a piece at (row, col), this returns a list
#         # of every opponent piece that would flip.
#         all_flips = []

#         # Again, if the square is not empty, this cannot be a valid move.
#         if board[row][col] != self.EMPTY:
#             return all_flips

#         # Check every direction and combine all flips together.
#         for direction in self.directions:
#             row_change = direction[0]
#             col_change = direction[1]

#             flips_in_this_direction = self.get_flips_in_one_direction(
#                 board, row, col, player, row_change, col_change
#             )

#             for flip in flips_in_this_direction:
#                 all_flips.append(flip)

#         return all_flips

#     def is_valid_move(self, board, row, col, player):
#         # A move is valid in Othello if it flips at least one opponent piece.
#         flips = self.get_all_flips(board, row, col, player)

#         if len(flips) > 0:
#             return True
#         return False

#     def get_valid_moves(self, board, player):
#         # This checks every square on the board and collects all legal moves
#         # for the current player.
#         #
#         # The bot needs this because it must know what options it has before
#         # it can choose the best one.
#         valid_moves = []

#         for row in range(8):
#             for col in range(8):
#                 if self.is_valid_move(board, row, col, player):
#                     valid_moves.append((row, col))

#         return valid_moves

#     def apply_move(self, board, move, player):
#         # This function creates a NEW board showing what the game would
#         # look like after making the move.
#         #
#         # I make a copy instead of changing the original board directly.
#         # That way, the bot can safely test many possible moves.
#         row = move[0]
#         col = move[1]

#         flips = self.get_all_flips(board, row, col, player)

#         # If there are no flips, the move is invalid.
#         # I raise an error because if this happens during the bot's thinking,
#         # it means something went wrong in the logic.
#         if len(flips) == 0:
#             raise ValueError("Tried to apply an invalid move.")

#         new_board = copy.deepcopy(board)

#         # Place the new piece
#         new_board[row][col] = player

#         # Flip all captured opponent pieces
#         for flip in flips:
#             flip_row = flip[0]
#             flip_col = flip[1]
#             new_board[flip_row][flip_col] = player

#         return new_board

#     def count_pieces(self, board, player):
#         # Count how many pieces a player has on the board.
#         #
#         # This helps in scoring because later in the game, having more pieces
#         # starts to matter more.
#         total = 0

#         for row in board:
#             for value in row:
#                 if value == player:
#                     total += 1

#         return total

#     def count_corners(self, board, player):
#         # Count how many corners a player owns.
#         #
#         # Corners are some of the strongest positions in Othello,
#         # so I want the bot to care about them a lot.
#         corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
#         total = 0

#         for corner in corners:
#             row = corner[0]
#             col = corner[1]
#             if board[row][col] == player:
#                 total += 1

#         return total

#     def score_board_position(self, board, player):
#         # This scores the board based on WHERE pieces are located.
#         #
#         # Good positions like corners add points.
#         # Bad positions, especially dangerous squares near corners,
#         # can reduce points.
#         #
#         # This helps the bot avoid silly beginner mistakes like taking
#         # a bad square just because it flips many pieces immediately.
#         opponent = self.get_opponent(player)
#         score = 0

#         for row in range(8):
#             for col in range(8):
#                 if board[row][col] == player:
#                     score += self.position_scores[row][col]
#                 elif board[row][col] == opponent:
#                     score -= self.position_scores[row][col]

#         return score

#     def score_mobility(self, board, player):
#         # Mobility means "how many moves do I have?"
#         #
#         # In Othello, having more choices is usually a good thing.
#         # It gives you more control and can limit the opponent.
#         opponent = self.get_opponent(player)

#         my_moves = len(self.get_valid_moves(board, player))
#         opponent_moves = len(self.get_valid_moves(board, opponent))

#         return (my_moves - opponent_moves) * 8

#     def score_corners(self, board, player):
#         # This adds extra reward for corner control.
#         #
#         # I already care about corners in the position table,
#         # but I add even more weight here because corners are that important.
#         opponent = self.get_opponent(player)

#         my_corners = self.count_corners(board, player)
#         opponent_corners = self.count_corners(board, opponent)

#         return (my_corners - opponent_corners) * 50

#     def score_piece_difference(self, board, player):
#         # This measures who has more pieces on the board.
#         #
#         # But in Othello, piece count is tricky:
#         # early in the game it does not matter that much,
#         # late in the game it matters more.
#         #
#         # So I give it a small weight early and a bigger one later.
#         opponent = self.get_opponent(player)

#         my_pieces = self.count_pieces(board, player)
#         opponent_pieces = self.count_pieces(board, opponent)

#         total_pieces_on_board = my_pieces + opponent_pieces

#         if total_pieces_on_board < 20:
#             weight = 1
#         elif total_pieces_on_board < 45:
#             weight = 2
#         else:
#             weight = 4

#         return (my_pieces - opponent_pieces) * weight

#     def evaluate_board(self, board, player):
#         # This combines different ideas into one final score.
#         #
#         # Higher score = better board for the player.
#         #
#         # I am combining:
#         # 1. board position quality
#         # 2. mobility
#         # 3. corner ownership
#         # 4. piece difference
#         #
#         # The bot will compare these scores for different moves and choose
#         # the move with the highest total score.
#         score = 0

#         score += self.score_board_position(board, player)
#         score += self.score_mobility(board, player)
#         score += self.score_corners(board, player)
#         score += self.score_piece_difference(board, player)

#         return score

#     def choose_move(self, board, player):
#         # This is the main function the client will call.
#         #
#         # The job here is:
#         # 1. find all legal moves
#         # 2. try each one on a copied board
#         # 3. score the new board
#         # 4. return the move with the best score
#         #
#         # This is much simpler than minimax and easier to explain.
#         valid_moves = self.get_valid_moves(board, player)

#         # If there are no valid moves, return None.
#         # The server says it should not ask us for a move in that case,
#         # but I still keep this here to make the bot safer.
#         if len(valid_moves) == 0:
#             return None

#         best_move = None
#         best_score = None

#         for move in valid_moves:
#             # Make a test board after this move
#             new_board = self.apply_move(board, move, player)

#             # Score the board after the move
#             score = self.evaluate_board(new_board, player)

#             # If this is the first move we checked, it becomes the best so far.
#             if best_score is None:
#                 best_score = score
#                 best_move = move
#             else:
#                 # If this move gives a better score than the current best,
#                 # replace the old best move.
#                 if score > best_score:
#                     best_score = score
#                     best_move = move

#         return best_move































# bot/othello_ai.py

# I use copy so I can safely make a new board when testing moves.
# This is important because the bot needs to imagine possible moves
# without changing the real board it was given.
import copy


class OthelloAI:
    def __init__(self):
        # 0 means empty square on the board
        self.EMPTY = 0

        # These are the 8 directions we must check in Othello.
        # A move can flip pieces in any of these directions:
        # horizontal, vertical, and diagonal.
        self.directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        # These scores help the bot understand that some positions
        # on the board are better than others.
        #
        # Corners are very strong, so they get high scores.
        # Squares next to corners can be dangerous, so many of them
        # get negative scores.
        #
        # This helps the bot avoid "beginner trap" moves.
        self.position_scores = [
            [100, -20, 10, 5, 5, 10, -20, 100],
            [-20, -50, -2, -2, -2, -2, -50, -20],
            [10,   -2,  5, 1, 1,  5,  -2,  10],
            [5,    -2,  1, 0, 0,  1,  -2,   5],
            [5,    -2,  1, 0, 0,  1,  -2,   5],
            [10,   -2,  5, 1, 1,  5,  -2,  10],
            [-20, -50, -2, -2, -2, -2, -50, -20],
            [100, -20, 10, 5, 5, 10, -20, 100]
        ]

    def get_opponent(self, player):
        # This function simply returns the other player.
        # If player 1 is moving, then the opponent is player 2.
        # If player 2 is moving, then the opponent is player 1.
        if player == 1:
            return 2
        else:
            return 1

    def is_on_board(self, row, col):
        # This checks if a row and column are inside the 8x8 board.
        # We need this because while checking directions, we may
        # step off the board.
        if 0 <= row < 8 and 0 <= col < 8:
            return True
        return False

    def get_flips_in_one_direction(self, board, row, col, player, row_change, col_change):
        # This function checks one direction only.
        #
        # It answers this question:
        # "If the player places a piece at (row, col), what opponent
        # pieces would be flipped in this one direction?"
        flips = []

        # If the square is not empty, the move is illegal.
        if board[row][col] != self.EMPTY:
            return flips

        opponent = self.get_opponent(player)

        # Start by moving one step in the chosen direction.
        current_row = row + row_change
        current_col = col + col_change

        # The very first square in that direction must contain
        # an opponent piece, otherwise no capture can happen there.
        if not self.is_on_board(current_row, current_col):
            return []

        if board[current_row][current_col] != opponent:
            return []

        # Keep moving while we keep seeing opponent pieces.
        while self.is_on_board(current_row, current_col) and board[current_row][current_col] == opponent:
            flips.append((current_row, current_col))
            current_row += row_change
            current_col += col_change

        # If we ran off the board, this direction does not count.
        # A valid Othello capture must end on one of our own pieces.
        if not self.is_on_board(current_row, current_col):
            return []

        # If the line ends on our own piece, then all the opponent
        # pieces in between are valid flips.
        if board[current_row][current_col] == player:
            return flips

        # If the line ended on an empty square, no capture happens.
        return []

    def get_all_flips(self, board, row, col, player):
        # This checks all 8 directions for a move.
        #
        # It returns a list of every piece that would be flipped
        # if the player plays at (row, col).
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

    def is_valid_move(self, board, row, col, player):
        # In Othello, a move is valid only if it flips at least one
        # opponent piece.
        flips = self.get_all_flips(board, row, col, player)

        if len(flips) > 0:
            return True
        return False

    def get_valid_moves(self, board, player):
        # This finds all legal moves for the player by checking
        # every square on the board.
        valid_moves = []

        for row in range(8):
            for col in range(8):
                if self.is_valid_move(board, row, col, player):
                    valid_moves.append((row, col))

        return valid_moves

    def apply_move(self, board, move, player):
        # This function returns a NEW board after making a move.
        #
        # We do this because the bot needs to imagine future moves.
        # If we changed the original board directly, later calculations
        # would become wrong.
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
        # Count how many pieces a player has on the board.
        total = 0

        for row in board:
            for value in row:
                if value == player:
                    total += 1

        return total

    def count_corners(self, board, player):
        # Count how many corners the player owns.
        # Corners are extremely valuable in Othello.
        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        total = 0

        for corner in corners:
            row = corner[0]
            col = corner[1]
            if board[row][col] == player:
                total += 1

        return total

    def score_board_position(self, board, player):
        # This scores the board based on where pieces are located.
        #
        # This matters because not every square is equally valuable.
        opponent = self.get_opponent(player)
        score = 0

        for row in range(8):
            for col in range(8):
                if board[row][col] == player:
                    score += self.position_scores[row][col]
                elif board[row][col] == opponent:
                    score -= self.position_scores[row][col]

        return score

    def score_mobility(self, board, player):
        # Mobility means how many legal moves a player has.
        #
        # Usually, having more possible moves is a good thing because
        # it gives you more control and more choices.
        opponent = self.get_opponent(player)

        my_moves = len(self.get_valid_moves(board, player))
        opponent_moves = len(self.get_valid_moves(board, opponent))

        return (my_moves - opponent_moves) * 8

    def score_corners(self, board, player):
        # This gives extra reward for owning corners.
        # I already reward corners in position_scores, but I add
        # extra weight here because corners are especially important.
        opponent = self.get_opponent(player)

        my_corners = self.count_corners(board, player)
        opponent_corners = self.count_corners(board, opponent)

        return (my_corners - opponent_corners) * 50

    def score_piece_difference(self, board, player):
        # This checks who has more pieces on the board.
        #
        # In Othello, this should matter a little early on,
        # but much more later in the game.
        opponent = self.get_opponent(player)

        my_pieces = self.count_pieces(board, player)
        opponent_pieces = self.count_pieces(board, opponent)

        total_pieces_on_board = my_pieces + opponent_pieces

        # Increase the importance of piece count later in the game
        if total_pieces_on_board < 20:
            weight = 1
        elif total_pieces_on_board < 45:
            weight = 2
        else:
            weight = 4

        return (my_pieces - opponent_pieces) * weight

    def evaluate_board(self, board, player):
        # This combines different scoring ideas into one final score.
        #
        # Higher score = better position for the player.
        #
        # This is important because minimax needs a way to judge
        # board states when it cannot search all the way to the end
        # of the game.
        score = 0

        score += self.score_board_position(board, player)
        score += self.score_mobility(board, player)
        score += self.score_corners(board, player)
        score += self.score_piece_difference(board, player)

        return score

    def game_is_over(self, board):
        # The game is over when neither player has a valid move.
        player_1_moves = self.get_valid_moves(board, 1)
        player_2_moves = self.get_valid_moves(board, 2)

        if len(player_1_moves) == 0 and len(player_2_moves) == 0:
            return True
        return False

    def choose_search_depth(self, board):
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
        #
        # Parameters:
        # board = current board state
        # depth = how many more levels to search
        # current_player = whose turn it is right now in this imaginary future
        # main_player = the player we are choosing a move for originally
        # alpha = best guaranteed score so far for maximizing side
        # beta = best guaranteed score so far for minimizing side

        # Base case:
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

    def choose_move(self, board, player):
        # This is the main function the client calls.
        #
        # Job:
        # 1. find legal moves
        # 2. try each one
        # 3. use minimax to look ahead
        # 4. choose the move with the best future result
        valid_moves = self.get_valid_moves(board, player)

        if len(valid_moves) == 0:
            return None

        # If a corner is available, take it immediately.
        # Corners are extremely strong in Othello because they cannot
        # be flipped later, so this is almost always a very good move.
        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]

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