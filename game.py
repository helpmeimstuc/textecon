import json
import os
import time

SAVE_FILE = "save.json"

# Default values for a brand new game. Add new variables here.
DEFAULT_STATE = {
    "money": 0,
    "multiplier": 1,
    "items": {},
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
    state.setdefault("last_updated", time.time())
    update_income(state)
    return state


def save_game(state):
    """Write the game state to disk."""
    update_income(state)
    with open(SAVE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def game_loop(state):

    decision = input("enter command: ").lower()
    decision = decision.split()
    update_income(state)
    match decision[0]:
        case "add":
            add_money(state)
        case "view":
            view(state)
        case "buy":
            item_name = decision[1].strip() if len(decision) > 1 else input("What do you want to buy? ").strip()
            try:
                cost = float(input("How much does it cost? "))
            except ValueError:
                print("That's not a valid cost!")
            else:
                buy_item(state, item_name, cost, len(decision) > 2 and int(decision[2]) or 1)
        case "reset":
            reset_game(state)
        case "quit":
            print("Exiting...")
            return
        case "help":
            print(" add \n view \n buy \n reset \n quit \n help")
        case "sell":
            item_name = decision[1].strip() if len(decision) > 1 else input("What do you want to sell? ").strip()
            try:
                price = float(input("How much do you want to sell it for? "))
            except ValueError:
                print("That's not a valid price!")
            else:
                sell_item(state, item_name, price, len(decision) > 2 and int(decision[2]) or 1)
        case _:
            print(f'"{decision[0]}" is not a recognized command. Type "help" for a list of commands.')

    game_loop(state)  # loop back to the start

def buy_item(state, item_name, cost, amount=1):
    update_income(state)
    item_name = item_name.strip().title()
    if state["money"] >= cost:
        state["money"] -= cost
        state["items"][item_name] = state["items"].get(item_name, 0) + amount
        print(f"Bought {amount} {item_name}(s). You have {state['items'][item_name]} of them.")
    else:
        print(f"Not enough money to buy {item_name}. You need {cost}, but you have {state['money']}.")

def reset_game(state):
    """Reset the game state to default values."""
    state.clear()
    state.update(DEFAULT_STATE)
    state["last_updated"] = time.time()
    print("Game has been reset.")

def sell_item(state, item_name, price, amount=1):
    update_income(state)
    item_name = item_name.strip().title()
    if item_name in state["items"] and state["items"][item_name] > 0:
        state["money"] += price * amount
        state["items"][item_name] -= amount
        print(f"Sold {amount} {item_name}(s). You have {state['items'][item_name]} left.")
    else:
        print(f"You don't have any {item_name} to sell.")

def update_income(state):
    """Add one unit of money for each elapsed second."""
    now = time.time()
    elapsed = int(now - state["last_updated"])
    if elapsed > 0:
        state["money"] += elapsed*state["multiplier"]
        state["last_updated"] += elapsed


def view(state):
    """Display the current money balance and items."""
    print(f"Your money: {state['money']}")
    print("Items:")
    for item, count in state["items"].items():
        print(f"  {item}: {count}")


def add_money(state):
    try:
        amount = input("How much money do you want to add? ")
        update_income(state)
        number = float(amount)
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
