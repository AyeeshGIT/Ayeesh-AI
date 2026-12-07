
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

        next_node = max(neighbors, key=lambda n: values[n])

        if values[next_node] <= values[current]:
            break

        current = next_node
        path.append(current)

    print("\nPath:", path)
    print("Final State:", current)
    print("Final Value:", values[current])


# Main Program

print("Enter Graph:")
graph = eval(input())

print("\nEnter Values:")
values = eval(input())

initial_state = input("\nEnter Initial State: ").upper()

hill_climbing(graph, values, initial_state)
