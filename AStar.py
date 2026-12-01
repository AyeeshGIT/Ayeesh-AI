
import heapq

def astar(graph, start, goal, heuristic):

    # Validate start and goal nodes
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


# Test Case 8
start = 'X'
goal = 'H'

path, cost, message = astar(graph, start, goal, heuristic)

print(message)

if path:
    print("Shortest Path:", path)
    print("Total Cost:", cost)

