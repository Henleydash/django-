from django import forms
from django.forms import inlineformset_factory

from config.forms import BootstrapMixin
from menu.models import Dish
from .models import Sale, SaleLine


class SaleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Sale
        fields = ("client", "status")


class SaleLineForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = SaleLine
        fields = ("dish", "quantity")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        choices = Dish.objects.filter(available=True, is_archived=False)
        if self.instance.pk:   # garder le plat déjà enregistré sur cette ligne (même retiré du menu)
            choices = choices | Dish.objects.filter(pk=self.instance.dish_id)
        self.fields["dish"].queryset = choices


SaleLineFormSet = inlineformset_factory(
    Sale, SaleLine, form=SaleLineForm, extra=2, can_delete=True, min_num=1, validate_min=True,
)
