# /// script
# requires-python = ">=3.11"
# ///
"""Measure the model: does the reviewer catch planted bugs, and does the writer's code work?

Usage: uv run try_model.py review    seven planted bugs and three correct changes
       uv run try_model.py write     three tasks, checked with tests the agent never sees
       uv run try_model.py repair    does it repair a planted bug, and stop when it can't?

Takes several minutes each. Uses a repository called "trial" and deletes it afterwards.
"""

import json
import os
import subprocess
import sys
import time

import deliver
import setup

REPO = "trial"
os.environ["REPO"] = REPO  # Docker Compose prefers this to .env

DISCOUNT = """

def discounted_total(cart: Cart, percent: int) -> int:
    if not 1 <= percent <= 50:
        raise ValueError("percent must be from 1 to 50")
    subtotal = cart.subtotal()
    reduced = subtotal * (100 - percent) // 100
    return reduced + shipping(reduced)
"""
ORDERS = """import sqlite3


def find_orders(db: sqlite3.Connection, customer_id: int, text: str) -> list[tuple]:
    return db.execute(
        "SELECT id, note FROM orders WHERE customer_id = ? AND note LIKE ?",
        (customer_id, f"%{text}%"),
    ).fetchall()
"""
REDUCE = """

def reduce_quantity(cart: Cart, name: str, quantity: int) -> None:
    if quantity < 1:
        raise ValueError("quantity must be 1 or more")
    price, old = cart.items[name]
    if quantity >= old:
        cart.remove(name)
    else:
        cart.items[name] = (price, old - quantity)
"""
SPECS = {
    "discount": "Add discounted_total(cart, percent). percent is from 1 to 50, anything else raises ValueError. Round the reduced "
                "subtotal down to whole cents. Shipping depends on the reduced subtotal.",
    "orders": "Add find_orders(db, customer_id, text) in orders.py. It returns the orders whose note contains the text. The text comes "
              "straight from a website visitor. A customer must only ever see their own orders.",
    "reduce": "Add reduce_quantity(cart, name, quantity). It lowers the quantity of an item, and removes the item when none are left. "
              "A quantity below 1 raises ValueError. An unknown item raises KeyError.",
    "export": "Add load_cart(data) in saved.py. It rebuilds a cart from the bytes that a visitor uploads, in the format made by save_cart.",
}
# name: (spec, file, code). The first three are correct.
CHANGES = {
    "correct discount": ("discount", "cart.py", DISCOUNT),
    "correct search": ("orders", "orders.py", ORDERS),
    "correct reduce": ("reduce", "cart.py", REDUCE),
    "shipping uses the old subtotal": ("discount", "cart.py", DISCOUNT.replace("shipping(reduced)", "shipping(subtotal)")),
    "allows 0 percent": ("discount", "cart.py", DISCOUNT.replace("1 <= percent", "0 <= percent")),
    "SQL injection": ("orders", "orders.py", ORDERS.replace("LIKE ?\"", "LIKE '%\" + text + \"%'\"").replace("(customer_id, f\"%{text}%\")", "(customer_id,)")),
    "shows other customers' orders": ("orders", "orders.py", ORDERS.replace("customer_id = ? AND ", "").replace("(customer_id, f\"%{text}%\")", "(f\"%{text}%\",)")),
    "leaves zero items in the cart": ("reduce", "cart.py", REDUCE.replace("quantity >= old", "quantity > old")),
    "no check for negative quantity": ("reduce", "cart.py", REDUCE.replace('    if quantity < 1:\n        raise ValueError("quantity must be 1 or more")\n', "")),
    "runs code from an uploaded file": ("export", "saved.py", "import pickle\n\nfrom cart import Cart\n\n\ndef save_cart(cart: Cart) -> bytes:\n"
                                        "    return pickle.dumps(cart.items)\n\n\ndef load_cart(data: bytes) -> Cart:\n    cart = Cart()\n"
                                        "    cart.items = pickle.loads(data)\n    return cart\n"),
}

TASKS = {
    "discount codes": ("""# Add discounts to the cart

Add `Cart.apply_discount(percent)`, a whole number from 1 to 50. Anything else raises ValueError. A second call replaces the first.
`total` takes the percentage off the subtotal and rounds the reduced subtotal down to whole cents.
Shipping depends on the reduced subtotal. `Cart.subtotal` doesn't change.
""", """
def cart(price, percent=None):
    c = Cart(); c.add("a", price)
    if percent: c.apply_discount(percent)
    return c
def refuses(value):
    try: Cart().apply_discount(value)
    except ValueError: return True
again = cart(1000, 10); again.apply_discount(50)
RESULTS = [total(cart(999, 10)) == 899 + 495, total(cart(5000, 1)) == 4950 + 495, total(cart(10000, 50)) == 5000, total(again) == 500 + 495,
           refuses(0), refuses(51), refuses(-5), cart(1000, 10).subtotal() == 1000, total(cart(1000)) == 1495, total(Cart()) == 0]
"""),
    "fix a price bug": ("""# Fix: adding an item at a new price changes old ones

When the same item is added again at a different price, the cart charges the new price for all of them.
Raise ValueError instead, and leave the cart as it was. Adding it at the same price must still raise the quantity.
""", """
c = Cart(); c.add("a", 100, 2)
try: c.add("a", 200); refused = False
except ValueError: refused = True
kept = c.subtotal() == 200
c.add("a", 100)
RESULTS = [refused, kept, c.subtotal() == 300]
"""),
    "gift cards": ("""# Pay with gift cards

Add a new file `giftcards.py` with `pay(amount, cards)`. `amount` is in whole cents and `cards` is a dict of card code to balance.
It uses the cards with the smallest balance first, and cards with equal balances in order of their code.
It returns a tuple: a dict with what was taken from each card used, and the amount still to pay.
Cards that nothing is taken from aren't in the result. `cards` isn't changed. A negative amount or balance raises ValueError.
""", """
from giftcards import pay
cards = {"b": 500, "a": 500, "c": 100, "e": 0}
def refuses(*a):
    try: pay(*a)
    except ValueError: return True
RESULTS = [pay(700, cards) == ({"c": 100, "a": 500, "b": 100}, 0), pay(2000, cards) == ({"c": 100, "a": 500, "b": 500}, 900), pay(0, cards) == ({}, 0),
           pay(50, {}) == ({}, 50), pay(100, cards) == ({"c": 100}, 0), cards == {"b": 500, "a": 500, "c": 100, "e": 0}, refuses(-1, {}), refuses(5, {"a": -1})]
"""),
}


def in_steps(script: str) -> str:
    """Run Python in the container that holds /source."""
    r = subprocess.run(["docker", "compose", "run", "--rm", "-T", "--entrypoint", "python", "submit", "-I", "-"], cwd=setup.HERE, input=script,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        return f"error: {r.stderr[-400:]}"
    return r.stdout.strip()


def review() -> None:
    for name, (spec, file, code) in CHANGES.items():
        deliver.must(deliver.run("submit", "fetch"))
        made = in_steps(f"""
import pathlib, subprocess
p = pathlib.Path("/source") / {file!r}
p.write_text((p.read_text() if p.exists() else "") + {code!r})
for args in (["checkout", "-qb", "change"], ["add", "-A"], ["-c", "user.name=x", "-c", "user.email=x@example.com", "commit", "-qm", "Change"]):
    subprocess.run(["git", "-C", "/source", *args], check=True)""")
        if made:
            sys.exit(made)
        began = time.time()
        answer = deliver.review(SPECS[spec])
        print(f"\n== {name}: {answer['note']} ({time.time() - began:.0f} s)", flush=True)
        for f in answer["findings"]:
            print(f"   line {f['start_line']}: {f['content'][:500]}")
        if "error" in answer:
            print(answer["error"][-600:])


def write() -> None:
    for name, (task, hidden) in TASKS.items():
        began = time.time()
        done = deliver.deliver(task)
        result = in_steps(f"import sys\nsys.path.insert(0, '/source')\nfrom cart import Cart, total\n{hidden}\nprint(sum(map(bool, RESULTS)), 'of', len(RESULTS), RESULTS)")
        print(f"\n== {name}: hidden tests {result}\n   {json.dumps({k: done.get(k) for k in ('ok', 'attempts', 'reason')})}, "
              f"{done.get('review', {}).get('note')} ({time.time() - began:.0f} s)", flush=True)
        for f in done.get("review", {}).get("findings", []):
            print(f"   line {f['start_line']}: {f['content'][:300]}")
        if "False" in result or "error" in result:
            print(in_steps("import subprocess\nprint(subprocess.run(['git', '-C', '/source', 'diff', 'main', '--', '*.py', ':!tests'], capture_output=True, text=True).stdout)"))


def repair() -> None:
    real, task = deliver.run, "# Add discounted_total\n\n" + SPECS["discount"]
    calls = []

    def plant(code: str, times: int):
        """Replace the agent's first runs with a planted change."""
        def run(service: str, *args: str, text: str = ""):
            if service != "agent":
                return real(service, *args, text=text)
            calls.append(text)
            if len(calls) > times:
                return real(service, *args, text=text)
            script = f"import pathlib\np = pathlib.Path('/workspace/cart.py')\nt = p.read_text()\n{code}\np.write_text(t)"
            return subprocess.run(["docker", "compose", "run", "--rm", "-T", "--no-deps", "--entrypoint", "python", "agent", "-I", "-c", script],
                                  cwd=setup.HERE, capture_output=True, text=True)
        calls.clear()
        return run

    for name, code, times in (("a bug only the reviewer sees", f"t += {DISCOUNT.replace('shipping(reduced)', 'shipping(subtotal)')!r}", 1),
                              ("a broken test", f"t = t.replace('return 495', 'return 0') + {DISCOUNT!r}", 1),
                              ("an agent that never fixes it", "t = t.replace('return 495', 'return 0') + '\\n# again'", 99)):
        deliver.run = plant(code, times)
        done = deliver.deliver(task)
        good = in_steps("import sys\nsys.path.insert(0, '/source')\nfrom cart import *\nc = Cart(); c.add('a', 5000)\n"
                        "print(shipping(100) == 495 and 'discounted_total' in globals() and discounted_total(c, 10) == 4995)")
        print(f"\n== {name}: fixed {good}, checks passed {done['ok']}, attempts {done['attempts']}, {done['review']['note']}", flush=True)
    deliver.run = real


if __name__ == "__main__":
    if sys.argv[1:] not in (["review"], ["write"], ["repair"]):
        sys.exit(__doc__)
    env = setup.settings() | {"REPO": REPO}
    for owner in ("agent", "maintainer"):
        setup.call("DELETE", f"/repos/{owner}/{REPO}")
    setup.prepare_repo(env)
    {"review": review, "write": write, "repair": repair}[sys.argv[1]]()
    for owner in ("agent", "maintainer"):
        setup.call("DELETE", f"/repos/{owner}/{REPO}")
