
def vacuum_agent(location, status_A, status_B):

    if location == "A" and status_A == "Dirty":
        return "SUCK"

    elif location == "B" and status_B == "Dirty":
        return "SUCK"

    elif status_A == "Dirty":
        return "LEFT"

    elif status_B == "Dirty":
        return "RIGHT"

    else:
        return "NO-OP"


def vacuum_simulation(location, status_A, status_B):

    print("\nVACUUM CLEANER AGENT SIMULATION")
    print("Initial Location:", location)
    print("Room A:", status_A)
    print("Room B:", status_B)

    print("\nSimulation Steps:")

    step = 1

    while True:
        action = vacuum_agent(location, status_A, status_B)

        if action == "NO-OP":
            break

        if action == "SUCK" and location == "A":
            status_A = "Clean"

        elif action == "SUCK" and location == "B":
            status_B = "Clean"

        elif action == "LEFT":
            location = "A"

        elif action == "RIGHT":
            location = "B"

        print("\nStep", step)
        print("Action:", action)
        print("Location:", location)
        print("Room A:", status_A)
        print("Room B:", status_B)

        step += 1

    print("\nFinal Environment State:")
    print("Final Location:", location)
    print("Room A:", status_A)
    print("Room B:", status_B)
    print("Simulation Completed!")


# Main Program

location = input("Enter Initial Location (A/B): ").upper()
status_A = input("Enter Room A Status (Dirty/Clean): ").capitalize()
status_B = input("Enter Room B Status (Dirty/Clean): ").capitalize()

vacuum_simulation(location, status_A, status_B)
