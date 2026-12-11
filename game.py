import json
import os
import time

SAVE_FILE = "save.json"

# Default values for a brand new game. Add new variables here.
DEFAULT_STATE = {
    "money": 0,
    "multiplier": 1,
    "items": {},
    "current_location": "Town",
    }

def load_game():
    """Load saved data, or start fresh if there's no save file."""
    state = DEFAULT_STATE.copy()
    state["items"] = {}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                state.update(json.load(f))  # keeps new defaults if save is older
        except (json.JSONDecodeError, OSError):
            print("Save file was corrupted, starting fresh.")
    loaded_items = {}
    for name, saved_item in state["items"].items():
        if isinstance(saved_item, dict):
            amount = saved_item.get("amount", 0)
            attributes = saved_item.get("attributes", {})
        else:
            amount = saved_item
            attributes = {}
        loaded_items[name] = Item(name, amount, attributes)
    state["items"] = loaded_items
    state.setdefault("last_updated", time.time())
    update_income(state)
    return state

class Item:
    def __init__(self, name, amount=0, attributes=None):
        self.name = name
        self.amount = amount
        self.attributes = attributes or {}

    def get_attribute(self, key):
        return self.attributes.get(key)

    def set_attribute(self, key, value):
        self.attributes[key] = value


class Location:
    def __init__(self, name, connections):
        self.name = name
        self.connections = connections


# Define locations here; connections control travel and map paths.
LOCATIONS = {
    "Town": Location("Town", ["Forest", "Market"]),
    "Market": Location("Market", ["Town", "Mine"]),
    "Forest": Location("Forest", ["Town", "Mine"]),
    "Mine": Location("Mine", ["Forest", "Market"]),
    "Cave": Location("Cave", ["Mine"]),
    "Castle": Location("Castle", ["Forest"]),
    "Lake": Location("Lake", ["Forest"]),
    "Mountain": Location("Mountain", ["Cave"]),
}




def save_game(state):
    """Write the game state to disk."""
    update_income(state)
    saved_state = state.copy()
    saved_state["items"] = {
        name: {
            "amount": item.amount,
            "attributes": item.attributes,
        }
        for name, item in state["items"].items()
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(saved_state, f, indent=2)


def game_loop(state):
    while True:
        decision = input("enter command: ").lower()
        decision = decision.split()
        update_income(state)
        if not decision:
            continue
        match decision[0]:
            case "add":
                add_money(state)
            case "view":
                item_name = " ".join(decision[1:]) if len(decision) > 1 else None
                view(state, item_name)
            case "map":
                show_map(state)
            case "travel":
                if len(decision) < 2:
                    print("Usage: travel <location>")
                else:
                    travel(state, " ".join(decision[1:]))
            case "buy":
                amount = _parse_amount(decision)
                if amount is None:
                    continue
                item_name = decision[1].strip() if len(decision) > 1 else input("What do you want to buy? ").strip()
                try:
                    cost = float(input("How much does it cost? "))
                except ValueError:
                    print("That's not a valid cost!")
                else:
                    buy_item(state, item_name, cost, amount)
            case "reset":
                reset_game(state)
            case "quit":
                print("Exiting...")
                return
            case "help":
                print(" add \n view \n map \n travel <location> \n buy \n sell \n reset \n quit \n help")
            case "sell":
                amount = _parse_amount(decision)
                if amount is None:
                    continue
                item_name = decision[1].strip() if len(decision) > 1 else input("What do you want to sell? ").strip()
                try:
                    price = float(input("How much do you want to sell it for? "))
                except ValueError:
                    print("That's not a valid price!")
                else:
                    sell_item(state, item_name, price, amount)
            case _:
                print(f'"{decision[0]}" is not a recognized command. Type "help" for a list of commands.')

    

def _parse_amount(decision):
    if len(decision) <= 2:
        return 1
    try:
        amount = int(decision[2])
    except ValueError:
        print("That's not a valid amount. Please enter a positive whole number.")
        return None
    if amount <= 0:
        print("That's not a valid amount. Please enter a positive whole number.")
        return None
    return amount


def buy_item(state, item_name, cost, amount=1):
    update_income(state)
    item_name = item_name.strip().title()
    total_cost = cost * amount
    if state["money"] >= total_cost:
        state["money"] -= total_cost
        if item_name in state["items"]:
            state["items"][item_name].amount += amount
        else:
            state["items"][item_name] = Item(item_name, amount)
        print(f"Bought {amount} {item_name}(s). You have {state['items'][item_name].amount} of them.")
    else:
        print(f"Not enough money to buy {amount} {item_name}(s). You need {total_cost}, but you have {state['money']}.")

def reset_game(state):
    """Reset the game state to default values."""
    state.clear()
    state.update(DEFAULT_STATE)
    state["items"] = {}
    state["last_updated"] = time.time()
    print("Game has been reset.")


def show_map(state):
    """List each location followed by its connected locations."""
    print("WORLD MAP")
    for name, location in LOCATIONS.items():
        marker = ">" if name == state["current_location"] else " "
        print(f"{marker} {name}")
        if not location.connections:
            print("    (no connections)")
        for connected_name in location.connections:
            if connected_name not in LOCATIONS:
                raise ValueError(
                    f"{name} connects to unknown location {connected_name}."
                )
            print(f"    - {connected_name}")


def travel(state, location_name):
    """Move to a directly connected location."""
    current_name = state["current_location"]
    current = LOCATIONS[current_name]
    target_name = next(
        (name for name in LOCATIONS if name.casefold() == location_name.casefold()),
        None,
    )
    # A destination must exist and be an immediate neighbor of the current location.
    if target_name is None:
        print(f"There is no location named {location_name}.")
    elif target_name not in current.connections:
        print(f"You can't travel directly from {current_name} to {target_name}.")
    else:
        state["current_location"] = target_name
        print(f"You traveled from {current_name} to {target_name}.")


def sell_item(state, item_name, price, amount=1):
    update_income(state)
    item_name = item_name.strip().title()
    stack = state["items"].get(item_name)
    count = stack.amount if stack else 0
    if count >= amount:
        state["money"] += price * amount
        stack.amount -= amount
        if stack.amount == 0:
            del state["items"][item_name]
            remaining = 0
        else:
            remaining = stack.amount
        print(f"Sold {amount} {item_name}(s). You have {remaining} left.")
    else:
        print(f"You only have {count} {item_name}(s), so you can't sell {amount}.")

def update_income(state):
    """Add one unit of money for each elapsed second."""
    now = time.time()
    elapsed = int(now - state["last_updated"])
    if elapsed > 0:
        state["money"] += elapsed*state["multiplier"]
        state["last_updated"] += elapsed


def view(state, item_name=None):
    """Display the current balance and items, or one item's attributes."""
    if item_name is not None:
        item = state["items"].get(item_name.strip().title())
        if item is None:
            print(f"You don't have an item named {item_name.strip().title()}.")
            return
        print(f"Attributes for {item.name}:")
        if item.attributes:
            for name, value in item.attributes.items():
                print(f"  {name}: {value}")
        else:
            print("  No attributes set.")
        return

    print(f"Your money: {state['money']}")
    print("Items:")
    for name, item in state["items"].items():
        print(f"  {name}: {item.amount}")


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
