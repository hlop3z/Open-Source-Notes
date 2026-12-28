import unittest

from cart import Cart, shipping, total


class CartTests(unittest.TestCase):
    def test_adding_twice_raises_the_quantity(self):
        cart = Cart()
        cart.add("tea", 300)
        cart.add("tea", 300, 2)
        self.assertEqual(cart.subtotal(), 900)

    def test_refuses_bad_values(self):
        for price, quantity in ((-1, 1), (100, 0)):
            with self.assertRaises(ValueError):
                Cart().add("tea", price, quantity)

    def test_removing_an_unknown_item_fails(self):
        with self.assertRaises(KeyError):
            Cart().remove("tea")

    def test_shipping_is_free_from_fifty(self):
        self.assertEqual([shipping(s) for s in (0, 4999, 5000)], [0, 495, 0])

    def test_total_includes_shipping(self):
        cart = Cart()
        cart.add("tea", 1000)
        self.assertEqual(total(cart), 1495)
