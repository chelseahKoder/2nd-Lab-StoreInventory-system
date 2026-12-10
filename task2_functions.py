# Task 2: Functions (15 points)
#
# Write the four functions below. Keep the names and the parameters exactly as shown.
# Each function must RETURN its answer (do not print it). Do not call input() in this file.
# If you want to try your functions, put the test code under:   if __name__ == "__main__":
#
# 1. format_price(amount)
#      Money with a P, thousands commas and 2 decimals: format_price(1250.5) returns "P1,250.50"
#
# 2. unit_price(base, qty, member=False)
#      The price of ONE item after discounts, rounded to 2 decimals.
#        qty 50 or more -> 20% off     qty 10 to 49 -> 10% off     qty below 10 -> no discount
#      If member is True, take a further 5% off the already discounted price.
#      Example: unit_price(100, 10, member=True) returns 85.5
#
# 3. shipping_fee(weight_kg, express=False)
#      The first kilogram costs 80. Every extra kilogram, or part of one, costs 25 more.
#      (3 kg = 80 + 2 x 25. 1.2 kg = 80 + 1 x 25.) The fee never goes above 300.
#      If express is True, double the fee AFTER the 300 limit. Weight is never below 0.1.
#
# 4. make_sku(name, category, number)
#      make_sku("wireless mouse", "Computer Accessories", 7) returns "COM-WM-007"
#      That is: first 3 letters of the category in capitals, a dash, the first letter of every word of
#      the name in capitals, a dash, and the number padded with zeros to 3 digits.
#      The inputs can have extra spaces: "  usb c  cable " has three words.


def format_price(amount):
    # TODO
    pass


def unit_price(base, qty, member=False):
    # TODO
    pass


def shipping_fee(weight_kg, express=False):
    # TODO
    pass


def make_sku(name, category, number):
    # TODO
    pass
