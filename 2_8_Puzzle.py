import heapq

GOAL_STATE = (
    (1, 2, 3),
    (4, 5, 6),
    (7, 8, 0)
)

class Node:
    def __init__(self, state, parent=None, action=None, path_cost=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost


def position_of_blank(state):
    """POSITION-OF-BLANK(state)"""
    for r in range(3):
        for c in range(3):
            if state[r][c] == 0:
                return r, c
    return None


def position(tile, state):
    """POSITION(t, state)"""
    for r in range(3):
        for c in range(3):
            if state[r][c] == tile:
                return r, c
    return None


def manhattan_distance(state):
    """MANHATTAN-DISTANCE(state)"""
    distance = 0
    for r in range(3):
        for c in range(3):
            t = state[r][c]
            if t != 0:
                goal_r, goal_c = position(t, GOAL_STATE)
                distance += abs(r - goal_r) + abs(c - goal_c)
    return distance


def actions(state):
    """ACTIONS(node.state)"""
    r, c = position_of_blank(state)
    valid_actions = []
    if r > 0:
        valid_actions.append('UP')
    if r < 2:
        valid_actions.append('DOWN')
    if c > 0:
        valid_actions.append('LEFT')
    if c < 2:
        valid_actions.append('RIGHT')
    return valid_actions


def child_node(problem, node, action):
    """CHILD-NODE(problem, node, action)"""
    state = [list(row) for row in node.state]
    r, c = position_of_blank(node.state)

    if action == 'UP':
        state[r][c], state[r - 1][c] = state[r - 1][c], state[r][c]
    elif action == 'DOWN':
        state[r][c], state[r + 1][c] = state[r + 1][c], state[r][c]
    elif action == 'LEFT':
        state[r][c], state[r][c - 1] = state[r][c - 1], state[r][c]
    elif action == 'RIGHT':
        state[r][c], state[r][c + 1] = state[r][c + 1], state[r][c]

    new_state = tuple(tuple(row) for row in state)

    return Node(
        state=new_state,
        parent=node,
        action=action,
        path_cost=node.path_cost + 1
    )


def goal_test(problem, state):
    """GOAL-TEST(problem, node.state)"""
    return state == GOAL_STATE


def solution_nodes(node):
    """Reconstructs path nodes from start to goal."""
    path = []
    curr = node
    while curr is not None:
        path.append(curr)
        curr = curr.parent
    path.reverse()
    return path


def eight_puzzle_a_star(initial_state):
    """8-PUZZLE-A-STAR(problem)"""
    node = Node(initial_state)

    frontier = []
    counter = 0

    g_node = 0
    f_node = g_node + manhattan_distance(node.state)

    heapq.heappush(frontier, (f_node, counter, node))
    explored = set()

    while len(frontier) > 0:
        f_val, _, node = heapq.heappop(frontier)

        if goal_test(None, node.state):
            return solution_nodes(node)

        if node.state not in explored:
            explored.add(node.state)

            for action in actions(node.state):
                child = child_node(None, node, action)
                g_child = child.path_cost
                f_child = g_child + manhattan_distance(child.state)

                if child.state not in explored:
                    counter += 1
                    heapq.heappush(frontier, (f_child, counter, child))

    return None


def print_board(state):
    """Prints 3x3 board state."""
    for row in state:
        print(" ".join(str(val) if val != 0 else '_' for val in row))


def is_solvable(state):
    """Checks inversion count to confirm if state is solvable."""
    flat_list = [tile for row in state for tile in row if tile != 0]
    inversions = 0
    for i in range(len(flat_list)):
        for j in range(i + 1, len(flat_list)):
            if flat_list[i] > flat_list[j]:
                inversions += 1
    # Solvable if inversions are even
    return inversions % 2 == 0


def get_user_board():
    """Reads and validates 3x3 board input from the user."""
    print("Enter the initial 8-puzzle board row by row.")
    print("Use numbers 1-8 for tiles and 0 or _ for the blank space.\n")

    board = []
    elements = set()

    for i in range(3):
        while True:
            row_str = input(f"Enter Row {i+1} (3 values separated by spaces): ").strip()
            tokens = row_str.split()
            if len(tokens) != 3:
                print("Error: Please enter exactly 3 values.")
                continue

            row_vals = []
            valid = True
            for t in tokens:
                if t == '_':
                    val = 0
                else:
                    try:
                        val = int(t)
                    except ValueError:
                        valid = False
                        break

                if val < 0 or val > 8 or val in elements:
                    valid = False
                    break
                row_vals.append(val)

            if not valid:
                print("Error: Invalid numbers or duplicate values detected. Use numbers 0-8.")
                continue

            for v in row_vals:
                elements.add(v)
            board.append(tuple(row_vals))
            break

    return tuple(board)


# --- MAIN INTERACTIVE PROGRAM ---

if __name__ == "__main__":
    initial_board = get_user_board()

    print("\nInitial State:")
    print_board(initial_board)
    print()

    if not is_solvable(initial_board):
        print("This puzzle state is un-solvable!")
    else:
        print("Solving puzzle using A* Search...\n")
        path = eight_puzzle_a_star(initial_board)

        if path:
            print("--- Solution Steps ---")
            for step_idx in range(1, len(path)):
                curr_node = path[step_idx]
                print(f"Move {step_idx}: {curr_node.action}")
                print_board(curr_node.state)
                print()

            print("Goal State Reached!")
            print(f"Solution Cost = {len(path) - 1}")
        else:
            print("No solution found.")