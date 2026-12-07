import math

# --- CORE MINIMAX ALGORITHM ---

def terminal_test(state):
    """Returns True if the game is over (win/loss/draw), else False."""
    board, _ = state
    if check_winner(board) is not None:
        return True
    for row in board:
        if '_' in row:
            return False
    return True


def utility(state, max_player, min_player):
    """
    UTILITY(state)
    +1 if MAX wins, -1 if MIN wins, 0 for draw.
    """
    board, _ = state
    winner = check_winner(board)
    if winner == max_player:
        return 1
    elif winner == min_player:
        return -1
    else:
        return 0


def actions(state):
    """Returns list of legal actions (r, c) available in current state."""
    board, _ = state
    moves = []
    for r in range(3):
        for c in range(3):
            if board[r][c] == '_':
                moves.append((r, c))
    return moves


def result(state, action, max_player, min_player):
    """Returns new state resulting from playing action in current state."""
    board, current_player = state
    r, c = action
    new_board = [row[:] for row in board]
    new_board[r][c] = current_player
    next_player = min_player if current_player == max_player else max_player
    return (new_board, next_player)


def max_value(state, max_player, min_player):
    """MAX-VALUE(state)"""
    if terminal_test(state):
        return utility(state, max_player, min_player)

    v = -math.inf
    for action in actions(state):
        next_state = result(state, action, max_player, min_player)
        v = max(v, min_value(next_state, max_player, min_player))
    return v


def min_value(state, max_player, min_player):
    """MIN-VALUE(state)"""
    if terminal_test(state):
        return utility(state, max_player, min_player)

    v = math.inf
    for action in actions(state):
        next_state = result(state, action, max_player, min_player)
        v = min(v, max_value(next_state, max_player, min_player))
    return v


def minimax_decision(state, max_player, min_player):
    """
    MINIMAX-DECISION(state)
    Returns best move for computer player using Minimax recursion.
    """
    best_action = None
    best_val = -math.inf

    for action in actions(state):
        next_state = result(state, action, max_player, min_player)
        val = min_value(next_state, max_player, min_player)
        if val > best_val:
            best_val = val
            best_action = action

    return best_action


# --- HELPER & GAME UI FUNCTIONS ---

def check_winner(board):
    """Checks board for 3-in-a-row winner ('X' or 'O')."""
    for i in range(3):
        if board[i][0] != '_' and board[i][0] == board[i][1] == board[i][2]:
            return board[i][0]
        if board[0][i] != '_' and board[0][i] == board[1][i] == board[2][i]:
            return board[0][i]
    if board[0][0] != '_' and board[0][0] == board[1][1] == board[2][2]:
        return board[0][0]
    if board[0][2] != '_' and board[0][2] == board[1][1] == board[2][0]:
        return board[0][2]
    return None


def print_board(board):
    """Displays current board state."""
    print("\n  1 2 3")
    for idx, row in enumerate(board, start=1):
        print(f"{idx} " + " ".join(row))
    print()


def get_human_move(board):
    """Gets and validates row, column input from the player."""
    while True:
        try:
            inp = input("Enter your move as 'row col' (e.g., 1 2): ").strip().split()
            if len(inp) != 2:
                print("Invalid input format. Provide two numbers separated by a space.")
                continue
            r, c = int(inp[0]) - 1, int(inp[1]) - 1
            if 0 <= r <= 2 and 0 <= c <= 2:
                if board[r][c] == '_':
                    return (r, c)
                else:
                    print("Position already taken! Pick an empty slot.")
            else:
                print("Position out of range! Use values 1, 2, or 3.")
        except ValueError:
            print("Invalid input! Please enter integers.")


# --- MAIN INTERACTIVE GAME LOOP ---

def play_game():
    board = [['_' for _ in range(3)] for _ in range(3)]

    print("=== TIC-TAC-TOE vs AI (MINIMAX) ===")

    # Choose Symbol
    human_symbol = ""
    while human_symbol not in ['X', 'O']:
        human_symbol = input("Choose your symbol (X/O): ").strip().upper()
    computer_symbol = 'O' if human_symbol == 'X' else 'X'

    # Choose who starts
    first = ""
    while first not in ['H', 'C']:
        first = input("Who goes first? Human (H) or Computer (C): ").strip().upper()
    current_player = human_symbol if first == 'H' else computer_symbol

    print_board(board)

    # Main Play Loop
    while True:
        state = (board, current_player)

        if terminal_test(state):
            winner = check_winner(board)
            if winner == human_symbol:
                print("Congratulations! You won!")
            elif winner == computer_symbol:
                print("Computer wins! Better luck next time.")
            else:
                print("It's a draw!")
            break

        if current_player == human_symbol:
            print("Your turn:")
            r, c = get_human_move(board)
            board[r][c] = human_symbol
            print_board(board)
            current_player = computer_symbol
        else:
            print("Computer is calculating move...")
            move = minimax_decision(state, computer_symbol, human_symbol)
            board[move[0]][move[1]] = computer_symbol
            print(f"Computer places {computer_symbol} at position ({move[0]+1}, {move[1]+1})")
            print_board(board)
            current_player = human_symbol


if __name__ == "__main__":
    play_game()