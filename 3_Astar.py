
import heapq


def astar(graph, start, goal, heuristic):

    if start not in graph:
        return None, None, "Invalid start node"

    if goal not in graph:
        return None, None, "Invalid goal node"

    open_list = [(heuristic[start], start)]

    g_score = {node: float('inf') for node in graph}
    g_score[start] = 0

    came_from = {}

    while open_list:

        f, current = heapq.heappop(open_list)

        if current == goal:
            path = []

            while current in came_from:
                path.append(current)
                current = came_from[current]

            path.append(start)
            path.reverse()

            return path, g_score[goal], "Success"

        for neighbor, cost in graph[current].items():

            tentative_g = g_score[current] + cost

            if tentative_g < g_score[neighbor]:

                came_from[neighbor] = current
                g_score[neighbor] = tentative_g

                f_score = tentative_g + heuristic[neighbor]

                heapq.heappush(open_list, (f_score, neighbor))

    return None, None, "No path found"


# Graph values
graph = {
    'A': {'B': 1, 'C': 2, 'H': 7},
    'B': {'D': 4, 'E': 6},
    'C': {'F': 3, 'G': 2},
    'D': {'E': 7},
    'E': {},
    'F': {'H': 1},
    'G': {'H': 2},
    'H': {}
}

# Heuristic values
heuristic = {
    'A': 5, 'B': 3, 'C': 4, 'D': 2,
    'E': 6, 'F': 3, 'G': 1, 'H': 0
}


# Test Case 1 - Find the optimal path
start = input("Enter Start Node: ").upper()
goal = input("Enter Goal Node: ").upper()

path, cost, message = astar(graph, start, goal, heuristic)

print("\nStart Node:", start)
print("Goal Node:", goal)

if path:
    print("Shortest Path:", " -> ".join(path))
    print("Total Cost:", cost)
else:
    print(message)

