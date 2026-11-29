import json
import os

SAVE_FILE = "save.json"

# Default values for a brand new game. Add new variables here.
DEFAULT_STATE = {
    "total": 0,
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
    """Put your actual game logic in here."""
    print(f"Current total: {state['total']}")

    try:
        number = float(input("Enter a number: "))
    except ValueError:
        print("That's not a number!")
        return

    # Keep whole numbers clean (5 instead of 5.0)
    if number.is_integer():
        number = int(number)

    state["total"] += number
    print(f"New total: {state['total']}")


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
