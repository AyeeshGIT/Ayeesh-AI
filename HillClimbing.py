
def hill_climbing(graph, values, initial_state):

    current = initial_state
    path = [current]

    if current not in graph:
        print("Invalid initial state")
        return

    while True:

        neighbors = graph[current]

        if not neighbors:
            break

        # Select neighbor with highest value
        next_node = max(neighbors, key=lambda n: values[n])

        # Stop if no better neighbor exists
        if values[next_node] <= values[current]:
            break

        current = next_node
        path.append(current)

    print("Path:", path)
    print("Final State:", current)
    print("Final Value:", values[current])


graph = {
    'A': ['B','C'],
    'B' : ['D'],
    'C' : ['E'],
    'D' : [],
    'E' : []
}

values = {
    'A': 2,
    'B': 8,
    'C': 4,
    'D': 6,
    'E': 10
}

initial_state = 'A'

hill_climbing(graph, values, initial_state)
