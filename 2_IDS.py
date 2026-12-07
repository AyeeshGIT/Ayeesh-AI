
def depth_limited_search(node, goal, graph, limit, path):
    if node == goal:
        return path + [node]

    if limit == 0:
        return "cutoff"

    cutoff_occurred = False

    for child in graph.get(node, []):
        if child not in path:
            result = depth_limited_search(
                child, goal, graph, limit - 1, path + [node]
            )

            if result == "cutoff":
                cutoff_occurred = True
            elif result != "failure":
                return result

    if cutoff_occurred:
        return "cutoff"

    return "failure"


def iterative_deepening_search(initial, goal, graph, maximum_depth):
    for depth in range(maximum_depth + 1):
        result = depth_limited_search(
            initial, goal, graph, depth, []
        )

        if result != "cutoff" and result != "failure":
            return result

    return None


# Main program

initial = input("Enter Initial State: ")
goal = input("Enter Goal State: ")
maximum_depth = int(input("Enter Maximum Depth: "))

graph = {}

print("\nEnter search tree (node: children, - if none)")
print("Enter DONE when finished:")

while True:
    entry = input()

    if entry.upper() == "DONE":
        break

    node, children = entry.split(":", 1)
    node = node.strip()
    children = children.strip()

    if children == "-":
        graph[node] = []
    else:
        graph[node] = [
            child.strip() for child in children.split(",")
        ]


print("\nInitial State:", initial)
print("Goal State:", goal)
print("Maximum Depth:", maximum_depth)

print("Search Tree:")
for node, children in graph.items():
    if children:
        print(node + ":", ", ".join(children))
    else:
        print(node + ": -")

result = iterative_deepening_search(
    initial, goal, graph, maximum_depth
)

if result:
    print("\nGoal Found!")
    print("Solution Path:", " -> ".join(result))
    print("Depth:", len(result) - 1)
else:
    print("\nGoal not found within the specified maximum depth.")




