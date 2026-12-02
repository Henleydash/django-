from decimal import Decimal

from django.conf import settings
from django.db import models

from clients.models import Client
from menu.models import Dish


class Sale(models.Model):
    STATUS_CHOICES = [("pending", "En attente"), ("paid", "Payée"), ("cancelled", "Annulée")]

    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="sales", verbose_name="Client")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+"
    )
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField("Statut", max_length=10, choices=STATUS_CHOICES, default="paid")
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0)

    class Meta:
        ordering = ["-date"]

    def recompute_total(self):
        self.total = sum((l.line_total for l in self.lines.all()), Decimal(0))
        self.save(update_fields=["total"])

    def __str__(self):
        return f"Vente #{self.pk} - {self.client}"


class SaleLine(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="lines")
    dish = models.ForeignKey(Dish, on_delete=models.PROTECT, verbose_name="Plat")
    quantity = models.PositiveIntegerField("Quantité", default=1)
    unit_price = models.DecimalField("Prix unitaire (FCFA)", max_digits=10, decimal_places=0)

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.dish.price  # prix figé au moment de la vente
        super().save(*args, **kwargs)
