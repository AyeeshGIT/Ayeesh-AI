
import random
import math

def objective(x):
    return (x - 3) ** 2


def simulated_annealing():

    initial_state = float(input("Enter Initial State: "))
    temperature = float(input("Enter Initial Temperature: "))
    cooling_rate = float(input("Enter Cooling Rate: "))
    min_temperature = float(input("Enter Minimum Temperature: "))
    max_iterations = int(input("Enter Maximum Iterations: "))
    seed = int(input("Enter Random Seed: "))

    random.seed(seed)

    current = initial_state
    best = current

    iteration = 0

    while temperature > min_temperature and iteration < max_iterations:

        # Generate a random neighboring solution
        next_state = current + random.uniform(-1, 1)

        # Calculate change in function value
        delta = objective(next_state) - objective(current)

        # Accept better solution
        if delta < 0:
            current = next_state

        # Accept worse solution with probability
        else:
            probability = math.exp(-delta / temperature)

            if random.random() < probability:
                current = next_state

        # Update best solution
        if objective(current) < objective(best):
            best = current

        # Reduce temperature
        temperature *= cooling_rate
        iteration += 1

    print("\nBest State (x): {:.6f}".format(best))
    print("Minimum Function Value: {:.8f}".format(objective(best)))


simulated_annealing()



