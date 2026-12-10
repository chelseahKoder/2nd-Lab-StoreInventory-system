# Task 3: Lists and dictionaries (15 points)
#
# An item is a dictionary like this:
#     {"sku": "BK-001", "name": "Python Book", "qty": 12, "price": 450.0, "category": "Books"}
# The stock value of an item is price x qty, rounded to 2 decimals.
#
# Write the five functions below. Keep the names and parameters. RETURN the answer, do not print.
# Do NOT change the list or dictionaries that are passed in (copy first if you need to sort).
# Do not call input() in this file.
#
# 1. low_stock(items, threshold=5)
#      Names of items with qty at or below the threshold, fewest first. If qty is equal, sort the names A to Z.
#
# 2. by_category(items)
#      Dictionary: category -> list of item names (A to Z).
#
# 3. most_valuable(items, n=3)
#      The n items with the highest stock value, as a list of (name, stock value) tuples, highest first.
#      If two values are equal, the name that comes first A to Z goes first. If there are fewer than n items, return them all.
#
# 4. restock_plan(items, target=20)
#      Dictionary: name -> how many units to order to reach the target, only for items with qty BELOW the target.
#
# 5. category_totals(items)
#      Dictionary: category -> total stock value of that category, rounded to 2 decimals.


def low_stock(items, threshold=5):
    filtered = [item for item in items if item ["qty"] <= threshold]
    sorted_items = sorted(filtered, key=lambda x: (x["qty"], x["name"]))
    return [item["name"] for item in sorted_items]
    pass


def by_category(items):
    grouped = {}
    for item in items:
        cat = item["category"]
        if cat not in grouped:
            grouped[cat] = []
        grouped[cat].append(item["name"])

    for cat in grouped:
        grouped[cat].sort()

    return grouped
    pass


def most_valuable(items, n=3):
    valued = [
        (item["name"], round(item["price"] * item["qty"], 2))
        for item in items
    ]
    sorted_valued = sorted(valued, key=lambda x: (-x[1], x[0]))
    return sorted_valued[:n]
    pass


def restock_plan(items, target=20):
    return {
        item["name"]: target - item["qty"]
        for item in items
        if item["qty"] < target
    }
    pass


def category_totals(items):
    totals = {}
    for item in items:
        cat = item["category"]
        value = item["price"] * item["qty"]
        totals[cat] = totals.get(cat, 0) + value

    return {cat: round(total, 2) for cat, total in totals.items()}
    pass
