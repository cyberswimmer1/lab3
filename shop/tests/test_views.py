from datetime import date

from django.test import TestCase, Client
from django.urls import reverse

from shop.models import Product, Purchase


class IndexViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()

        self.product_book = Product.objects.create(
            name="book",
            price=740
        )
        self.product_pencil = Product.objects.create(
            name="pencil",
            price=50
        )

    def test_webpage_accessibility(self):
        response = self.client.get(reverse("index"))

        self.assertEqual(response.status_code, 200)

    def test_correct_template(self):
        response = self.client.get(reverse("index"))

        self.assertTemplateUsed(response, "shop/index.html")

    def test_products_are_in_context(self):
        response = self.client.get(reverse("index"))

        self.assertIn("products", response.context)
        self.assertEqual(
            list(response.context["products"]),
            [self.product_book, self.product_pencil]
        )

    def test_products_are_displayed(self):
        response = self.client.get(reverse("index"))

        self.assertContains(response, "book")
        self.assertContains(response, "740")
        self.assertContains(response, "pencil")
        self.assertContains(response, "50")

    def test_buy_links_are_displayed(self):
        response = self.client.get(reverse("index"))

        self.assertContains(
            response,
            f"/buy/{self.product_book.id}"
        )
        self.assertContains(
            response,
            f"/buy/{self.product_pencil.id}"
        )


class PurchaseCreateTestCase(TestCase):
    def setUp(self):
        self.client = Client()

        self.product = Product.objects.create(
            name="notebook",
            price=1000
        )

        self.buy_url = reverse(
            "buy",
            kwargs={"product_id": self.product.id}
        )

    def test_purchase_page_accessibility(self):
        response = self.client.get(self.buy_url)

        self.assertEqual(response.status_code, 200)

    def test_purchase_page_template(self):
        response = self.client.get(self.buy_url)

        self.assertTemplateUsed(response, "shop/purchase_form.html")

    def test_birthday_purchase(self):
        today = date.today()

        response = self.client.post(
            self.buy_url,
            {
                "product": self.product.id,
                "person": "Ivanov",
                "address": "Svetlaya St.",
                "birth_date": date(
                    1999,
                    today.month,
                    today.day
                ).isoformat()
            }
        )

        self.assertEqual(response.status_code, 200)

        purchase = Purchase.objects.get()

        self.assertEqual(purchase.person, "Ivanov")
        self.assertEqual(purchase.address, "Svetlaya St.")
        self.assertEqual(purchase.product, self.product)
        self.assertEqual(purchase.price, 900)

        self.assertContains(
            response,
            "Вам предоставлена скидка 10%"
        )
        self.assertContains(
            response,
            "Цена товара: 900.00 руб."
        )

    def test_purchase_without_birthday_discount(self):
        today = date.today()
        birth_month = 1 if today.month != 1 else 2

        response = self.client.post(
            self.buy_url,
            {
                "product": self.product.id,
                "person": "Petrov",
                "address": "Svetlaya St.",
                "birth_date": date(
                    1999,
                    birth_month,
                    today.day
                ).isoformat()
            }
        )

        self.assertEqual(response.status_code, 200)

        purchase = Purchase.objects.get()

        self.assertEqual(purchase.price, 1000)

        self.assertNotContains(
            response,
            "Вам предоставлена скидка 10%"
        )
        self.assertContains(
            response,
            "Цена товара: 1000 руб."
        )

    def test_purchase_is_saved(self):
        today = date.today()

        self.client.post(
            self.buy_url,
            {
                "product": self.product.id,
                "person": "Sidorov",
                "address": "Lenina St.",
                "birth_date": date(
                    2000,
                    today.month,
                    today.day
                ).isoformat()
            }
        )

        self.assertEqual(Purchase.objects.count(), 1)

    def test_purchase_person_is_in_response(self):
        today = date.today()

        response = self.client.post(
            self.buy_url,
            {
                "product": self.product.id,
                "person": "Sidorov",
                "address": "Lenina St.",
                "birth_date": date(
                    2000,
                    today.month,
                    today.day
                ).isoformat()
            }
        )

        self.assertContains(
            response,
            "Спасибо за покупку, Sidorov!"
        )