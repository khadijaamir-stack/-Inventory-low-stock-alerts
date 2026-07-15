"""
Inventory & Low-Stock Alert System
------------------------------------
A simple command-line inventory management tool that tracks product
stock levels and automatically warns you when an item's quantity falls
below a configurable minimum threshold.

Features:
- Add new products with name, quantity, and low-stock threshold
- Update stock levels (restock or sell/remove items)
- Automatic low-stock alert check after every update
- View a full inventory report with status indicators
- Persist inventory data to a JSON file so it's saved between runs
"""

import json
import os
from datetime import datetime

INVENTORY_FILE = "inventory_data.json"


class InventoryManager:
    def __init__(self, filename=INVENTORY_FILE):
        self.filename = filename
        self.inventory = self.load_inventory()

    def load_inventory(self):
        """Load inventory data from a JSON file if it exists."""
        if os.path.exists(self.filename):
            with open(self.filename, "r") as f:
                return json.load(f)
        return {}

    def save_inventory(self):
        """Save current inventory data to a JSON file."""
        with open(self.filename, "w") as f:
            json.dump(self.inventory, f, indent=4)

    def add_item(self, name, quantity, threshold):
        """Add a new item to the inventory."""
        name = name.strip().lower()
        if name in self.inventory:
            print(f"'{name}' already exists. Use update_stock() instead.")
            return

        self.inventory[name] = {
            "quantity": quantity,
            "threshold": threshold
        }
        self.save_inventory()
        print(f"Added '{name}' with {quantity} units (low-stock alert at {threshold}).")
        self.check_low_stock(name)

    def update_stock(self, name, change):
        """
        Update stock for an existing item.
        Use a positive number to restock, negative to remove/sell stock.
        """
        name = name.strip().lower()
        if name not in self.inventory:
            print(f"'{name}' not found in inventory.")
            return

        self.inventory[name]["quantity"] += change
        if self.inventory[name]["quantity"] < 0:
            self.inventory[name]["quantity"] = 0

        self.save_inventory()
        action = "Restocked" if change > 0 else "Removed"
        print(f"{action} {abs(change)} units of '{name}'. "
              f"New quantity: {self.inventory[name]['quantity']}")
        self.check_low_stock(name)

    def remove_item(self, name):
        """Remove an item entirely from the inventory."""
        name = name.strip().lower()
        if name in self.inventory:
            del self.inventory[name]
            self.save_inventory()
            print(f"Removed '{name}' from inventory.")
        else:
            print(f"'{name}' not found in inventory.")

    def check_low_stock(self, name=None):
        """
        Check for low-stock items.
        If a specific item name is given, only check that one.
        Otherwise, check the entire inventory.
        """
        items_to_check = [name] if name else list(self.inventory.keys())
        alerts = []

        for item in items_to_check:
            data = self.inventory.get(item)
            if data and data["quantity"] <= data["threshold"]:
                alerts.append((item, data["quantity"], data["threshold"]))

        if alerts:
            print("\n*** LOW STOCK ALERT ***")
            for item, qty, threshold in alerts:
                print(f"   -> '{item}': {qty} left (threshold: {threshold})")
            print()

        return alerts

    def check_all_low_stock(self):
        """Run a low-stock check across the entire inventory."""
        return self.check_low_stock(name=None)

    def display_inventory(self):
        """Print a formatted view of the entire inventory."""
        if not self.inventory:
            print("Inventory is empty.")
            return

        print("\n" + "=" * 55)
        print(f"{'ITEM':<20}{'QUANTITY':<12}{'THRESHOLD':<12}{'STATUS'}")
        print("=" * 55)

        for name, data in self.inventory.items():
            status = "LOW STOCK" if data["quantity"] <= data["threshold"] else "OK"
            print(f"{name:<20}{data['quantity']:<12}{data['threshold']:<12}{status}")

        print("=" * 55)
        print(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")


def main():
    """Simple interactive command-line menu for using the system."""
    manager = InventoryManager()

    menu = """
    ---- Inventory & Low-Stock Alert System ----
    1. Add new item
    2. Update stock (restock/sell)
    3. Remove item
    4. View full inventory
    5. Run low-stock check
    6. Exit
    """

    while True:
        print(menu)
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            name = input("Item name: ")
            quantity = int(input("Starting quantity: "))
            threshold = int(input("Low-stock threshold: "))
            manager.add_item(name, quantity, threshold)

        elif choice == "2":
            name = input("Item name: ")
            change = int(input("Quantity change (+restock / -sell): "))
            manager.update_stock(name, change)

        elif choice == "3":
            name = input("Item name to remove: ")
            manager.remove_item(name)

        elif choice == "4":
            manager.display_inventory()

        elif choice == "5":
            alerts = manager.check_all_low_stock()
            if not alerts:
                print("All items are sufficiently stocked.")

        elif choice == "6":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please select 1-6.")


if __name__ == "__main__":
    main()