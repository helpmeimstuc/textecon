import json
import os
import time

SAVE_FILE = "save.json"

# Default values for a brand new game. Add new variables here.
DEFAULT_STATE = {
    "money": 0,
}


def load_game():
    """Load saved data, or start fresh if there's no save file."""
    state = DEFAULT_STATE.copy()
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                state.update(json.load(f))  # keeps new defaults if save is older
        except (json.JSONDecodeError, OSError):
            print("Save file was corrupted, starting fresh.")
    return state


def save_game(state):
    """Write the game state to disk."""
    with open(SAVE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def game_loop(state):

    decision = input("enter command: ").lower()
    match decision:
        case "add":
            add_money(state)
        case "reset":
            reset_game(state)
        case "quit":
            print("Exiting...")
            return
        case "help":
            print(" add \n reset \n quit \n help")
        case _:
            print("Invalid input. Please try again.")

    game_loop(state)  # loop back to the start

    

def reset_game(state):
    """Reset the game state to default values."""
    state.clear()
    state.update(DEFAULT_STATE)
    print("Game has been reset.")

def add_money(state):
    try:
        number = float(input("How much money do you want to add? "))
    except ValueError:
        print("That's not a number!")
        return

    # Keep whole numbers clean (5 instead of 5.0)
    if number.is_integer():
        number = int(number)

    state["money"] += number
    print(f"New money: {state['money']}")


def main():
    state = load_game()
    try:
        game_loop(state)
    except (KeyboardInterrupt, EOFError):
        print("\nExiting...")
    finally:
        save_game(state)  # always saves, even on Ctrl+C
        print("Game saved.")


if __name__ == "__main__":
    main()
