
def alpha_beta(depth, node, maximizing, values, alpha, beta, max_depth):
    global evaluated, pruning

    if depth == max_depth:
        evaluated += 1
        return values[node]

    if maximizing:
        best = float('-inf')

        for i in range(2):
            value = alpha_beta(depth + 1, 2 * node + i, False,
                               values, alpha, beta, max_depth)

            best = max(best, value)
            alpha = max(alpha, best)

            if beta <= alpha:
                if i == 0:
                    pruning += 1
                break

        return best

    else:
        best = float('inf')

        for i in range(2):
            value = alpha_beta(depth + 1, 2 * node + i, True,
                               values, alpha, beta, max_depth)

            best = min(best, value)
            beta = min(beta, best)

            if beta <= alpha:
                if i == 0:
                    pruning += 1
                break

        return best


# Main program
depth_limit = int(input("Depth Limit: "))

n = 2 ** depth_limit

print("Number of Leaf Nodes Required:", n)

values = list(map(int, input("Leaf Values: ").split(",")))

if len(values) != n:
    print("Invalid number of leaf values")

else:
    evaluated = 0
    pruning = 0

    result = alpha_beta(0, 0, True, values,
                        float('-inf'), float('inf'), depth_limit)

    print("Optimal Value:", result)
    print("Leaf Nodes Evaluated:", evaluated, "of", n)
    print("Pruning Events:", pruning)
