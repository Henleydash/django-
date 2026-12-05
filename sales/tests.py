from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from clients.models import Client
from menu.models import Category, Dish
from .models import Sale


class SalesTests(TestCase):
    def setUp(self):
        User.objects.create_user("adm", password="pass12345", role=User.ROLE_ADMIN)
        self.client.login(username="adm", password="pass12345")
        cat = Category.objects.create(name="Plats")
        self.dish = Dish.objects.create(name="Riz gras", price=1500, category=cat)
        self.cl = Client.objects.create(first_name="Awa", last_name="O")

    def _post_sale(self):
        return self.client.post(reverse("sales:sale_add"), {
            "client": self.cl.pk, "status": "paid",
            "lines-TOTAL_FORMS": 2, "lines-INITIAL_FORMS": 0, "lines-MIN_NUM_FORMS": 1, "lines-MAX_NUM_FORMS": 1000,
            "lines-0-dish": self.dish.pk, "lines-0-quantity": 3, "lines-1-dish": "", "lines-1-quantity": 1})

    def test_sale_total_is_computed(self):
        self.assertEqual(self._post_sale().status_code, 302)
        self.assertEqual(Sale.objects.get().total, 4500)

    def test_unit_price_is_frozen(self):
        self._post_sale()
        self.dish.price = 2000
        self.dish.save()
        self.assertEqual(Sale.objects.get().lines.get().unit_price, 1500)

    def test_filter_by_status(self):
        self._post_sale()
        r = self.client.get(reverse("sales:sale_list"), {"status": "cancelled"})
        self.assertNotContains(r, "Awa")

    def test_client_delete_warns_and_deletes_related_sales(self):
        sale = Sale.objects.create(client=self.cl)
        response = self.client.get(reverse("clients:client_delete", args=[self.cl.pk]))
        self.assertContains(response, "la vente liée à ce client sera également supprimée")

        response = self.client.post(reverse("clients:client_delete", args=[self.cl.pk]))
        self.assertRedirects(response, reverse("clients:client_list"))
        self.assertFalse(Client.objects.filter(pk=self.cl.pk).exists())
        self.assertFalse(Sale.objects.filter(pk=sale.pk).exists())
