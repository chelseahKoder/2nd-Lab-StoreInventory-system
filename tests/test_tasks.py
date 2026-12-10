import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CALLER = r'''
import json, sys, importlib
sys.path.insert(0, sys.argv[1])
mod = importlib.import_module(sys.argv[2])
args, kwargs = json.loads(sys.argv[4])
result = getattr(mod, sys.argv[3])(*args, **kwargs)
print("@@" + json.dumps({"result": result, "args": args}))
'''


def run(script, *lines):
    """Run a student program, type the lines, return its non-empty output lines."""
    p = subprocess.run(
        [sys.executable, os.path.join(ROOT, script)],
        input="\n".join(str(x) for x in lines) + "\n",
        capture_output=True, text=True, timeout=5, cwd=ROOT,
    )
    return [line.strip() for line in p.stdout.splitlines() if line.strip()]


def call(script, func, *args, **kwargs):
    """Import a student file in a fresh process, call one function, return (result, args_after_call)."""
    module = script[:-3]
    p = subprocess.run(
        [sys.executable, "-c", CALLER, ROOT, module, func, json.dumps([list(args), kwargs])],
        input="", capture_output=True, text=True, timeout=5, cwd=ROOT,
    )
    lines = [l for l in p.stdout.splitlines() if l.startswith("@@")]
    if not lines:
        raise AssertionError(f"{script}: could not call {func}(): {(p.stderr or 'no output').strip()[-300:]}")
    data = json.loads(lines[-1][2:])
    return data["result"], data["args"]


def same(a, b):
    num = (int, float)
    if isinstance(b, num) and not isinstance(b, bool):
        return isinstance(a, num) and not isinstance(a, bool) and abs(a - b) < 1e-9
    if isinstance(b, dict):
        return isinstance(a, dict) and a.keys() == b.keys() and all(same(a[k], b[k]) for k in b)
    if isinstance(b, (list, tuple)):
        return isinstance(a, (list, tuple)) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


class Base(unittest.TestCase):
    script = ""

    def chk(self, func, args, expected, **kwargs):
        got, after = call(self.script, func, *args, **kwargs)
        self.assertTrue(same(got, expected), f"{func}{tuple(args)} gave {got!r}, expected {expected!r}")
        self.assertEqual(after, list(args), f"{func}() changed the list or dict that was passed in")


def item(sku, name, qty, price, category):
    return {"sku": sku, "name": name, "qty": qty, "price": price, "category": category}


ITEMS = [
    item("BK-001", "Python Book", 12, 450.0, "Books"),
    item("BK-002", "Atlas", 3, 300.0, "Books"),
    item("EL-001", "USB Hub", 0, 650.0, "Electronics"),
    item("EL-002", "Mouse", 5, 199.5, "Electronics"),
    item("ST-001", "Notebook", 40, 35.0, "Stationery"),
    item("ST-002", "Pen", 5, 12.75, "Stationery"),
]


class Task1BugHunt(Base):
    script = "task1_bughunt.py"

    def summary(self, items, expected): self.chk("inventory_summary", [items], expected)

    def test_empty(self): self.summary([], [0, 0, 0])
    def test_single_item(self): self.summary([item("A", "A", 4, 250.0, "x")], [4, 1000.0, 0])
    def test_several_items(self):
        self.summary([item("A", "Mouse", 10, 450.0, "x"), item("B", "Cable", 25, 99.5, "x"), item("C", "Hub", 0, 1200.0, "x")],
                     [35, 6987.5, 1])
    def test_all_out_of_stock(self): self.summary([item("A", "A", 0, 10.0, "x"), item("B", "B", 0, 20.0, "x")], [0, 0, 2])
    def test_decimal_rounding(self): self.summary([item("A", "A", 3, 19.99, "x"), item("B", "B", 7, 5.55, "x")], [10, 98.82, 0])
    def test_only_first_has_stock(self):
        self.summary([item("A", "A", 5, 100.0, "x"), item("B", "B", 0, 50.0, "x"), item("C", "C", 0, 10.0, "x")], [5, 500.0, 2])


class Task2Functions(Base):
    script = "task2_functions.py"

    def test_format_price(self):
        for amount, text in [(1250.5, "P1,250.50"), (0, "P0.00"), (999999.999, "P1,000,000.00"), (45, "P45.00")]:
            with self.subTest(amount=amount):
                self.chk("format_price", [amount], text)

    def test_unit_price(self):
        for args, kw, price in [((100, 5), {}, 100.0), ((100, 9), {}, 100.0), ((100, 10), {}, 90.0), ((100, 49), {}, 90.0),
                                ((100, 50), {}, 80.0), ((100, 5), {"member": True}, 95.0), ((100, 10), {"member": True}, 85.5),
                                ((59.99, 12), {"member": True}, 51.29), ((250, 60), {"member": True}, 190.0)]:
            with self.subTest(args=args, kw=kw):
                self.chk("unit_price", list(args), price, **kw)

    def test_shipping_fee(self):
        for args, kw, fee in [((0.5,), {}, 80), ((1,), {}, 80), ((1.2,), {}, 105), ((3,), {}, 130), ((12,), {}, 300),
                              ((3,), {"express": True}, 260), ((12,), {"express": True}, 600)]:
            with self.subTest(args=args, kw=kw):
                self.chk("shipping_fee", list(args), fee, **kw)

    def test_make_sku(self):
        self.chk("make_sku", ["wireless mouse", "Computer Accessories", 7], "COM-WM-007")
        self.chk("make_sku", ["  usb c  cable ", "cables", 42], "CAB-UCC-042")
        self.chk("make_sku", ["Notebook", "Stationery", 123], "STA-N-123")


class Task3Lists(Base):
    script = "task3_lists.py"

    def test_low_stock(self):
        self.chk("low_stock", [ITEMS], ["USB Hub", "Atlas", "Mouse", "Pen"])
        self.chk("low_stock", [ITEMS], ["USB Hub"], threshold=0)
        self.chk("low_stock", [ITEMS], ["USB Hub", "Atlas", "Mouse", "Pen", "Python Book", "Notebook"], threshold=100)

    def test_by_category(self):
        self.chk("by_category", [ITEMS], {"Books": ["Atlas", "Python Book"], "Electronics": ["Mouse", "USB Hub"],
                                          "Stationery": ["Notebook", "Pen"]})

    def test_most_valuable(self):
        self.chk("most_valuable", [ITEMS], [["Python Book", 5400.0], ["Notebook", 1400.0], ["Mouse", 997.5]])
        self.chk("most_valuable", [ITEMS], [["Python Book", 5400.0], ["Notebook", 1400.0], ["Mouse", 997.5],
                                            ["Atlas", 900.0], ["Pen", 63.75]], n=5)
        self.chk("most_valuable", [ITEMS[:2]], [["Python Book", 5400.0], ["Atlas", 900.0]], n=10)

    def test_restock_plan(self):
        self.chk("restock_plan", [ITEMS], {"Python Book": 8, "Atlas": 17, "USB Hub": 20, "Mouse": 15, "Pen": 15})
        self.chk("restock_plan", [ITEMS], {"USB Hub": 5, "Atlas": 2}, target=5)

    def test_category_totals(self):
        self.chk("category_totals", [ITEMS], {"Books": 6300.0, "Electronics": 997.5, "Stationery": 1463.75})


class Task4Loops(unittest.TestCase):
    def go(self, commands, expected):
        self.assertEqual(run("task4_loops.py", *commands), expected)

    def test_add_items(self):
        self.go(["ADD ec-002 5 199.5 wireless mouse", "ADD BK-001 12 450 python book", "QUIT"],
                ["Added: Wireless Mouse (EC-002) x5 at P199.50", "Added: Python Book (BK-001) x12 at P450.00", "Bye"])

    def test_add_validation(self):
        self.go(["ADD A1 x 10 thing", "ADD A1 -3 10 thing", "ADD A1 2.5 10 thing", "ADD A1 3 abc thing", "ADD A1 3 0 thing",
                 "ADD A1 3", "QUIT"],
                ["Invalid quantity", "Invalid quantity", "Invalid quantity", "Invalid price", "Invalid price",
                 "Missing details", "Bye"])

    def test_duplicate_sku(self):
        self.go(["ADD ec-002 5 199.5 mouse", "add EC-002 9 10 other thing", "QUIT"],
                ["Added: Mouse (EC-002) x5 at P199.50", "SKU exists: EC-002", "Bye"])

    def test_sell(self):
        self.go(["ADD A1 10 25 pen", "SELL a1 4", "SELL A1 7", "SELL A1 6", "SELL A1 1", "QUIT"],
                ["Added: Pen (A1) x10 at P25.00", "Sold: 4 x Pen. Left: 6", "Not enough stock: only 6 left",
                 "Sold: 6 x Pen. Left: 0", "Not enough stock: only 0 left", "Bye"])

    def test_sell_and_restock_errors(self):
        self.go(["ADD A1 10 25 pen", "SELL ZZ9 1", "SELL A1 0", "SELL A1 two", "RESTOCK A1 -5", "RESTOCK ZZ9 5", "SELL A1", "QUIT"],
                ["Added: Pen (A1) x10 at P25.00", "Unknown SKU: ZZ9", "Invalid quantity", "Invalid quantity",
                 "Invalid quantity", "Unknown SKU: ZZ9", "Missing details", "Bye"])

    def test_restock(self):
        self.go(["ADD A1 2 25 pen", "RESTOCK a1 10", "SELL A1 12", "QUIT"],
                ["Added: Pen (A1) x2 at P25.00", "Restocked: Pen now 12", "Sold: 12 x Pen. Left: 0", "Bye"])

    def test_report_sorted_with_total(self):
        self.go(["REPORT", "ADD EC-002 5 199.5 mouse", "ADD BK-001 3 450 python book", "REPORT", "QUIT"],
                ["No items", "Added: Mouse (EC-002) x5 at P199.50", "Added: Python Book (BK-001) x3 at P450.00",
                 "BK-001 | Python Book | 3 | P450.00", "EC-002 | Mouse | 5 | P199.50", "Total value: P2,347.50", "Bye"])

    def test_blank_unknown_and_quit(self):
        self.go(["", "hello", "REPORT", "QUIT", "REPORT"], ["Unknown command: HELLO", "No items", "Bye"])


class Task5Program(unittest.TestCase):
    def go(self, lines, expected):
        self.assertEqual(run("task5_program.py", *lines), expected)

    def test_all_orders_accepted(self):
        self.go([3, "BK-001,Python Book,12,450.00", "EL-002,Mouse,5,199.50", "ST-001,Notebook,40,35.00",
                 3, "BK-001,2", "EL-002,5", "ST-001,10"], [
            "OK BK-001 Python Book x2 = P900.00", "OK EL-002 Mouse x5 = P997.50", "OK ST-001 Notebook x10 = P315.00",
            "---", "Accepted: 3 Rejected: 0", "Revenue: P2,212.50", "Remaining stock:",
            "BK-001 Python Book: 10", "EL-002 Mouse: 0", "ST-001 Notebook: 30"])

    def test_stock_runs_out_and_unknown_sku(self):
        self.go([1, "EL-002,Mouse,5,199.50", 4, "EL-002,3", "EL-002,3", "XX-999,1", "el-002,2"], [
            "OK EL-002 Mouse x3 = P598.50", "REJECTED EL-002: only 2 left", "REJECTED XX-999: unknown SKU",
            "OK EL-002 Mouse x2 = P399.00", "---", "Accepted: 2 Rejected: 2", "Revenue: P997.50",
            "Remaining stock:", "EL-002 Mouse: 0"])

    def test_bulk_discount_tiers(self):
        self.go([1, "ST-002,Pen,200,12.50", 3, "ST-002,50", "ST-002,9", "ST-002,10"], [
            "OK ST-002 Pen x50 = P500.00", "OK ST-002 Pen x9 = P112.50", "OK ST-002 Pen x10 = P112.50",
            "---", "Accepted: 3 Rejected: 0", "Revenue: P725.00", "Remaining stock:", "ST-002 Pen: 131"])

    def test_everything_rejected(self):
        self.go([2, "EL-001,USB Hub,0,650.00", "BK-002,Atlas,3,300.00", 2, "EL-001,1", "BK-002,4"], [
            "REJECTED EL-001: only 0 left", "REJECTED BK-002: only 3 left", "---", "Accepted: 0 Rejected: 2",
            "Revenue: P0.00", "Remaining stock:", "BK-002 Atlas: 3", "EL-001 USB Hub: 0"])


if __name__ == "__main__":
    unittest.main()
