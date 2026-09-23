from datetime import datetime, date
from decimal import Decimal

from django.test import TestCase

from shop.models import Product, Purchase


class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(name="book", price=740)
        Product.objects.create(name="pencil", price=50)

    def test_correctness_types(self):
        book = Product.objects.get(name="book")
        pencil = Product.objects.get(name="pencil")

        self.assertIsInstance(book.name, str)
        self.assertIsInstance(book.price, int)
        self.assertIsInstance(pencil.name, str)
        self.assertIsInstance(pencil.price, int)

    def test_correctness_data(self):
        self.assertEqual(Product.objects.get(name="book").price, 740)
        self.assertEqual(Product.objects.get(name="pencil").price, 50)

    def test_string_representation(self):
        product = Product.objects.get(name="book")

        self.assertEqual(str(product), "book")


class PurchaseTestCase(TestCase):
    def setUp(self):
        self.product_book = Product.objects.create(
            name="book",
            price=740
        )
        self.datetime = datetime.now()

        Purchase.objects.create(
            product=self.product_book,
            person="Ivanov",
            address="Svetlaya St."
        )

    def test_correctness_types(self):
        purchase = Purchase.objects.get(product=self.product_book)

        self.assertIsInstance(purchase.person, str)
        self.assertIsInstance(purchase.address, str)
        self.assertIsInstance(purchase.date, datetime)

    def test_correctness_data(self):
        purchase = Purchase.objects.get(product=self.product_book)

        self.assertEqual(purchase.person, "Ivanov")
        self.assertEqual(purchase.address, "Svetlaya St.")
        self.assertEqual(
            purchase.date.replace(microsecond=0),
            self.datetime.replace(microsecond=0)
        )

    def test_purchase_without_birth_date_has_full_price(self):
        purchase = Purchase(
            product=self.product_book,
            person="Ivanov",
            address="Svetlaya St."
        )

        self.assertEqual(
            purchase.calculate_price(),
            Decimal("740")
        )


class BirthdayDiscountTestCase(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="notebook",
            price=1000
        )

    def test_birthday_discount(self):
        today = date.today()

        purchase = Purchase(
            product=self.product,
            person="Ivanov",
            address="Svetlaya St.",
            birth_date=date(1999, today.month, today.day)
        )

        self.assertEqual(
            purchase.calculate_price(),
            Decimal("900.00")
        )

    def test_no_birthday_discount(self):
        today = date.today()
        birth_month = 1 if today.month != 1 else 2

        purchase = Purchase(
            product=self.product,
            person="Petrov",
            address="Svetlaya St.",
            birth_date=date(1999, birth_month, today.day)
        )

        self.assertEqual(
            purchase.calculate_price(),
            Decimal("1000")
        )

    def test_discount_is_exactly_ten_percent(self):
        today = date.today()

        purchase = Purchase(
            product=self.product,
            person="Sidorov",
            address="Svetlaya St.",
            birth_date=date(2000, today.month, today.day)
        )

        original_price = self.product.price
        discounted_price = purchase.calculate_price()

        self.assertEqual(
            discounted_price,
            Decimal(original_price) * Decimal("0.9")
        )