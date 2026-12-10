# Task 4: The stock console (25 points)
#
# Write a program that keeps asking for commands (one per line, using input()) until the command is QUIT.
# It keeps a small stock list. The command word and SKU can be typed in any capitalisation, with extra
# spaces. SKUs are always stored and printed in capitals ("ec-002" becomes "EC-002").
#
# Money is shown like P1,250.50 (a P, thousands commas, 2 decimals).
#
#   ADD <sku> <qty> <price> <item name>
#       The name can have several words; store and print it in Title Case.
#       Check in this order:
#         fewer than 5 parts             -> Missing details
#         qty is not a whole number, or below 0   -> Invalid quantity     (so "x", "2.5" and "-3" are invalid)
#         price is not a number, or 0 or below    -> Invalid price
#         the SKU is already in stock             -> SKU exists: EC-002
#         otherwise add it                        -> Added: Wireless Mouse (EC-002) x5 at P199.50
#
#   SELL <sku> <qty>
#       Check in this order:
#         fewer than 3 parts                       -> Missing details
#         qty is not a whole number, or 0 or below -> Invalid quantity
#         SKU not in stock                         -> Unknown SKU: ZZ9
#         qty is more than what is in stock        -> Not enough stock: only 6 left
#         otherwise reduce the stock               -> Sold: 4 x Pen. Left: 6
#
#   RESTOCK <sku> <qty>
#       Same checks as SELL, except there is no "not enough stock" case. On success:
#                                                   Restocked: Pen now 12
#
#   REPORT
#       No items yet -> print   No items
#       Otherwise one line per item, sorted by SKU:
#           BK-001 | Python Book | 3 | P450.00
#       then a last line with the stock value of everything (price x qty, added up):
#           Total value: P2,347.50
#
#   QUIT
#       Print   Bye   and stop. Nothing after QUIT is read.
#
# Other rules:
#   - A blank line is ignored (print nothing).
#   - Any other command word: print   Unknown command: HELLO     (the word in capitals)
#
# RULE: never put text inside input(). The tests type the commands for you and compare your printed lines.

# TODO: write your program below

stock = {}

while True:
    try:
        line = input()
    except EOFError:
        break

    line = line.strip()
    if not line:
        continue

    parts = line.split()
    cmd = parts[0].upper()

    if cmd == "QUIT":
        print("Bye")
        break

    elif cmd == "ADD":
        if len(parts) < 5:
            print("Missing details")
            continue

        sku = parts[1].upper()
        qty_str = parts[2]
        price_str = parts[3]
        name = " ".join(parts[4:]).title()

        try:
            qty = int(qty_str)
            if qty <= 0:
                print("Invalid quantity")
                continue
        except ValueError:
            print("Invalid quantity")
            continue

        try:
            price = float(price_str)
            if price <= 0:
                print("Invalid price")
                continue
        except ValueError:
            print("Invalid price")
            continue

        if sku in stock:
            print(f"SKU exists: {sku}")
            continue

        stock[sku] = {"name": name, "qty": qty, "price": price}
        print(f"Added: {name} ({sku}) x{qty} at P{price:,.2f}")

    elif cmd == "SELL":
        if len(parts) < 3:
            print("Missing details")
            continue

        sku = parts[1].upper()
        qty_str = parts[2]

        try:
            qty = int(qty_str)
            if qty <= 0:
                print("Invalid quantity")
                continue
        except ValueError:
            print("Invalid quantity")
            continue

        if sku not in stock:
            print(f"Unknown SKU: {sku}")
            continue

        if qty > stock[sku]["qty"]:
            print(f"Not enough stock: only {stock[sku]['qty']} left")
            continue

        stock[sku]["qty"] -= qty
        print(f"Sold: {qty} x {stock[sku]['name']}. Left: {stock[sku]['qty']}")

    elif cmd == "RESTOCK":
        if len(parts) < 3:
            print("Missing details")
            continue

        sku = parts[1].upper()
        qty_str = parts[2]

        try:
            qty = int(qty_str)
            if qty <= 0:
                print("Invalid quantity")
                continue
        except ValueError:
            print("Invalid quantity")
            continue

        if sku not in stock:
            print(f"Unknown SKU: {sku}")
            continue

        stock[sku]["qty"] += qty
        print(f"Restocked: {stock[sku]['name']} now {stock[sku]['qty']}")

    elif cmd == "REPORT":
        if not stock:
            print("No items")
            continue

        total_value = 0.0
        for sku in sorted(stock.keys()):
            item = stock[sku]
            print(f"{sku} | {item['name']} | {item['qty']} | P{item['price']:,.2f}")
            total_value += item["price"] * item["qty"]

        print(f"Total value: P{total_value:,.2f}")

    else:
        print(f"Unknown command: {cmd}")