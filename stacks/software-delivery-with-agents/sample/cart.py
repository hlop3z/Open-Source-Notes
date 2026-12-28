"""A shopping cart. All prices are whole cents."""


class Cart:
    def __init__(self) -> None:
        self.items: dict[str, tuple[int, int]] = {}

    def add(self, name: str, price: int, quantity: int = 1) -> None:
        """Add an item. Adding it again raises its quantity."""
        if price < 0 or quantity < 1:
            raise ValueError("price must be 0 or more and quantity 1 or more")
        old = self.items.get(name, (price, 0))
        self.items[name] = (price, old[1] + quantity)

    def remove(self, name: str) -> None:
        """Remove an item. Raises KeyError if it isn't in the cart."""
        del self.items[name]

    def subtotal(self) -> int:
        return sum(price * quantity for price, quantity in self.items.values())


def shipping(subtotal: int) -> int:
    """Free from 50.00, otherwise 4.95. An empty cart costs nothing."""
    if subtotal == 0 or subtotal >= 5000:
        return 0
    return 495


def total(cart: Cart) -> int:
    subtotal = cart.subtotal()
    return subtotal + shipping(subtotal)
