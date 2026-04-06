from bot.othello_ai import OthelloAI
import copy
import pytest

player_one = 1
player_two = 2

def initial_board():
    # Standard Othello starting position
    return [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0],
        [0, 0, 0, 2, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def full_board_player_1():
    return [
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
    ]


def board_with_horizontal_flip():
    return [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [1, 2, 2, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def board_with_vertical_flip():
    return [
        [1, 0, 0, 0, 0, 0, 0, 0],
        [2, 0, 0, 0, 0, 0, 0, 0],
        [2, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def board_with_diagonal_flip():
    return [
        [1, 0, 0, 0, 0, 0, 0, 0],
        [0, 2, 0, 0, 0, 0, 0, 0],
        [0, 0, 2, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def board_with_corner_move_for_player_1():
    return [
        [0, 2, 1, 0, 0, 0, 0, 0],
        [2, 2, 0, 0, 0, 0, 0, 0],
        [1, 0, 1, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 2, 0, 0, 0],
        [0, 0, 0, 2, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def board_where_current_player_must_pass():
    # Player 1 has no valid move, but player 2 should have at least one
    return [
        [1, 1, 1, 1, 1, 1, 1, 0],
        [1, 1, 1, 1, 1, 1, 2, 0],
        [1, 1, 1, 1, 1, 2, 1, 0],
        [1, 1, 1, 1, 2, 1, 1, 0],
        [1, 1, 1, 2, 1, 1, 1, 0],
        [1, 1, 2, 1, 1, 1, 1, 0],
        [1, 2, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def test_get_opponent():
    ai = OthelloAI()

    assert ai.get_opponent(player_one) == player_two
    assert ai.get_opponent(player_two) == player_one


def test_is_on_board_true_cases():
    ai = OthelloAI()
    assert ai.is_on_board(0, 0) is True
    assert ai.is_on_board(7, 7) is True
    assert ai.is_on_board(3, 4) is True


def test_is_on_board_false_cases():
    ai = OthelloAI()
    assert ai.is_on_board(-1, 0) is False
    assert ai.is_on_board(0, -1) is False
    assert ai.is_on_board(8, 0) is False
    assert ai.is_on_board(0, 8) is False


def test_initial_valid_moves_player_1():
    ai = OthelloAI()
    board = initial_board()
    moves = set(ai.get_valid_moves(board, 1))
    expected = {(2, 4), (3, 5), (4, 2), (5, 3)}
    assert moves == expected


def test_initial_valid_moves_player_2():
    ai = OthelloAI()
    board = initial_board()
    moves = set(ai.get_valid_moves(board, 2))
    expected = {(2, 3), (3, 2), (4, 5), (5, 4)}
    assert moves == expected


def test_invalid_move_on_occupied_square():
    ai = OthelloAI()
    board = initial_board()
    assert ai.is_valid_move(board, 3, 3, 1) is False
    assert ai.is_valid_move(board, 3, 4, 2) is False


def test_invalid_move_that_flips_nothing():
    ai = OthelloAI()
    board = initial_board()
    assert ai.is_valid_move(board, 0, 0, 1) is False
    assert ai.is_valid_move(board, 7, 7, 2) is False


def test_horizontal_flips_are_found_correctly():
    ai = OthelloAI()
    board = board_with_horizontal_flip()
    flips = ai.get_all_flips(board, 2, 3, 1)
    assert set(flips) == {(2, 1), (2, 2)}


def test_vertical_flips_are_found_correctly():
    ai = OthelloAI()
    board = board_with_vertical_flip()
    flips = ai.get_all_flips(board, 3, 0, 1)
    assert set(flips) == {(1, 0), (2, 0)}


def test_diagonal_flips_are_found_correctly():
    ai = OthelloAI()
    board = board_with_diagonal_flip()
    flips = ai.get_all_flips(board, 3, 3, 1)
    assert set(flips) == {(1, 1), (2, 2)}


def test_apply_move_flips_piece_on_initial_board():
    ai = OthelloAI()
    board = initial_board()
    new_board = ai.apply_move(board, (2, 4), 1)

    assert new_board[2][4] == 1
    assert new_board[3][4] == 1


def test_apply_move_flips_multiple_horizontal_pieces():
    ai = OthelloAI()
    board = board_with_horizontal_flip()
    new_board = ai.apply_move(board, (2, 3), 1)

    assert new_board[2][0] == 1
    assert new_board[2][1] == 1
    assert new_board[2][2] == 1
    assert new_board[2][3] == 1


def test_apply_move_flips_multiple_vertical_pieces():
    ai = OthelloAI()
    board = board_with_vertical_flip()
    new_board = ai.apply_move(board, (3, 0), 1)

    assert new_board[0][0] == 1
    assert new_board[1][0] == 1
    assert new_board[2][0] == 1
    assert new_board[3][0] == 1


def test_apply_move_flips_multiple_diagonal_pieces():
    ai = OthelloAI()
    board = board_with_diagonal_flip()
    new_board = ai.apply_move(board, (3, 3), 1)

    assert new_board[0][0] == 1
    assert new_board[1][1] == 1
    assert new_board[2][2] == 1
    assert new_board[3][3] == 1


def test_apply_move_does_not_change_original_board():
    ai = OthelloAI()
    board = initial_board()
    original = copy.deepcopy(board)

    ai.apply_move(board, (2, 4), 1)

    assert board == original


def test_apply_move_raises_error_for_invalid_move():
    ai = OthelloAI()
    board = initial_board()

    with pytest.raises(ValueError):
        ai.apply_move(board, (0, 0), 1)


def test_count_pieces_on_initial_board():
    ai = OthelloAI()
    board = initial_board()

    assert ai.count_pieces(board, 1) == 2
    assert ai.count_pieces(board, 2) == 2


def test_count_corners():
    ai = OthelloAI()
    board = [
        [1, 0, 0, 0, 0, 0, 0, 2],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [2, 0, 0, 0, 0, 0, 0, 1],
    ]

    assert ai.count_corners(board, 1) == 2
    assert ai.count_corners(board, 2) == 2


def test_score_board_position_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.score_board_position(board, 1)

    assert isinstance(score, int)


def test_score_mobility_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.score_mobility(board, 1)

    assert isinstance(score, int)


def test_score_corners_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.score_corners(board, 1)

    assert isinstance(score, int)


def test_score_piece_difference_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.score_piece_difference(board, 1)

    assert isinstance(score, int)


def test_evaluate_board_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.evaluate_board(board, 1)

    assert isinstance(score, int)


def test_game_is_over_false_on_initial_board():
    ai = OthelloAI()
    board = initial_board()
    assert ai.game_is_over(board) is False


def test_game_is_over_true_on_full_board():
    ai = OthelloAI()
    board = full_board_player_1()
    assert ai.game_is_over(board) is True


def test_choose_search_depth_early_game():
    ai = OthelloAI()
    board = initial_board()
    depth = ai.choose_search_depth(board)
    assert depth == 3


def test_choose_search_depth_late_game():
    ai = OthelloAI()
    board = [
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 0],
    ]
    depth = ai.choose_search_depth(board)
    assert depth == 5


def test_minimax_returns_number():
    ai = OthelloAI()
    board = initial_board()
    score = ai.minimax(board, 2, 1, 1, float("-inf"), float("inf"))

    assert isinstance(score, (int, float))


def test_minimax_handles_pass_turn():
    ai = OthelloAI()
    board = board_where_current_player_must_pass()

    score = ai.minimax(board, 2, 1, 1, float("-inf"), float("inf"))
    assert isinstance(score, (int, float))


def test_choose_move_returns_valid_move_on_initial_board_for_player_1():
    ai = OthelloAI()
    board = initial_board()

    move = ai.choose_move(board, 1)

    assert move in ai.get_valid_moves(board, 1)


def test_choose_move_returns_valid_move_on_initial_board_for_player_2():
    ai = OthelloAI()
    board = initial_board()

    move = ai.choose_move(board, 2)

    assert move in ai.get_valid_moves(board, 2)


def test_choose_move_returns_none_when_no_moves_exist():
    ai = OthelloAI()
    board = full_board_player_1()

    move = ai.choose_move(board, 1)
    assert move is None


def test_choose_move_prefers_corner_when_available():
    ai = OthelloAI()
    board = board_with_corner_move_for_player_1()

    move = ai.choose_move(board, 1)

    assert move == (0, 0)


def test_choose_move_does_not_change_original_board():
    ai = OthelloAI()
    board = initial_board()
    original = copy.deepcopy(board)

    ai.choose_move(board, 1)

    assert board == original


def test_get_opponent_raises_error_for_invalid_player():
    ai = OthelloAI()

    with pytest.raises(ValueError):
        ai.get_opponent(3)

def finished_board_player_one_wins():
    return [
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 2],
    ]

def test_minimax_returns_large_positive_score_for_terminal_win():
    ai = OthelloAI()
    board = finished_board_player_one_wins()

    score = ai.minimax(board, 3, 1, 1, float("-inf"), float("inf"))

    assert score == 100000


def test_position_scores_is_8_by_8():
    ai = OthelloAI()

    assert len(ai.position_scores) == 8
    assert all(len(row) == 8 for row in ai.position_scores)

def test_get_all_flips_returns_empty_for_occupied_square():
    ai = OthelloAI()
    board = initial_board()

    flips = ai.get_all_flips(board, 3, 3, 1)

    assert flips == []

def test_get_valid_moves_returns_empty_when_no_moves_exist():
    ai = OthelloAI()
    board = full_board_player_1()

    moves = ai.get_valid_moves(board, 1)

    assert moves == []
