"""Couche service : la logique métier est isolée des vues (design pattern Service Layer)."""
from django.db import transaction


@transaction.atomic
def save_sale(form, formset, user):
    sale = form.save(commit=False)
    if not sale.pk:
        sale.created_by = user
    sale.save()
    formset.instance = sale
    formset.save()
    sale.recompute_total()
    return sale
